"""Lab 07 tests: each SAML attack or misconfiguration is refused for a stated reason (Chapter 12)."""
import base64
import os
import sys
import time
import unittest

from lxml import etree

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from saml_lab import NS, PARSER, IdentityProvider, SamlError, ServiceProvider, make_key_and_cert  # noqa: E402

IDP, SP, ACS = "https://idp.e1.example/saml", "https://app.e1.example/saml/sp", "https://app.e1.example/saml/acs"  # illustrative
KEY, CERT = make_key_and_cert("E1 test IdP")
ATTACKER_KEY, ATTACKER_CERT = make_key_and_cert("attacker")
NOW = time.time()


def setup(**kw):
    idp = IdentityProvider(IDP, KEY, CERT)
    sp = ServiceProvider(SP, ACS, IDP, CERT, **kw)
    return idp, sp


def issue(idp, sp, user="alice", attrs=None, solicited=True, **kw):
    rid = sp.authn_request_id(NOW) if solicited else None
    return idp.response(user=user, attrs=attrs or {"role": "teller"}, sp_entity_id=kw.pop("aud", SP), acs_url=kw.pop("acs", ACS),
                        in_response_to=rid, now=kw.pop("now", NOW), **kw)


def edit(b64, fn):
    doc = etree.fromstring(base64.b64decode(b64), PARSER)
    fn(doc)
    return base64.b64encode(etree.tostring(doc)).decode()


class Tests(unittest.TestCase):
    def test_sp_initiated_success(self):
        idp, sp = setup()
        r = sp.consume(issue(idp, sp), NOW)
        self.assertEqual((r["name_id"], r["attributes"]["role"]), ("alice", "teller"))

    def test_tampered_attribute(self):
        idp, sp = setup()
        def f(d): d.find(".//saml:AttributeValue", NS).text = "admin"
        with self.assertRaisesRegex(SamlError, "signature invalid"):
            sp.consume(edit(issue(idp, sp), f), NOW)

    def test_signed_by_wrong_key(self):
        idp, sp = setup()
        evil = IdentityProvider(IDP, ATTACKER_KEY, ATTACKER_CERT)       # attacker's own key, same entity ID
        with self.assertRaisesRegex(SamlError, "signature invalid"):
            sp.consume(issue(evil, sp), NOW)

    def test_unsigned_assertion(self):
        idp, sp = setup()
        def f(d):
            a = d.find(".//saml:Assertion", NS); a.remove(a.find("ds:Signature", NS))
        with self.assertRaisesRegex(SamlError, "signature invalid"):
            sp.consume(edit(issue(idp, sp), f), NOW)

    def test_signature_wrapping(self):
        """XSW: keep the genuine signed assertion, add a forged one for 'admin' that a naive SP would read."""
        idp, sp = setup()
        def f(d):
            genuine = d.find(".//saml:Assertion", NS)
            forged = etree.fromstring(etree.tostring(genuine), PARSER)
            forged.find("saml:Subject/saml:NameID", NS).text = "admin"
            forged.remove(forged.find("ds:Signature", NS))
            forged.set("ID", "_forged")
            d.insert(2, forged)
        with self.assertRaisesRegex(SamlError, "exactly one assertion"):
            sp.consume(edit(issue(idp, sp), f), NOW)

    def test_comment_injection_in_nameid(self):
        """Attacker registers alice@bank.example.evil.test and inserts a comment after alice@bank.example."""
        idp, sp = setup()
        def f(d):
            n = d.find(".//saml:NameID", NS); n.text = "alice@bank.example"
            c = etree.Comment("x"); c.tail = ".evil.test"; n.append(c)
        b64 = issue(idp, sp, user="alice@bank.example.evil.test")
        try:
            r = sp.consume(edit(b64, f), NOW)
            self.assertEqual(r["name_id"], "alice@bank.example.evil.test")     # never the truncated value
        except SamlError as e:
            self.assertRegex(str(e), "comment|signature")

    def test_xxe_refused(self):
        idp, sp = setup()
        evil = base64.b64encode(b'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY x SYSTEM "file:///etc/passwd">]><samlp:Response xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol">&x;</samlp:Response>').decode()
        with self.assertRaisesRegex(SamlError, "DTD"):
            sp.consume(evil, NOW)

    def test_xxe_refused_in_utf16(self):
        # Regression (review of Listing 12.1): a byte search for "<!DOCTYPE" misses UTF-16 input.
        idp, sp = setup()
        doc = '<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE r [<!ENTITY x "y">]><samlp:Response xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol"/>'
        with self.assertRaisesRegex(SamlError, "DTD"):
            sp.consume(base64.b64encode(doc.encode("utf-16")).decode(), NOW)

    def test_encrypted_assertion_refused_explicitly(self):
        idp, sp = setup()
        doc = ('<samlp:Response xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol" xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" '
               f'Destination="{sp.acs_url}"><samlp:Status><samlp:StatusCode Value="urn:oasis:names:tc:SAML:2.0:status:Success"/>'
               '</samlp:Status><saml:EncryptedAssertion/></samlp:Response>')
        with self.assertRaisesRegex(SamlError, "EncryptedAssertion"):
            sp.consume(base64.b64encode(doc.encode()).decode(), NOW)

    def test_wrong_audience(self):
        idp, sp = setup()
        with self.assertRaisesRegex(SamlError, "audience"):
            sp.consume(issue(idp, sp, aud="https://other.example/sp"), NOW)

    def test_wrong_destination(self):
        idp, sp = setup()
        with self.assertRaisesRegex(SamlError, "Destination"):
            sp.consume(issue(idp, sp, acs="https://evil.example/acs"), NOW)

    def test_expired(self):
        idp, sp = setup()
        with self.assertRaisesRegex(SamlError, "not valid at this time"):
            sp.consume(issue(idp, sp), NOW + 3600)

    def test_replay(self):
        idp, sp = setup(allow_unsolicited=True)
        b = issue(idp, sp, solicited=False)
        sp.consume(b, NOW)
        with self.assertRaisesRegex(SamlError, "replayed"):
            sp.consume(b, NOW + 1)

    def test_unsolicited_refused_by_default(self):
        idp, sp = setup()
        with self.assertRaisesRegex(SamlError, "unsolicited"):
            sp.consume(issue(idp, sp, solicited=False), NOW)

    def test_idp_initiated_when_allowed(self):
        idp, sp = setup(allow_unsolicited=True)
        self.assertEqual(sp.consume(issue(idp, sp, solicited=False), NOW)["name_id"], "alice")

    def test_inresponseto_must_match_pending(self):
        idp, sp = setup()
        b = idp.response(user="alice", attrs={}, sp_entity_id=SP, acs_url=ACS, in_response_to="_never_sent", now=NOW)
        with self.assertRaisesRegex(SamlError, "InResponseTo"):
            sp.consume(b, NOW)

    def test_error_status(self):
        idp, sp = setup()
        def f(d): d.find("samlp:Status/samlp:StatusCode", NS).set("Value", "urn:oasis:names:tc:SAML:2.0:status:Requester")
        with self.assertRaisesRegex(SamlError, "error status"):
            sp.consume(edit(issue(idp, sp), f), NOW)


if __name__ == "__main__":
    unittest.main(verbosity=2)
