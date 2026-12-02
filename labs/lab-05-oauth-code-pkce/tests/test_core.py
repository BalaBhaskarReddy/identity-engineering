"""Lab 05 core tests (Chapter 13): authorization code with PKCE, refresh rotation, client credentials, device grant.
Each refusal asserts its reason."""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from oauth_lab import AuthorizationServer, Client, ClientApp, OAuthError, ResourceServer  # noqa: E402

ISS = "https://login.enterprise-one.test"                 # illustrative
API = "https://api.enterprise-one.test/accounts"
CB = "https://app.enterprise-one.test/callback"
NOW = time.time()


def setup():
    a = AuthorizationServer(ISS)
    a.register(Client("mobile-app", [CB], {"accounts:read", "payments:write"}))
    a.register(Client("reporting-svc", [], {"reports:read"}, grant_types={"client_credentials"}),
               secret="illustrative-not-a-real-secret")
    return a, ClientApp("mobile-app", CB, a.metadata()), ResourceServer(a, API, API)


def login(a, app, scope="accounts:read"):
    redirect = a.authorize(app.start(scope, resource=API), user="cust-4711", now=NOW)
    return a.token(app.callback(redirect), {"client_id": "mobile-app"}, NOW)


class CodeFlow(unittest.TestCase):
    def assertOAuth(self, fn, error, text=""):
        with self.assertRaises(OAuthError) as ctx:
            fn()
        self.assertEqual(ctx.exception.error, error)
        self.assertIn(text, str(ctx.exception))
        return ctx.exception

    def test_happy_path_and_resource_server(self):
        a, app, rs = setup()
        tokens = login(a, app)
        claims = rs.request("GET", "Bearer " + tokens["access_token"], NOW, "accounts:read")
        self.assertEqual((claims["sub"], claims["client_id"], claims["aud"]), ("cust-4711", "mobile-app", API))

    def test_unregistered_redirect_uri_is_not_redirected_to(self):
        a, app, _ = setup()
        params = {**app.start("accounts:read"), "redirect_uri": "https://attacker.example/cb"}
        err = self.assertOAuth(lambda: a.authorize(params, "cust-4711", NOW), "invalid_request", "not registered")
        self.assertFalse(err.redirect)

    def test_redirect_uri_prefix_is_not_a_match(self):
        a, app, _ = setup()
        params = {**app.start("accounts:read"), "redirect_uri": CB + "/../../evil"}
        self.assertOAuth(lambda: a.authorize(params, "cust-4711", NOW), "invalid_request", "not registered")

    def test_pkce_required_and_plain_refused(self):
        a, app, _ = setup()
        params = {**app.start("accounts:read"), "code_challenge_method": "plain"}
        self.assertIn("error=invalid_request", a.authorize(params, "cust-4711", NOW))

    def test_scope_outside_registration_refused(self):
        a, app, _ = setup()
        self.assertIn("error=invalid_scope", a.authorize(app.start("admin"), "cust-4711", NOW))

    def test_stolen_code_without_verifier_fails(self):
        a, app, _ = setup()
        form = app.callback(a.authorize(app.start("accounts:read"), "cust-4711", NOW))
        form["code_verifier"] = "attacker-guess"
        self.assertOAuth(lambda: a.token(form, {"client_id": "mobile-app"}, NOW), "invalid_grant", "PKCE")

    def test_code_is_one_time_and_replay_revokes_refresh_family(self):
        a, app, _ = setup()
        form = app.callback(a.authorize(app.start("accounts:read"), "cust-4711", NOW))
        tokens = a.token(form, {"client_id": "mobile-app"}, NOW)
        self.assertOAuth(lambda: a.token(form, {"client_id": "mobile-app"}, NOW), "invalid_grant", "already used")
        self.assertOAuth(lambda: a.token({"grant_type": "refresh_token", "refresh_token": tokens["refresh_token"]},
                                         {"client_id": "mobile-app"}, NOW), "invalid_grant", "revoked")

    def test_state_mismatch_rejected_by_client(self):
        a, app, _ = setup()
        redirect = a.authorize(app.start("accounts:read"), "cust-4711", NOW).replace("state=", "state=x")
        self.assertOAuth(lambda: app.callback(redirect), "invalid_request", "state")

    def test_refresh_rotation_and_reuse_detection(self):
        a, app, _ = setup()
        first = login(a, app)
        second = a.token({"grant_type": "refresh_token", "refresh_token": first["refresh_token"]}, {"client_id": "mobile-app"}, NOW)
        self.assertNotEqual(first["refresh_token"], second["refresh_token"])
        self.assertOAuth(lambda: a.token({"grant_type": "refresh_token", "refresh_token": first["refresh_token"]},
                                         {"client_id": "mobile-app"}, NOW), "invalid_grant", "reuse detected")
        self.assertOAuth(lambda: a.token({"grant_type": "refresh_token", "refresh_token": second["refresh_token"]},
                                         {"client_id": "mobile-app"}, NOW), "invalid_grant", "revoked")

    def test_refresh_cannot_widen_scope(self):
        a, app, _ = setup()
        rt = login(a, app)["refresh_token"]
        self.assertOAuth(lambda: a.token({"grant_type": "refresh_token", "refresh_token": rt, "scope": "accounts:read payments:write"},
                                         {"client_id": "mobile-app"}, NOW), "invalid_scope", "widen")

    def test_resource_server_checks_audience_and_scope(self):
        a, app, rs = setup()
        at = login(a, app)["access_token"]
        self.assertOAuth(lambda: rs.request("POST", "Bearer " + at, NOW, "payments:write"), "insufficient_scope")
        other = ResourceServer(a, "https://api.enterprise-one.test/cards", "https://api.enterprise-one.test/cards")
        self.assertOAuth(lambda: other.request("GET", "Bearer " + at, NOW, "accounts:read"), "invalid_token", "Audience")
        self.assertOAuth(lambda: rs.request("GET", "Bearer " + at, NOW + 3600, "accounts:read"), "invalid_token", "expired")


class OtherGrants(unittest.TestCase):
    def test_client_credentials_requires_confidential_client(self):
        a, _, _ = setup()
        ok = a.token({"grant_type": "client_credentials"},
                     {"client_id": "reporting-svc", "client_secret": "illustrative-not-a-real-secret"}, NOW)
        self.assertEqual(ok["token_type"], "Bearer")
        with self.assertRaises(OAuthError) as ctx:
            a.token({"grant_type": "client_credentials"}, {"client_id": "reporting-svc", "client_secret": "wrong"}, NOW)
        self.assertEqual(ctx.exception.error, "invalid_client")
        with self.assertRaises(OAuthError) as ctx:
            a.token({"grant_type": "client_credentials"}, {"client_id": "mobile-app"}, NOW)
        self.assertIn("not allowed", str(ctx.exception))

    def test_device_grant_pending_slow_down_then_tokens(self):
        a, _, _ = setup()
        a.register(Client("tv-app", [], {"accounts:read"},
                          grant_types={"urn:ietf:params:oauth:grant-type:device_code", "refresh_token"}))
        d = a.device_authorization("tv-app", "accounts:read", NOW)
        form = {"grant_type": "urn:ietf:params:oauth:grant-type:device_code", "device_code": d["device_code"]}
        errors = []
        for t in (NOW + 5, NOW + 6):
            try:
                a.token(form, {"client_id": "tv-app"}, t)
            except OAuthError as exc:
                errors.append(exc.error)
        self.assertEqual(errors, ["authorization_pending", "slow_down"])
        a.device_approve(d["user_code"], "cust-4711")
        self.assertIn("access_token", a.token(form, {"client_id": "tv-app"}, NOW + 20))


if __name__ == "__main__":
    unittest.main()
