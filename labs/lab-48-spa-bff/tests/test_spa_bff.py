"""Lab 48 tests: BFF versus tokens in the browser, and native redirect URI rules. Each refusal asserts its reason."""
import secrets
import time
import sys
import unittest
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from spa_bff import (BFF, BffError, RedirectProxy, TokenInBrowserSPA, injected_script_on_bff_page,  # noqa: E402
                     injected_script_on_spa, native_redirect_ok)
from oauth_lab import AuthorizationServer, Client, ClientApp, OAuthError, ResourceServer  # noqa: E402

ISS = "https://login.enterprise-one.test"           # illustrative
ORIGIN = "https://web.enterprise-one.test"
API = "https://api.enterprise-one.test/accounts"
NOW = time.time()                                  # Lab 05 verifies iat against the real clock


class Base(unittest.TestCase):
    def setUp(self):
        self.AS = AuthorizationServer(ISS)
        self.api = ResourceServer(self.AS, API, API)
        self.bff = BFF(self.AS, "web-bff", ec.generate_private_key(ec.SECP256R1()), ORIGIN, self.api)  # key per run
        self.AS.register(Client("web-bff", [ORIGIN + "/bff/callback"], {"accounts:read", "payments:write"},
                                jwks=self.bff.jwks()))                                     # private_key_jwt
        self.AS.register(Client("web-spa", [ORIGIN + "/callback"], {"accounts:read", "payments:write"}))

    def login(self, browser="b1", at=NOW):
        params = self.bff.login_start(browser, "accounts:read payments:write", API)
        redirect = self.AS.authorize(params, "cust-1", at)
        cookie = self.bff.callback(browser, redirect, at)
        return cookie.split(";")[0].split("=", 1)[1], cookie


class BffTests(Base):
    def test_cookie_is_host_prefixed_httponly(self):
        _, cookie = self.login()
        for attr in ("__Host-e1sid=", "Secure", "HttpOnly", "SameSite=Lax", "Path=/"):
            self.assertIn(attr, cookie)
        self.assertNotIn("Domain=", cookie)

    def test_api_call_through_bff(self):
        sid, _ = self.login()
        claims = self.bff.api_call(sid, "GET", ORIGIN, None, "accounts:read", NOW)
        self.assertEqual((claims["sub"], claims["aud"]), ("cust-1", API))

    def test_tokens_never_reach_javascript(self):
        sid, _ = self.login()
        stolen = injected_script_on_bff_page(self.bff, self.bff.page_view(sid))
        self.assertEqual(stolen["tokens_found"], {})

    def test_cross_origin_write_refused(self):
        sid, _ = self.login()
        with self.assertRaisesRegex(BffError, "cross-origin state-changing request refused"):
            self.bff.api_call(sid, "POST", "https://evil.example", None, "payments:write", NOW)
        with self.assertRaisesRegex(BffError, "anti-CSRF"):
            self.bff.api_call(sid, "POST", ORIGIN, "wrong", "payments:write", NOW)

    def test_login_csrf_refused(self):
        params = self.bff.login_start("attacker-browser", "accounts:read", API)
        redirect = self.AS.authorize(params, "attacker", NOW)     # attacker's own code, pushed into the victim's browser
        with self.assertRaisesRegex(BffError, "login CSRF"):
            self.bff.callback("victim-browser", redirect, NOW)

    def test_refresh_happens_server_side(self):
        sid, _ = self.login(at=NOW - 400)                          # signed in 400 s ago: access token (300 s) expired
        claims = self.bff.api_call(sid, "GET", ORIGIN, None, "accounts:read", NOW)
        self.assertEqual(claims["sub"], "cust-1")

    def test_refresh_only_for_an_expired_token(self):
        # Regression (review of Listing 46.1): the refresh decision matched "expired" anywhere in the message.
        sid, _ = self.login()
        tokens = self.bff.sessions[sid]["tokens"]
        tokens["access_token"] = tokens["access_token"][:-4] + "AAAA"              # invalid, not expired
        with self.assertRaises(OAuthError) as ctx:
            self.bff.api_call(sid, "GET", ORIGIN, None, "accounts:read", NOW)
        self.assertEqual((ctx.exception.error, ctx.exception.expired), ("invalid_token", False))
        self.assertIs(self.bff.sessions[sid]["tokens"], tokens)                     # no refresh was attempted

    def test_logout_revokes_the_grant(self):
        sid, _ = self.login()
        rt = self.bff.sessions[sid]["tokens"]["refresh_token"]
        cleared = self.bff.logout(sid)
        self.assertIn("Max-Age=0", cleared)
        with self.assertRaisesRegex(OAuthError, "revoked"):
            self.AS.token({"grant_type": "refresh_token", "refresh_token": rt},
                          self.bff.client_auth(NOW), NOW)


class TokenInBrowserTests(Base):
    def test_xss_exfiltrates_refresh_token(self):
        spa = TokenInBrowserSPA(self.AS, "web-spa", ORIGIN)
        spa.login("cust-1", "accounts:read", API, NOW)
        loot = injected_script_on_spa(spa)
        self.assertIn("refresh_token", loot)                      # usable from the attacker's machine
        fresh = self.AS.token({"grant_type": "refresh_token", "refresh_token": loot["refresh_token"]},
                              {"client_id": "web-spa"}, NOW + 3600)
        self.assertIn("access_token", fresh)


class NativeRedirectTests(unittest.TestCase):
    def test_loopback_any_port(self):
        ok, why = native_redirect_ok("http://127.0.0.1/cb", "http://127.0.0.1:51004/cb")
        self.assertTrue(ok, why)
        self.assertIn("any port", why)

    def test_localhost_refused(self):
        ok, why = native_redirect_ok("http://localhost/cb", "http://localhost:5000/cb")
        self.assertFalse(ok)
        self.assertIn("NOT RECOMMENDED", why)

    def test_private_use_scheme_must_be_reverse_domain(self):
        self.assertFalse(native_redirect_ok("myapp:/cb", "myapp:/cb")[0])
        self.assertTrue(native_redirect_ok("example.enterprise-one.app:/cb", "example.enterprise-one.app:/cb")[0])

    def test_claimed_https_needs_app_association(self):
        uri = "https://app.enterprise-one.test/oauth/cb"
        self.assertIn("no verified app association", native_redirect_ok(uri, uri)[1])
        self.assertTrue(native_redirect_ok(uri, uri, app_links={"app.enterprise-one.test": True})[0])

    def test_pkce_does_not_save_an_open_redirect_proxy(self):
        """Deliberately vulnerable setup: a shared proxy redirect URI forwards to a return URL set by the initiator."""
        as_ = AuthorizationServer(ISS)
        proxy_cb = "https://auth-proxy.example/cb"
        as_.register(Client("expo-style-app", [proxy_cb], {"profile"}))
        attacker = ClientApp("expo-style-app", proxy_cb, as_.metadata())
        params = attacker.start("profile")                         # the attacker starts the flow and keeps the verifier
        proxy = RedirectProxy()
        proxy.start("https://attacker.example/collect")            # return URL chosen by the initiator
        victim_redirect = as_.authorize(params, "victim", NOW)     # victim, already signed in, is sent through the link
        stolen = proxy.receive(victim_redirect)
        form = attacker.callback(stolen)                           # state, iss and PKCE all check out for the attacker
        tokens = as_.token(form, {"client_id": "expo-style-app"}, NOW)
        self.assertIn("access_token", tokens)                     # account takeover: PKCE binds to the initiator


if __name__ == "__main__":
    unittest.main()
