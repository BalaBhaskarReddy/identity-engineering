"""Lab 49 tests (Chapter 18): Kerberos exchanges and attacks in a teaching model; LDAP filter escaping and binds."""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from kerberos_model import KDC, Client, KrbError, Service, forge_tgt, offline_guess, seal  # noqa: E402
from ldap_safe import LdapError, escape_filter_value, simple_bind, user_filter, vulnerable_user_filter  # noqa: E402

REALM, NOW = "CORP.ENTERPRISE-ONE.TEST", time.time()                       # illustrative
WORDS = ["Password1", "Summer2026!", "Welcome123", "Enterprise1"]          # illustrative weak-password list
SPN = "HTTP/reports.corp.enterprise-one.test"


def realm(service_password="Summer2026!"):
    kdc = KDC(REALM)
    kdc.add_principal("alice", "correct horse battery staple")
    kdc.add_principal("bob-legacy", "Welcome123", preauth=False)
    kdc.add_principal("svc-reports", service_password, spn=SPN)             # None -> random key (managed account)
    return kdc, Service(SPN, kdc.keys["svc-reports"])


class Kerberos(unittest.TestCase):
    def test_full_exchange(self):
        kdc, svc = realm()
        alice = Client("alice", "correct horse battery staple")
        creds = alice.login(kdc, NOW)
        st = alice.service_ticket(kdc, creds, SPN, NOW)
        self.assertEqual(svc.ap_exchange(st["ticket"], alice.authenticator(st["key"], NOW), NOW), "alice")

    def test_preauth_required_and_wrong_password(self):
        kdc, _ = realm()
        with self.assertRaisesRegex(KrbError, "PREAUTH_REQUIRED"):
            kdc.as_exchange("alice", NOW)
        with self.assertRaisesRegex(KrbError, "decryption failed"):
            Client("alice", "guess").login(kdc, NOW)

    def test_as_rep_roasting_without_preauth(self):
        kdc, _ = realm()
        rep = kdc.as_exchange("bob-legacy", NOW)                            # anyone may ask; no proof needed
        self.assertEqual(offline_guess(rep["enc_part"], "bob-legacy", WORDS), "Welcome123")

    def test_kerberoasting_weak_service_password(self):
        kdc, _ = realm()
        alice = Client("alice", "correct horse battery staple")
        st = alice.service_ticket(kdc, alice.login(kdc, NOW), SPN, NOW)     # any user may request any SPN's ticket
        self.assertEqual(offline_guess(st["ticket"], "svc-reports", WORDS), "Summer2026!")

    def test_kerberoasting_fails_against_random_managed_key(self):
        kdc, _ = realm(service_password=None)
        alice = Client("alice", "correct horse battery staple")
        st = alice.service_ticket(kdc, alice.login(kdc, NOW), SPN, NOW)
        self.assertIsNone(offline_guess(st["ticket"], "svc-reports", WORDS))

    def test_golden_ticket_with_stolen_krbtgt_key(self):
        kdc, svc = realm()
        tgt, session = forge_tgt(kdc.keys[f"krbtgt/{REALM}"], "Administrator", NOW)
        mallory = Client("Administrator", "unknown")
        st = mallory.service_ticket(kdc, {"tgt": tgt, "key": session}, SPN, NOW)
        self.assertEqual(svc.ap_exchange(st["ticket"], mallory.authenticator(st["key"], NOW), NOW), "Administrator")

    def test_clock_skew_and_replay(self):
        kdc, svc = realm()
        alice = Client("alice", "correct horse battery staple")
        st = alice.service_ticket(kdc, alice.login(kdc, NOW), SPN, NOW)
        with self.assertRaisesRegex(KrbError, "skew"):
            svc.ap_exchange(st["ticket"], alice.authenticator(st["key"], NOW - 600), NOW)
        auth = alice.authenticator(st["key"], NOW)
        svc.ap_exchange(st["ticket"], auth, NOW)
        with self.assertRaisesRegex(KrbError, "replay"):
            svc.ap_exchange(st["ticket"], auth, NOW)

    def test_ticket_for_other_service_refused(self):
        kdc, _ = realm()
        kdc.add_principal("svc-files", None, spn="CIFS/files.corp.enterprise-one.test")
        files = Service("CIFS/files.corp.enterprise-one.test", kdc.keys["svc-files"])
        alice = Client("alice", "correct horse battery staple")
        st = alice.service_ticket(kdc, alice.login(kdc, NOW), SPN, NOW)
        with self.assertRaisesRegex(KrbError, "decryption failed"):
            files.ap_exchange(st["ticket"], alice.authenticator(st["key"], NOW), NOW)

    def test_tampered_tgt_refused(self):
        kdc, _ = realm()
        creds = Client("alice", "correct horse battery staple").login(kdc, NOW)
        forged = seal(os.urandom(32), {"client": "Administrator", "key": creds["key"].hex(), "end": NOW + 100})
        with self.assertRaisesRegex(KrbError, "decryption failed"):
            Client("alice", "x").service_ticket(kdc, {"tgt": forged, "key": creds["key"]}, SPN, NOW)


class Ldap(unittest.TestCase):
    def test_escaping_neutralises_injection(self):
        payload = "*)(objectClass=*"
        self.assertEqual(vulnerable_user_filter(payload), "(&(objectClass=user)(sAMAccountName=*)(objectClass=*))")
        self.assertEqual(user_filter(payload), r"(&(objectClass=user)(sAMAccountName=\2a\29\28objectClass=\2a))")

    def test_all_rfc4515_specials(self):
        self.assertEqual(escape_filter_value("a\\b*c(d)e\x00"), r"a\5cb\2ac\28d\29e\00")

    def test_empty_password_is_not_a_login(self):
        d = {"cn=alice,ou=staff,dc=corp": "correct horse battery staple"}
        with self.assertRaisesRegex(LdapError, "unauthenticated bind"):
            simple_bind(d, "cn=alice,ou=staff,dc=corp", "", tls=True)
        with self.assertRaisesRegex(LdapError, "without TLS"):
            simple_bind(d, "cn=alice,ou=staff,dc=corp", "correct horse battery staple", tls=False)
        self.assertEqual(simple_bind(d, "cn=alice,ou=staff,dc=corp", "correct horse battery staple", tls=True),
                         "cn=alice,ou=staff,dc=corp")


if __name__ == "__main__":
    unittest.main()
