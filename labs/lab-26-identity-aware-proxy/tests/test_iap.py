import http.client
import json
import shutil
import ssl
import sys
import time
import unittest
import warnings
from pathlib import Path

import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
import pki  # noqa: E402
from iap import Policy, start_backend, start_proxy  # noqa: E402

GEN = LAB / ".generated"
ISS, AUD = "https://login.enterprise-one.example", "iap-workforce"


class IapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.simplefilter("ignore", ResourceWarning)
        shutil.rmtree(GEN, ignore_errors=True)
        server_ca, device_ca = pki.make_ca("E1 services CA"), pki.make_ca("E1 device CA")
        cls.server_ca_crt, _ = pki.write(GEN, "server-ca", None, server_ca[1])
        cls.device_ca_crt, _ = pki.write(GEN, "device-ca", None, device_ca[1])
        crt, key = pki.write(GEN, "iap", *pki.issue(server_ca, "iap.enterprise-one.example", False, ["localhost"]))
        cls.devices = {}
        for cn in ("LT-4411", "LT-5000", "LT-6000"):
            cls.devices[cn] = pki.write(GEN, cn, *pki.issue(device_ca, cn, True))
        rogue_ca = pki.make_ca("Rogue CA")
        cls.rogue = pki.write(GEN, "rogue", *pki.issue(rogue_ca, "LT-4411", True))
        cls.idp_key, iap_key = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
        cls.ops = start_backend(iap_key.public_key(), "ops-console")
        cls.wiki = start_backend(iap_key.public_key(), "wiki")
        inventory = {"LT-4411": {"owner": "u-2001", "compliant": True}, "LT-5000": {"owner": "u-2001", "compliant": False},
                     "LT-6000": {"owner": "u-9999", "compliant": True}}
        routes = {"/ops/": {"backend": cls.ops.server_address, "audience": "ops-console", "group": "ops-console", "require_compliant": True},
                  "/wiki/": {"backend": cls.wiki.server_address, "audience": "wiki", "group": "all-staff", "require_compliant": False}}
        cls.proxy = start_proxy(Policy(cls.idp_key.public_key(), ISS, AUD, inventory, routes, iap_key), str(crt), str(key),
                                str(cls.device_ca_crt))

    @classmethod
    def tearDownClass(cls):
        for s in (cls.proxy, cls.ops, cls.wiki):
            s.shutdown()
        shutil.rmtree(GEN, ignore_errors=True)

    def token(self, groups=("all-staff", "ops-console"), exp_in=300, auth_age=60, sub="u-2001"):
        now = int(time.time())
        return jwt.encode({"iss": ISS, "aud": AUD, "sub": sub, "email": f"{sub}@enterprise-one.example", "groups": list(groups),
                           "iat": now, "exp": now + exp_in, "auth_time": now - auth_age}, self.idp_key, algorithm="EdDSA")

    def get(self, path, device="LT-4411", token=None, headers=None, client=None):
        ctx = ssl.create_default_context(cafile=str(self.server_ca_crt))
        if client or device:
            crt, key = client or self.devices[device]
            ctx.load_cert_chain(str(crt), str(key))
        conn = http.client.HTTPSConnection("localhost", self.proxy.server_address[1], context=ctx, timeout=5)
        h = dict(headers or {})
        if token:
            h["Authorization"] = f"Bearer {token}"
        conn.request("GET", path, headers=h)
        r = conn.getresponse()
        return r.status, json.loads(r.read() or b"{}")

    def test_allowed_user_on_compliant_device(self):
        code, body = self.get("/ops/queue", token=self.token())
        self.assertEqual(code, 200, body)
        self.assertEqual((body["user"], body["device"]), ("u-2001", "LT-4411"))

    def test_no_device_certificate_no_tls_session(self):
        with self.assertRaises((ssl.SSLError, ConnectionResetError, BrokenPipeError, http.client.RemoteDisconnected)):
            self.get("/wiki/home", device=None, token=self.token())

    def test_certificate_from_another_ca_rejected(self):
        with self.assertRaises((ssl.SSLError, ConnectionResetError, BrokenPipeError, http.client.RemoteDisconnected)):
            self.get("/wiki/home", device=None, client=self.rogue, token=self.token())

    def test_non_compliant_device_blocked_only_where_required(self):
        code, body = self.get("/ops/queue", device="LT-5000", token=self.token())
        self.assertEqual((code, body["reason"]), (403, "device is not compliant"))
        code, _ = self.get("/wiki/home", device="LT-5000", token=self.token())
        self.assertEqual(code, 200)

    def test_device_of_another_user(self):
        code, body = self.get("/wiki/home", device="LT-6000", token=self.token())
        self.assertEqual((code, body["reason"]), (403, "device is not registered to this user"))

    def test_missing_group_expired_token_and_old_authentication(self):
        self.assertEqual(self.get("/ops/queue", token=self.token(groups=("all-staff",)))[1]["reason"],
                         "user lacks the application's group")
        self.assertEqual(self.get("/ops/queue", token=self.token(exp_in=-10))[0], 401)
        self.assertEqual(self.get("/ops/queue", token=self.token(auth_age=9 * 3600))[1]["reason"],
                         "authentication too old: reauthenticate")

    def test_unknown_route_default_deny(self):
        self.assertEqual(self.get("/admin/", token=self.token())[1]["reason"], "no route: default deny")

    def test_spoofed_identity_headers_are_stripped(self):
        code, body = self.get("/wiki/home", token=self.token(), headers={"X-E1-User": "u-0001-ceo",
                                                                          "X-E1-IAP-Assertion": "forged"})
        self.assertEqual(code, 200)
        self.assertIsNone(body["client_supplied_x_e1_user"])
        self.assertEqual(body["user"], "u-2001")

    def test_backend_rejects_direct_access_and_cross_audience_assertion(self):
        conn = http.client.HTTPConnection(*self.ops.server_address, timeout=5)
        conn.request("GET", "/ops/queue", headers={"X-E1-User": "u-2001"})
        self.assertEqual(conn.getresponse().status, 401)
        # An assertion minted for the wiki must not open the ops console.
        wiki_assertion = jwt.encode({"iss": "https://iap.enterprise-one.example", "aud": "wiki", "sub": "u-2001",
                                     "exp": int(time.time()) + 60}, Ed25519PrivateKey.generate(), algorithm="EdDSA")
        conn = http.client.HTTPConnection(*self.ops.server_address, timeout=5)
        conn.request("GET", "/ops/queue", headers={"X-E1-IAP-Assertion": wiki_assertion})
        self.assertEqual(conn.getresponse().status, 401)

    def test_decisions_are_logged(self):
        self.get("/ops/queue", device="LT-5000", token=self.token())
        self.assertIn({"path": "/ops/queue", "allow": False, "reason": "device is not compliant"}, self.proxy.decisions)


if __name__ == "__main__":
    unittest.main()
