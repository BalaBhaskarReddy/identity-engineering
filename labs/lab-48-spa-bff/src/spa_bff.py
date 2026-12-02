"""Lab 48 - a single-page application with a Backend-for-Frontend (RFC 10017), compared with tokens in the browser,
plus native-app redirect URI rules (RFC 8252) (Chapter 46).

TEACHING CODE (Python 3.13, PyJWT 2.15). Reuses Lab 05's authorization server, client and resource server (real
authorization code + PKCE + RFC 9207 `iss`, refresh rotation, exact redirect URI matching) and Lab 09's hardened
`__Host-` session cookie. The "browser" is a model: a dict for localStorage and a function for injected script.
Identifiers and secrets are illustrative and generated per run; nothing here is a real credential.
"""
from __future__ import annotations

import hmac
import ipaddress
import secrets
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

LABS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LABS / "lab-05-oauth-code-pkce" / "src"))
sys.path.insert(0, str(LABS / "lab-09-sessions-bff" / "src"))
from bff import session_cookie  # noqa: E402  (Lab 09)
from oauth_lab import ClientApp, OAuthError, ResourceServer, b64u  # noqa: E402  (Lab 05)


class BffError(Exception):
    pass


class BFF:
    """Confidential OAuth client on the application's own origin. The browser holds only a session cookie.
    It authenticates to the token endpoint with private_key_jwt (Chapters 13 and 14), never a shared secret."""

    def __init__(self, as_, client_id: str, key: ec.EllipticCurvePrivateKey, origin: str, api: ResourceServer,
                 kid: str = "bff-1"):
        self.AS, self.client_id, self.key, self.kid, self.origin, self.api = as_, client_id, key, kid, origin, api
        self.app = ClientApp(client_id, origin + "/bff/callback", as_.metadata())   # PKCE, state, iss checking
        self.sessions, self.pending_by_browser = {}, {}

    def jwks(self) -> dict:
        """The public key the BFF registers with the authorization server."""
        n = self.key.public_key().public_numbers()
        return {"keys": [{"kty": "EC", "crv": "P-256", "kid": self.kid, "alg": "ES256",
                          "x": b64u(n.x.to_bytes(32, "big")), "y": b64u(n.y.to_bytes(32, "big"))}]}

    def client_auth(self, now: float) -> dict:
        """A one-time, short-lived client assertion (RFC 7523; issuer identifier as sole audience, RFC 10070)."""
        assertion = jwt.encode({"iss": self.client_id, "sub": self.client_id, "aud": self.AS.issuer, "iat": int(now),
                                "exp": int(now) + 60, "jti": secrets.token_urlsafe(16)}, self.key, algorithm="ES256",
                               headers={"typ": "client-authentication+jwt", "kid": self.kid})
        return {"client_id": self.client_id, "client_assertion": assertion,
                "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer"}

    # -- login ---------------------------------------------------------------------------------------------
    def login_start(self, browser_id: str, scope: str, resource: str) -> dict:
        params = self.app.start(scope, resource)
        self.pending_by_browser[browser_id] = params["state"]      # state bound to this browser's pre-login cookie
        return params

    def callback(self, browser_id: str, redirect_url: str, now: float) -> str:
        state = parse_qs(urlsplit(redirect_url).query).get("state", [None])[0]
        if self.pending_by_browser.pop(browser_id, None) != state:
            raise BffError("callback not started by this browser (login CSRF)")
        form = self.app.callback(redirect_url)                       # checks state and iss (RFC 9207)
        tokens = self.AS.token(form, self.client_auth(now), now)
        sid = secrets.token_urlsafe(32)
        self.sessions[sid] = {"tokens": tokens, "csrf": secrets.token_urlsafe(16)}
        return session_cookie(sid)                                   # __Host-, Secure, HttpOnly, SameSite=Lax

    # -- the API proxy ------------------------------------------------------------------------------------
    def api_call(self, cookie_sid: str | None, method: str, origin: str | None, csrf: str | None, scope: str,
                 now: float) -> dict:
        s = self.sessions.get(cookie_sid or "")
        if s is None:
            raise BffError("no session")
        if method != "GET":
            if origin != self.origin:
                raise BffError("cross-origin state-changing request refused")
            if not csrf or not hmac.compare_digest(csrf, s["csrf"]):
                raise BffError("missing or wrong anti-CSRF token")
        try:
            return self.api.request(method, "Bearer " + s["tokens"]["access_token"], now, scope)
        except OAuthError as exc:
            if not (exc.error == "invalid_token" and exc.expired):  # refresh only an expired token, by code and flag
                raise
        s["tokens"] = self.AS.token({"grant_type": "refresh_token", "refresh_token": s["tokens"]["refresh_token"]},
                                    self.client_auth(now), now)
        return self.api.request(method, "Bearer " + s["tokens"]["access_token"], now, scope)

    def logout(self, cookie_sid: str) -> str:
        s = self.sessions.pop(cookie_sid, None)
        if s:                                                          # end the grant, not only the cookie
            fam = self.AS.refresh[s["tokens"]["refresh_token"]]["family"]
            self.AS.revoked_families.add(fam)
        return session_cookie("", max_age=0)

    def page_view(self, cookie_sid: str) -> dict:
        """What the SPA's JavaScript can see: user info and the CSRF token, never OAuth tokens."""
        s = self.sessions[cookie_sid]
        return {"csrf": s["csrf"], "logged_in": True}


class TokenInBrowserSPA:
    """The pattern RFC 10017 discourages for sensitive apps: a public client whose tokens live in JavaScript storage."""

    def __init__(self, as_, client_id: str, origin: str):
        self.AS, self.app = as_, ClientApp(client_id, origin + "/callback", as_.metadata())
        self.local_storage = {}

    def login(self, user: str, scope: str, resource: str, now: float):
        params = self.app.start(scope, resource)
        form = self.app.callback(self.AS.authorize(params, user, now))
        self.local_storage["tokens"] = self.AS.token(form, {"client_id": self.app.client_id}, now)


def injected_script_on_spa(spa: TokenInBrowserSPA) -> dict:
    """XSS payload model: read storage and send it to the attacker's server."""
    return dict(spa.local_storage.get("tokens", {}))


def injected_script_on_bff_page(bff: BFF, page: dict) -> dict:
    """The same payload on a BFF page: storage holds no tokens; the cookie is HttpOnly; only same-origin calls work."""
    return {"tokens_found": {k: v for k, v in page.items() if k in ("access_token", "refresh_token")}}


# -- RFC 8252 native-app redirect URIs ---------------------------------------------------------------------------
def native_redirect_ok(registered: str, presented: str, app_links: dict | None = None) -> tuple[bool, str]:
    """Authorization-server side check for a native client's redirect URI (RFC 8252 sections 7.1-7.3, 8.3)."""
    r, p = urlsplit(registered), urlsplit(presented)
    if r.scheme == "http":
        host = r.hostname or ""
        if host == "localhost":
            return False, "localhost is NOT RECOMMENDED: register the loopback IP literal (RFC 8252 8.3)"
        try:
            if not ipaddress.ip_address(host).is_loopback:
                return False, "http redirect URIs only for loopback IP literals"
        except ValueError:
            return False, "http redirect URIs only for loopback IP literals"
        same = (p.scheme, p.hostname, p.path) == (r.scheme, r.hostname, r.path)
        return (same, "loopback: any port allowed at request time (RFC 8252 7.3)" if same else "loopback path or host differs")
    if r.scheme == "https":
        if presented != registered:
            return False, "claimed https redirect must match exactly"
        if not (app_links or {}).get(r.hostname):
            return False, "domain has no verified app association (App Links / Universal Links)"
        return True, "claimed https scheme with verified app association (RFC 8252 7.2)"
    if "." not in r.scheme:
        return False, "private-use scheme must be a reverse domain name the developer controls (RFC 8252 7.1)"
    return (presented == registered, "private-use scheme, exact match" if presented == registered else "scheme URI differs")


class RedirectProxy:
    """Deliberately vulnerable - laboratory use only. A shared 'auth proxy' redirect URI that forwards the
    authorization response to a return URL chosen by whoever started the flow (the CVE-2023-28131 pattern)."""

    def __init__(self):
        self.return_url = None

    def start(self, return_url: str):
        self.return_url = return_url

    def receive(self, redirect_url: str) -> str:
        return self.return_url + "?" + urlsplit(redirect_url).query
