"""Lab 25 tests (Chapter 35): rotation with overlap for certificates (real TLS), trust bundles, database secrets,
dynamic credentials and signing keys, plus leak scanning. Failures assert reasons."""
import datetime as dt
import os
import ssl
import sys
import tempfile
import time
import unittest

import jwt

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lab-20-ca-pki", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lab-19-mtls-services", "src"))
import ca  # noqa: E402
import mtls  # noqa: E402
import rotation as rot  # noqa: E402

NOW = dt.datetime.now(dt.timezone.utc)
HOST = "ledger.enterprise-one.test"


class Clock:
    def __init__(self):
        self.t = time.time()

    def __call__(self):
        return self.t


class Certificates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="lab25-")

    def files(self, issuer, name, days=30):
        k = ca.new_key()
        c = ca.sign_csr(issuer, ca.make_csr(k, name, dns=[name]), "server", NOW, days)
        cert = f"{self.tmp}/{name}-{c.serial_number:x}.pem"
        with open(cert, "wb") as f:
            f.write(c.public_bytes(ca.serialization.Encoding.PEM) + issuer.pem())
        return cert, ca.write_pem(f"{self.tmp}/{c.serial_number:x}.key", k), c

    def bundle(self, *authorities):
        p = f"{self.tmp}/bundle-{len(os.listdir(self.tmp))}.pem"
        with open(p, "wb") as f:
            f.write(b"".join(a.pem() for a in authorities))
        return p

    def handshake(self, cert, key, bundle):
        srv = mtls.MtlsService(_server_only(cert, key), {})
        self.addCleanup(srv.close)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.load_verify_locations(bundle)
        import socket
        with socket.create_connection(("127.0.0.1", srv.port), timeout=5) as raw, ctx.wrap_socket(raw, server_hostname=HOST):
            return True

    def test_renewal_at_two_thirds_with_jitter(self):
        root = ca.make_root("Root", NOW)
        _, _, c = self.files(root, HOST, days=30)
        self.assertFalse(rot.renewal_due(c, NOW + dt.timedelta(days=15)))
        self.assertTrue(rot.renewal_due(c, NOW + dt.timedelta(days=21)))
        fractions = {round(rot.jittered_fraction(f"pod-{i}"), 4) for i in range(20)}
        self.assertGreater(len(fractions), 15)                          # instances do not renew in lockstep
        self.assertTrue(all(0.566 <= f <= 0.667 for f in fractions))

    def test_trust_bundle_rollover_order(self):
        old_root, new_root = ca.make_root("Root 2026", NOW), ca.make_root("Root 2027", NOW)
        old_iss, new_iss = ca.make_intermediate(old_root, "Issuing 2026", NOW), ca.make_intermediate(new_root, "Issuing 2027", NOW)
        old_cert, old_key, _ = self.files(old_iss, HOST)
        new_cert, new_key, _ = self.files(new_iss, HOST)
        both = self.bundle(old_root, new_root)
        # Phase 1: clients trust both roots; servers still on the old chain
        self.assertTrue(self.handshake(old_cert, old_key, both))
        # Phase 2: servers switch to the new chain; clients that trust both keep working
        self.assertTrue(self.handshake(new_cert, new_key, both))
        # The wrong order: a client that never received the new root fails as soon as the server switches
        with self.assertRaisesRegex(ssl.SSLCertVerificationError, "unable to get local issuer certificate"):
            self.handshake(new_cert, new_key, self.bundle(old_root))
        # Phase 3: old root removed; anything still presenting the old chain fails
        with self.assertRaisesRegex(ssl.SSLCertVerificationError, "unable to get local issuer certificate"):
            self.handshake(old_cert, old_key, self.bundle(new_root))


def _server_only(cert, key):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(cert, key)
    return ctx


class Secrets(unittest.TestCase):
    def setUp(self):
        self.db = rot.FakeDatabase()
        self.db.users["app_a"] = "illustrative-initial-password"
        self.secret = rot.Secret({"v0": {"user": "app_a", "password": "illustrative-initial-password"}}, {"AWSCURRENT": "v0"})
        self.rot = rot.AlternatingUserRotation(self.db, self.secret, ("app_a", "app_b"))

    def test_alternating_users_keep_cached_consumers_working(self):
        clock = Clock()
        consumer = rot.CachingConsumer(self.secret, self.db, ttl=600, clock=clock)
        self.assertTrue(consumer.connect())
        self.rot.rotate("v1")
        self.assertEqual(self.secret.get()["user"], "app_b")
        self.assertEqual(self.secret.labels["AWSPREVIOUS"], "v0")
        self.assertTrue(consumer.connect())                             # still on cached app_a: untouched by rotation
        self.rot.rotate("v2")                                           # app_a's password changes now
        self.assertTrue(consumer.connect())                             # fails once, re-reads AWSCURRENT, succeeds
        self.assertEqual(consumer.cached["user"], "app_a")

    def test_failed_test_step_leaves_current_untouched(self):
        self.rot.create_secret("v1")
        self.rot.set_secret("v1")
        self.db.users["app_b"] = "something-else"                       # the database rejected or reverted the change
        with self.assertRaisesRegex(RuntimeError, "rotation failed, AWSCURRENT unchanged"):
            self.rot.test_secret("v1")
        self.assertEqual(self.secret.labels["AWSCURRENT"], "v0")
        self.assertTrue(self.db.login("app_a", "illustrative-initial-password"))

    def test_rotation_refuses_when_current_is_already_broken(self):
        self.db.users["app_a"] = "changed-out-of-band"
        self.rot.create_secret("v1")
        with self.assertRaisesRegex(RuntimeError, "AWSCURRENT is not valid"):
            self.rot.set_secret("v1")

    def test_create_step_is_idempotent(self):
        self.rot.create_secret("v1")
        first = dict(self.secret.versions["v1"])
        self.rot.create_secret("v1")
        self.assertEqual(self.secret.versions["v1"], first)

    def test_finish_step_is_idempotent(self):
        # Regression (review of Listing 35.1): a re-run set AWSPREVIOUS equal to AWSCURRENT, losing the old version.
        token = self.rot.rotate("v1")
        labels = dict(self.secret.labels)
        self.rot.finish_secret(token)
        self.assertEqual(self.secret.labels, labels)
        self.assertNotEqual(self.secret.labels["AWSPREVIOUS"], self.secret.labels["AWSCURRENT"])


class Dynamic(unittest.TestCase):
    def test_leases_expire_renew_within_max_and_revoke_by_prefix(self):
        clock, db = Clock(), rot.FakeDatabase()
        dyn = rot.DynamicCredentials(db, clock=clock, max_ttl=3600)
        a = dyn.issue("ledger-ro", ttl=900)
        b = dyn.issue("ledger-ro", ttl=900)
        c = dyn.issue("reporting", ttl=3600)
        self.assertTrue(db.login(a["username"], a["password"]))
        clock.t += 600
        dyn.renew(a["lease_id"], 3600)
        self.assertEqual(dyn.leases[a["lease_id"]]["expires"], dyn.leases[a["lease_id"]]["issued"] + 3600)
        clock.t += 400
        dyn.tick()
        self.assertFalse(db.login(b["username"], b["password"]))       # expired on its own
        self.assertTrue(db.login(a["username"], a["password"]))         # renewed
        self.assertEqual(dyn.revoke_prefix("database/creds/ledger-ro/"), 1)   # incident: revoke the whole role
        self.assertFalse(db.login(a["username"], a["password"]))
        self.assertIn(c["lease_id"], dyn.leases)


class SigningKeys(unittest.TestCase):
    def test_publish_before_use_and_retire_after_max_lifetime(self):
        clock = Clock()
        ring = rot.SigningKeyRing(clock=clock, max_token_lifetime=300)
        k1 = ring.add_pending()
        ring.activate(k1)
        old_token = ring.sign({"sub": "svc", "exp": int(clock()) + 300})
        k2 = ring.add_pending()
        with self.assertRaisesRegex(RuntimeError, "not yet published long enough"):
            ring.activate(k2, publish_lead=900)
        clock.t += 900
        verifier_view = ring.published()                                # verifiers refresh their JWKS cache
        self.assertIn(k2, verifier_view)
        ring.activate(k2, publish_lead=900)
        self.assertEqual(ring.verify(old_token, ring.published())["sub"], "svc")   # retired key still verifies ...
        clock.t += 301
        with self.assertRaisesRegex(jwt.InvalidKeyError, "not in the published key set"):
            ring.verify(old_token, ring.published())                    # ... but not after the longest token lifetime
        self.assertEqual(ring.verify(ring.sign({"sub": "svc", "exp": int(clock()) + 300}), ring.published())["sub"], "svc")


class Leaks(unittest.TestCase):
    def test_scanner_finds_secrets_and_respects_illustrative_marker(self):
        fake_key = "AKIA" + "Q" * 16                                    # built at run time so the repository holds no key-shaped literal
        text = "\n".join([
            f"aws_access_key_id = {fake_key}",
            "-----BEGIN EC PRIVATE KEY-----",
            "db_password = 'Zt8q2vLp0xW4mN7rB1sK9dF3'",
            "password = 'changeme-changeme-changeme'",
            f"example_key = {fake_key}   # illustrative value - not a real credential",
        ])
        self.assertEqual(rot.scan(text), [(1, "aws_access_key_id"), (2, "private_key_block"), (3, "assignment")])


if __name__ == "__main__":
    unittest.main()
