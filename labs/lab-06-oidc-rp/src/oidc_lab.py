"""Lab 06 — OpenID Connect relying party: ID token validation, JWKS caching, UserInfo, back-channel logout (Chapter 16).

Teaching code: a minimal in-process OpenID Provider (OP) and a hardened relying party (RP), without HTTP. Signing and
verification use PyJWT/cryptography (RS256, which every OP must support). Identifiers are illustrative; keys are
generated per run.
"""
import base64
import hashlib
import secrets

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

BCL_EVENT = "http://schemas.openid.net/event/backchannel-logout"


class OidcError(Exception):
    pass


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def half_hash(value: str) -> str:
    """at_hash / c_hash for RS256: left half of SHA-256 of the ASCII value, base64url."""
    digest = hashlib.sha256(value.encode()).digest()
    return b64u(digest[: len(digest) // 2])


class OpenIDProvider:
    def __init__(self, issuer: str):
        self.issuer, self.keys, self.active = issuer, {}, None
        self.rotate()
        self.codes, self.access_tokens, self.users = {}, {}, {}

    def rotate(self) -> str:
        kid = f"k{len(self.keys) + 1}"
        self.keys[kid] = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.active = kid
        return kid

    def discovery(self) -> dict:
        return {"issuer": self.issuer, "authorization_endpoint": self.issuer + "/authorize", "token_endpoint": self.issuer + "/token",
                "userinfo_endpoint": self.issuer + "/userinfo", "jwks_uri": self.issuer + "/jwks",
                "id_token_signing_alg_values_supported": ["RS256"], "subject_types_supported": ["public", "pairwise"],
                "response_types_supported": ["code"], "backchannel_logout_supported": True,
                "backchannel_logout_session_supported": True}

    def jwks(self) -> dict:
        out = []
        for kid, key in self.keys.items():
            jwk = jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key(), as_dict=True)
            out.append({**jwk, "kid": kid, "alg": "RS256", "use": "sig"})
        return {"keys": out}

    def _sign(self, claims: dict, typ: str = "JWT", kid: str | None = None) -> str:
        kid = kid or self.active
        return jwt.encode(claims, self.keys[kid], algorithm="RS256", headers={"kid": kid, "typ": typ})

    def login(self, user: str, client_id: str, nonce: str | None, now: float, sid: str, email: str, acr: str = "aal2") -> dict:
        """Authorization + token endpoint collapsed: returns the token response for an authenticated user."""
        access = secrets.token_urlsafe(24)                         # opaque access token, for UserInfo only
        self.access_tokens[access] = {"sub": user, "email": email}
        claims = {"iss": self.issuer, "sub": user, "aud": client_id, "iat": int(now), "exp": int(now) + 300,
                  "auth_time": int(now), "acr": acr, "amr": ["hwk", "user"], "sid": sid, "at_hash": half_hash(access),
                  "email": email, "email_verified": True}
        if nonce is not None:
            claims["nonce"] = nonce
        return {"id_token": self._sign(claims), "access_token": access, "token_type": "Bearer"}

    def userinfo(self, authorization: str) -> dict:
        token = authorization.removeprefix("Bearer ")
        if token not in self.access_tokens:
            raise OidcError("invalid_token")
        return dict(self.access_tokens[token])

    def logout_token(self, client_id: str, now: float, sid: str | None = None, sub: str | None = None, **extra) -> str:
        claims = {"iss": self.issuer, "aud": client_id, "iat": int(now), "exp": int(now) + 120, "jti": secrets.token_hex(8),
                  "events": {BCL_EVENT: {}}, **extra}
        if sid:
            claims["sid"] = sid
        if sub:
            claims["sub"] = sub
        claims = {k: v for k, v in claims.items() if v is not None}     # a claim passed as None is omitted (tests)
        return self._sign(claims, typ="logout+jwt")


class JwksCache:
    """Caches the OP's keys; refreshes on an unknown kid at most once per min_interval seconds."""

    def __init__(self, fetch, min_interval: float = 60):
        self.fetch, self.min_interval, self.keys, self.last, self.fetches = fetch, min_interval, {}, -1e18, 0

    def _refresh(self, now):
        self.keys = {k["kid"]: jwt.PyJWK(k) for k in self.fetch()["keys"]}
        self.last, self.fetches = now, self.fetches + 1

    def get(self, kid: str, now: float):
        if kid not in self.keys and now - self.last >= self.min_interval:
            self._refresh(now)
        if kid not in self.keys:
            raise OidcError("unknown kid (JWKS refreshed at most once per interval)")
        return self.keys[kid].key


class RelyingParty:
    LEEWAY = 60
    # acr values the RP recognises, weakest first. acr values are deployment-specific (these are Enterprise One's
    # illustrative profile names), so the RP compares positions in its own list, never strings for equality.
    ACR_ORDER = ("aal1", "aal2", "aal3")

    def __init__(self, client_id: str, expected_issuer: str, discovery: dict, fetch_jwks, max_age: int | None = None,
                 required_acr: str | None = None):
        if discovery["issuer"] != expected_issuer:                 # OIDC Discovery: issuer must match exactly
            raise OidcError("discovery issuer mismatch")
        self.client_id, self.issuer, self.meta = client_id, expected_issuer, discovery
        self.jwks, self.max_age, self.required_acr = JwksCache(fetch_jwks), max_age, required_acr
        self.accounts, self.sessions, self.seen_logout_jti = {}, {}, set()

    def start(self) -> dict:
        return {"state": secrets.token_urlsafe(16), "nonce": secrets.token_urlsafe(16)}

    def _verify(self, token: str, now: float, typ: str | None) -> dict:
        header = jwt.get_unverified_header(token)
        if header.get("alg") not in self.meta["id_token_signing_alg_values_supported"]:
            raise OidcError(f"alg {header.get('alg')} not accepted")
        if typ is not None and header.get("typ") != typ:
            raise OidcError(f"typ must be {typ}")
        key = self.jwks.get(header.get("kid"), now)
        try:
            return jwt.decode(token, key, algorithms=["RS256"], issuer=self.issuer, audience=self.client_id,
                              options={"verify_exp": False, "verify_iat": False, "require": ["iss", "aud", "iat"]})
        except jwt.PyJWTError as exc:
            raise OidcError(f"token invalid: {exc}") from exc

    def validate_id_token(self, id_token: str, nonce: str, now: float, access_token: str | None = None) -> dict:
        """OpenID Connect Core 1.0 §3.1.3.7 checks, in order, for the authorization code flow."""
        if jwt.get_unverified_header(id_token).get("typ") == "logout+jwt":
            raise OidcError("a logout token is not an ID token")
        c = self._verify(id_token, now, typ=None)
        aud = c["aud"] if isinstance(c["aud"], list) else [c["aud"]]
        if len(aud) > 1 and c.get("azp") != self.client_id:
            raise OidcError("multiple audiences require azp equal to this client")
        if "exp" not in c or now > c["exp"] + self.LEEWAY:
            raise OidcError("ID token expired")
        if c["iat"] > now + self.LEEWAY:
            raise OidcError("ID token issued in the future")
        if not nonce or c.get("nonce") != nonce:
            raise OidcError("nonce missing or does not match this authentication request")
        if self.max_age is not None and now - c.get("auth_time", 0) > self.max_age + self.LEEWAY:
            raise OidcError("authentication too old for max_age")
        if self.required_acr:
            if c.get("acr") not in self.ACR_ORDER:                 # unknown or missing: refuse, do not guess
                raise OidcError("acr not recognised")
            if self.ACR_ORDER.index(c["acr"]) < self.ACR_ORDER.index(self.required_acr):
                raise OidcError("acr below requirement")           # a stronger acr than required is accepted
        if access_token is not None and c.get("at_hash") != half_hash(access_token):
            raise OidcError("at_hash does not match the access token")
        return c

    def sign_in(self, token_response: dict, nonce: str, now: float) -> str:
        c = self.validate_id_token(token_response["id_token"], nonce, now, token_response.get("access_token"))
        key = (c["iss"], c["sub"])                                 # the account key: never email alone
        account = self.accounts.setdefault(key, {"email": c.get("email")})
        session = secrets.token_urlsafe(16)
        self.sessions[session] = {"account": key, "sid": c.get("sid")}
        return session

    def userinfo_claims(self, op: OpenIDProvider, access_token: str, id_claims: dict) -> dict:
        info = op.userinfo("Bearer " + access_token)
        if info.get("sub") != id_claims["sub"]:                     # Core §5.3.2: sub must match the ID token
            raise OidcError("UserInfo sub does not match ID token sub")
        return info

    def backchannel_logout(self, logout_token: str, now: float) -> int:
        """OpenID Connect Back-Channel Logout 1.0 §2.6 validation; returns the number of sessions ended."""
        c = self._verify(logout_token, now, typ="logout+jwt")
        if BCL_EVENT not in c.get("events", {}):
            raise OidcError("events claim lacks the back-channel logout event")
        if "nonce" in c:
            raise OidcError("logout token must not contain nonce")
        if "sid" not in c and "sub" not in c:
            raise OidcError("logout token needs sid or sub")
        if "exp" not in c or now > c["exp"] + self.LEEWAY:          # exp is REQUIRED (errata set 1)
            raise OidcError("logout token expired or without exp")
        if now - c["iat"] > 300 or c.get("jti") in self.seen_logout_jti or "jti" not in c:
            raise OidcError("logout token stale, replayed or without jti")
        self.seen_logout_jti.add(c["jti"])
        ended = [s for s, v in self.sessions.items()
                 if ("sid" in c and v["sid"] == c["sid"]) or ("sub" in c and v["account"] == (c["iss"], c["sub"]))]
        for s in ended:
            del self.sessions[s]
        return len(ended)
