"""Lab 07 - SAML 2.0 Web Browser SSO: a minimal IdP and a hardened SP (Chapter 12). Python 3.13, lxml 6, signxml 5.3.

TEACHING CODE. The IdP issues a signed Response containing a signed Assertion; the SP consumes it at its
Assertion Consumer Service (HTTP-POST binding) and applies the checks of the SAML 2.0 Web Browser SSO profile
plus the defences against known SAML attack classes: XML signature wrapping, comment injection in NameID,
XXE, replay, and unsolicited responses. XML signature processing is delegated to signxml, a maintained library;
production SPs use a maintained SAML library (Spring Security SAML2, OpenSAML, python3-saml) - never hand-rolled
signature code. Entity IDs and URLs are illustrative; keys are generated per run.
"""
from __future__ import annotations

import base64
import datetime as dt
import secrets
from dataclasses import dataclass, field

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from lxml import etree
from signxml import XMLSigner, XMLVerifier
from signxml.exceptions import InvalidInput, InvalidSignature

NS = {"samlp": "urn:oasis:names:tc:SAML:2.0:protocol", "saml": "urn:oasis:names:tc:SAML:2.0:assertion",
      "ds": "http://www.w3.org/2000/09/xmldsig#"}
SUCCESS = "urn:oasis:names:tc:SAML:2.0:status:Success"
BEARER = "urn:oasis:names:tc:SAML:2.0:cm:bearer"
PARSER = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False, huge_tree=False, remove_comments=False)


class SamlError(Exception):
    pass


def make_key_and_cert(cn: str) -> tuple[bytes, bytes]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])
    now = dt.datetime.now(dt.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - dt.timedelta(minutes=5))
            .not_valid_after(now + dt.timedelta(days=365)).sign(key, hashes.SHA256()))
    return (key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()),
            cert.public_bytes(serialization.Encoding.PEM))


def iso(t: float) -> str:
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s: str) -> float:
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp()


# ------------------------------------------------------------------ identity provider
@dataclass
class IdentityProvider:
    entity_id: str
    key_pem: bytes
    cert_pem: bytes

    def response(self, *, user: str, attrs: dict[str, str], sp_entity_id: str, acs_url: str,
                 in_response_to: str | None, now: float, lifetime: int = 300) -> str:
        rid, aid, sid = "_" + secrets.token_hex(16), "_" + secrets.token_hex(16), "_" + secrets.token_hex(8)
        irt = f' InResponseTo="{in_response_to}"' if in_response_to else ""
        attr_xml = "".join(f'<saml:Attribute Name="{k}"><saml:AttributeValue>{v}</saml:AttributeValue></saml:Attribute>'
                           for k, v in attrs.items())
        assertion = f'''<saml:Assertion xmlns:saml="{NS['saml']}" ID="{aid}" Version="2.0" IssueInstant="{iso(now)}">
<saml:Issuer>{self.entity_id}</saml:Issuer><ds:Signature xmlns:ds="{NS['ds']}" Id="placeholder"/>
<saml:Subject><saml:NameID Format="urn:oasis:names:tc:SAML:2.0:nameid-format:persistent">{user}</saml:NameID>
<saml:SubjectConfirmation Method="{BEARER}"><saml:SubjectConfirmationData{irt} Recipient="{acs_url}" NotOnOrAfter="{iso(now + lifetime)}"/></saml:SubjectConfirmation></saml:Subject>
<saml:Conditions NotBefore="{iso(now - 60)}" NotOnOrAfter="{iso(now + lifetime)}"><saml:AudienceRestriction><saml:Audience>{sp_entity_id}</saml:Audience></saml:AudienceRestriction></saml:Conditions>
<saml:AuthnStatement AuthnInstant="{iso(now)}" SessionIndex="{sid}"><saml:AuthnContext><saml:AuthnContextClassRef>urn:oasis:names:tc:SAML:2.0:ac:classes:PasswordProtectedTransport</saml:AuthnContextClassRef></saml:AuthnContext></saml:AuthnStatement>
<saml:AttributeStatement>{attr_xml}</saml:AttributeStatement></saml:Assertion>'''
        # Exclusive C14N, as SAML deployments use: the assertion keeps verifying after it is embedded in the Response.
        signer = XMLSigner(signature_algorithm="rsa-sha256", digest_algorithm="sha256",
                           c14n_algorithm="http://www.w3.org/2001/10/xml-exc-c14n#")
        signed_assertion = signer.sign(etree.fromstring(assertion, PARSER), key=self.key_pem, cert=self.cert_pem, reference_uri=aid)
        resp = etree.fromstring(f'''<samlp:Response xmlns:samlp="{NS['samlp']}" xmlns:saml="{NS['saml']}" ID="{rid}" Version="2.0"
IssueInstant="{iso(now)}" Destination="{acs_url}"{irt}><saml:Issuer>{self.entity_id}</saml:Issuer>
<samlp:Status><samlp:StatusCode Value="{SUCCESS}"/></samlp:Status></samlp:Response>''', PARSER)
        resp.append(signed_assertion)
        return base64.b64encode(etree.tostring(resp)).decode()


# ------------------------------------------------------------------ service provider
@dataclass
class ServiceProvider:
    entity_id: str
    acs_url: str
    idp_entity_id: str
    idp_cert_pem: bytes                          # pinned from IdP metadata, never taken from the message
    allow_unsolicited: bool = False              # IdP-initiated SSO off by default
    clock_skew: int = 60
    pending: dict[str, float] = field(default_factory=dict)   # AuthnRequest IDs awaiting a response
    seen: dict[str, float] = field(default_factory=dict)      # assertion IDs already consumed (replay cache)

    def authn_request_id(self, now: float) -> str:
        rid = "_" + secrets.token_hex(16)
        self.pending[rid] = now
        return rid

    def consume(self, saml_response_b64: str, now: float) -> dict:
        raw = base64.b64decode(saml_response_b64, validate=True)
        # The parser configuration (PARSER: no DTD loading, no entity resolution, no network) is the real XXE control.
        # The byte test is a cheap early refusal that UTF-16 input bypasses, so the parsed tree is checked as well.
        if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
            raise SamlError("DTDs are not allowed")
        try:
            doc = etree.fromstring(raw, PARSER)
        except etree.XMLSyntaxError as exc:
            raise SamlError(f"malformed XML: {exc}") from exc
        if doc.getroottree().docinfo.internalDTD is not None or doc.getroottree().docinfo.doctype:
            raise SamlError("DTDs are not allowed")
        if doc.tag != f"{{{NS['samlp']}}}Response":
            raise SamlError("not a SAML Response")
        # Destination and Status sit on the Response envelope, which is unsigned when only the Assertion is signed:
        # early refusals only. The binding checks (Recipient, InResponseTo) are read from the signed assertion.
        if doc.get("Destination") != self.acs_url:
            raise SamlError("wrong Destination")
        code = doc.find("samlp:Status/samlp:StatusCode", NS)
        if code is None or code.get("Value") != SUCCESS:
            raise SamlError("IdP returned an error status")
        if doc.find(".//saml:EncryptedAssertion", NS) is not None:
            raise SamlError("EncryptedAssertion: decrypt with the SP's key before validation (not implemented in this lab)")
        assertions = doc.findall(".//saml:Assertion", NS)
        if len(assertions) != 1:
            raise SamlError("exactly one assertion required")
        # Verify the signature with the pinned certificate and continue ONLY with what the signature covers.
        try:
            result = XMLVerifier().verify(etree.tostring(assertions[0]), x509_cert=self.idp_cert_pem, expect_references=1,
                                          parser=PARSER)
        except (InvalidSignature, InvalidInput) as exc:            # bad, missing or malformed signature
            raise SamlError(f"assertion signature invalid: {exc}") from exc
        a = result.signed_xml
        if a.tag != f"{{{NS['saml']}}}Assertion":
            raise SamlError("signature does not cover an Assertion")
        return self._check_assertion(a, doc.get("InResponseTo"), now)

    def _check_assertion(self, a, resp_irt: str | None, now: float) -> dict:
        if a.findtext("saml:Issuer", namespaces=NS) != self.idp_entity_id:
            raise SamlError("wrong Issuer")
        aid = a.get("ID")
        if aid in self.seen:
            raise SamlError("assertion replayed")
        cond = a.find("saml:Conditions", NS)
        if cond is None:
            raise SamlError("no Conditions")
        if not (parse_iso(cond.get("NotBefore")) - self.clock_skew <= now < parse_iso(cond.get("NotOnOrAfter")) + self.clock_skew):
            raise SamlError("assertion not valid at this time")
        if self.entity_id not in [x.text for x in cond.findall("saml:AudienceRestriction/saml:Audience", NS)]:
            raise SamlError("audience mismatch")
        scd = a.find("saml:Subject/saml:SubjectConfirmation[@Method='%s']/saml:SubjectConfirmationData" % BEARER, NS)
        if scd is None or scd.get("Recipient") != self.acs_url:
            raise SamlError("bearer confirmation missing or wrong Recipient")
        if now >= parse_iso(scd.get("NotOnOrAfter")) + self.clock_skew:
            raise SamlError("subject confirmation expired")
        irt = scd.get("InResponseTo")  # signed; the envelope's InResponseTo (resp_irt) is only cross-checked
        if irt is None:
            if not self.allow_unsolicited:
                raise SamlError("unsolicited response (IdP-initiated SSO disabled)")
        elif self.pending.pop(irt, None) is None or (resp_irt not in (None, irt)):
            raise SamlError("InResponseTo does not match a pending request")
        name_id = a.find("saml:Subject/saml:NameID", NS)
        if any(isinstance(n, etree._Comment) for n in name_id):
            raise SamlError("comment inside NameID (canonicalisation attack)")
        self.seen[aid] = parse_iso(cond.get("NotOnOrAfter"))
        attrs = {x.get("Name"): "".join(x.find("saml:AttributeValue", NS).itertext())
                 for x in a.findall("saml:AttributeStatement/saml:Attribute", NS)}
        return {"name_id": "".join(name_id.itertext()), "attributes": attrs,
                "session_index": a.find("saml:AuthnStatement", NS).get("SessionIndex")}
