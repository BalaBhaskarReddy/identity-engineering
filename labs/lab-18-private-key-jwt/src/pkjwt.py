"""Lab 18 — Private Key JWT client authentication with JWKS rotation (Chapter 34; extends Lab 05).

Lab 05's authorization server already verifies client assertions (RFC 7523 as updated by RFC 10070: iss = sub =
client_id, the issuer identifier as sole audience, typed assertions in the Enterprise One profile, replay detection).
This lab adds what production M2M needs on top: clients publish keys at a `jwks_uri`, the AS caches them, refreshes on
an unknown `kid` at a bounded rate (so attackers cannot make it fetch on every request), supports key rollover with
overlap, and expires replay-cache entries after the maximum assertion lifetime. Teaching code; the JWKS fetch is an
injected function so tests can stand in for the client's HTTPS endpoint.
"""
import os
import sys
import time

import jwt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lab-05-oauth-code-pkce", "src"))
from oauth_lab import AuthorizationServer, OAuthError  # noqa: E402

MAX_ASSERTION_LIFETIME = 300


class JtiCache:
    """Replay cache whose entries expire after the maximum assertion lifetime (Lab 05 used an unbounded set)."""

    def __init__(self, clock=time.time, window: int = MAX_ASSERTION_LIFETIME):
        self.clock, self.window, self.seen = clock, window, {}

    def _prune(self):
        cutoff = self.clock() - self.window
        self.seen = {j: t for j, t in self.seen.items() if t >= cutoff}

    def __contains__(self, jti) -> bool:
        self._prune()
        return jti in self.seen

    def add(self, jti) -> None:
        self.seen[jti] = self.clock()

    def __len__(self):
        self._prune()
        return len(self.seen)


class JwksCache:
    """Per-client JWKS cache: refresh after `ttl`, or on an unknown kid at most once per `min_interval` seconds."""

    def __init__(self, fetch, clock=time.time, ttl: int = 3600, min_interval: int = 60):
        self.fetch, self.clock, self.ttl, self.min_interval = fetch, clock, ttl, min_interval
        self.entries: dict[str, tuple[dict, float]] = {}
        self.fetches = 0

    def keys(self, jwks_uri: str, kid: str | None) -> dict:
        jwks, fetched = self.entries.get(jwks_uri, (None, 0.0))
        age = self.clock() - fetched
        known = jwks is not None and any(k.get("kid") == kid for k in jwks["keys"])
        if jwks is None or age > self.ttl or (not known and age >= self.min_interval):
            jwks = self.fetch(jwks_uri)
            self.fetches += 1
            self.entries[jwks_uri] = (jwks, self.clock())
        return jwks


class JwksUriAuthorizationServer(AuthorizationServer):
    """Lab 05's AS, with clients registered by jwks_uri instead of a static JWKS."""

    def __init__(self, issuer: str, jwks_cache: JwksCache, clock=time.time):
        super().__init__(issuer)
        self.jwks_cache, self.jwks_uris = jwks_cache, {}
        self.seen_jti = JtiCache(clock)

    def register_jwks_uri(self, client, jwks_uri: str):
        client.jwks = {"keys": []}                      # marks the client as private_key_jwt for Lab 05's logic
        self.jwks_uris[client.client_id] = jwks_uri
        return self.register(client)

    def authenticate_client(self, auth: dict, now: float):
        client = self.clients.get(auth.get("client_id"))
        uri = self.jwks_uris.get(auth.get("client_id"))
        if client is not None and uri and "client_assertion" in auth:
            try:
                kid = jwt.get_unverified_header(auth["client_assertion"]).get("kid")
            except jwt.PyJWTError as exc:
                raise OAuthError("invalid_client", f"malformed assertion: {exc}", redirect=False) from exc
            client.jwks = self.jwks_cache.keys(uri, kid)
            try:
                claims = jwt.decode(auth["client_assertion"], options={"verify_signature": False})
            except jwt.PyJWTError as exc:
                raise OAuthError("invalid_client", f"malformed assertion: {exc}", redirect=False) from exc
            if "iat" not in claims or claims.get("exp", 0) - claims["iat"] > MAX_ASSERTION_LIFETIME:
                raise OAuthError("invalid_client", "assertion lifetime exceeds 300 seconds", redirect=False)
        return super().authenticate_client(auth, now)
