"""Lab 49 tests for Chapter 44: a real slapd with tiered ACLs, TLS-only simple binds and RFC 4515 escaping."""
import shutil
import ssl
import subprocess
import sys
import unittest
import warnings
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))

HAVE = shutil.which("slapd") and shutil.which("slapadd")
if HAVE:
    from ldap3 import ALL_ATTRIBUTES, MODIFY_ADD, MODIFY_REPLACE, Connection, Server, Tls  # noqa: E402
    from directory import BASE, Directory, tls_env  # noqa: E402
    from ldap_safe import escape_filter_value  # noqa: E402


@unittest.skipUnless(HAVE, "slapd not installed (apt-get install slapd ldap-utils; see README)")
class DirectoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.simplefilter("ignore", ResourceWarning)
        cls.d = Directory(LAB / ".generated").start()
        cls.server = Server("localhost", port=cls.d.port, tls=Tls(validate=ssl.CERT_REQUIRED, ca_certs_file=str(cls.d.ca)))

    @classmethod
    def tearDownClass(cls):
        cls.d.stop()

    def bind(self, uid, tls=True):
        c = Connection(self.server, user=self.d.dn(uid), password=self.d.pw[uid])
        c.open()
        if tls:
            c.start_tls()
        c.bind()
        return c

    def test_simple_bind_without_tls_is_refused_by_the_server(self):
        c = self.bind("ana", tls=False)
        self.assertFalse(c.bound)
        self.assertEqual(c.result["description"], "confidentialityRequired")
        self.assertTrue(self.bind("ana").bound)

    def test_anonymous_search_returns_nothing(self):
        c = Connection(self.server)
        c.open()
        c.start_tls()
        c.search(BASE, "(objectClass=*)")
        self.assertEqual(c.entries, [])

    def test_password_hashes_are_never_readable(self):
        c = self.bind("ben")
        c.search(f"ou=people,{BASE}", "(uid=ana)", attributes=ALL_ATTRIBUTES)
        self.assertEqual(len(c.entries), 1)
        self.assertNotIn("userPassword", c.entries[0].entry_attributes)

    def test_filter_injection_against_real_server_and_escaping(self):
        c = self.bind("ben")
        attack = "*"
        c.search(f"ou=people,{BASE}", f"(&(objectClass=inetOrgPerson)(uid={attack}))", attributes=["uid"])
        self.assertGreaterEqual(len(c.entries), 5)                       # concatenation: every account enumerated
        c.search(f"ou=people,{BASE}", f"(&(objectClass=inetOrgPerson)(uid={escape_filter_value(attack)}))", attributes=["uid"])
        self.assertEqual(c.entries, [])                                  # escaped: a literal '*' matches nobody

    def test_helpdesk_resets_staff_but_not_tier0(self):
        c = self.bind("helpdesk1")
        self.assertTrue(c.modify(self.d.dn("ana"), {"userPassword": [(MODIFY_REPLACE, ["Reset-by-helpdesk-1!"])]}))
        self.assertFalse(c.modify(self.d.dn("adm-tier0-1"), {"userPassword": [(MODIFY_REPLACE, ["x-Reset-2!"])]}))
        self.assertEqual(c.result["description"], "insufficientAccessRights")
        self.d.pw["ana"] = "Reset-by-helpdesk-1!"

    def test_helpdesk_cannot_join_tier0_admins_but_tier0_admin_can_change_it(self):
        c = self.bind("helpdesk1")
        self.assertFalse(c.modify(f"cn=tier0-admins,ou=groups,{BASE}", {"member": [(MODIFY_ADD, [self.d.dn("helpdesk1")])]}))
        self.assertEqual(c.result["description"], "insufficientAccessRights")
        a = self.bind("adm-tier0-1")
        self.assertTrue(a.modify(f"cn=dept-treasury-ops,ou=groups,{BASE}", {"member": [(MODIFY_ADD, [self.d.dn("ben")])]}))

    def test_unauthenticated_bind_with_empty_password_is_refused(self):
        r = subprocess.run(["ldapwhoami", "-x", "-ZZ", "-H", self.d.url, "-D", self.d.dn("ana"), "-w", ""],
                           capture_output=True, text=True, env=tls_env(self.d.ca))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unwilling to perform", (r.stdout + r.stderr).lower())

    def test_service_account_cannot_modify_directory(self):
        c = self.bind("svc-reporting")
        self.assertFalse(c.modify(self.d.dn("ben"), {"sn": [(MODIFY_REPLACE, ["Changed"])]}))
        self.assertEqual(c.result["description"], "insufficientAccessRights")


if __name__ == "__main__":
    unittest.main()
