"""Lab 05 — OAuth 2.0 authorization code with PKCE, and its hardening (Chapters 13 and 14).

Teaching code: an in-process authorization server (AS), resource server (RS) and client, without HTTP. Each method
corresponds to an endpoint and takes the parameters that endpoint would receive. JWT signing and verification are
delegated to PyJWT/cryptography. Identifiers, URLs and secrets are illustrative and generated per run.
"""
import base64
import hashlib
import hmac
import secrets
from dataclasses import dataclass, field
from urllib.parse import parse_qs, urlencode, urlsplit

import jwt
from cryptography.hazmat.primitives.asymmetric import ec


class OAuthError(Exception):
    """error is an RFC 6749 error code; redirect=False means the AS must not redirect (bad client or redirect URI)."""

    def __init__(self, error: str, description: str = "", redirect: bool = True, expired: bool = False):
        super().__init__(f"{error}: {description}")
        self.error, self.description, self.redirect = error, description, redirect
        self.expired = expired          # invalid_token because the token expired: the client may refresh


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def s256(verifier: str) -> str:
    return b64u(hashlib.sha256(verifier.encode()).digest())


def jwk_thumbprint(jwk: dict) -> str:
    import json
    members = {k: jwk[k] for k in ("crv", "kty", "x", "y")}
    return b64u(hashlib.sha256(json.dumps(members, separators=(",", ":"), sort_keys=True).encode()).digest())


@dataclass
class Client:
    client_id: str
    redirect_uris: list
    scopes: set
    grant_types: set = field(default_factory=lambda: {"authorization_code", "refresh_token"})
    secret_hash: str | None = None      # confidential client using client_secret_basic
    jwks: dict | None = None            # confidential client using private_key_jwt (Chapter 14)
    require_par: bool = False           # Chapter 14
    require_dpop: bool = False          # Chapter 14

    @property
    def public(self) -> bool:
        return self.secret_hash is None and self.jwks is None


class AuthorizationServer:
    CODE_TTL, AT_TTL, PAR_TTL, PROOF_WINDOW = 60, 300, 60, 60

    def __init__(self, issuer: str):
        self.issuer, self.key, self.kid = issuer, ec.generate_private_key(ec.SECP256R1()), "as-1"
        self.clients, self.codes, self.refresh, self.families = {}, {}, {}, {}
        self.par, self.devices, self.seen_jti = {}, {}, set()
        self.revoked_families = set()

    # ---- registration ------------------------------------------------------------------------------------
    def register(self, client: Client, secret: str | None = None) -> Client:
        if secret is not None:
            client.secret_hash = hashlib.sha256(secret.encode()).hexdigest()
        self.clients[client.client_id] = client
        return client

    def metadata(self) -> dict:
        """RFC 8414 authorization server metadata (subset)."""
        return {"issuer": self.issuer, "authorization_endpoint": self.issuer + "/authorize",
                "token_endpoint": self.issuer + "/token", "pushed_authorization_request_endpoint": self.issuer + "/par",
                "code_challenge_methods_supported": ["S256"], "dpop_signing_alg_values_supported": ["ES256"],
                "authorization_response_iss_parameter_supported": True,
                "token_endpoint_auth_methods_supported": ["client_secret_basic", "private_key_jwt"]}

    # ---- authorization endpoint ----------------------------------------------------------------------------
    def authorize(self, params: dict, user: str, now: float) -> str:
        """Returns the redirect URL carrying the authorization response (code or error)."""
        client = self.clients.get(params.get("client_id"))
        if client is None:
            raise OAuthError("invalid_client", "unknown client", redirect=False)
        if "request_uri" in params:
            params = self._take_par(params["request_uri"], client, now)
        elif client.require_par:
            raise OAuthError("invalid_request", "this client must use PAR", redirect=False)
        redirect_uri = params.get("redirect_uri")
        if redirect_uri not in client.redirect_uris:            # exact string match, never prefix or pattern
            raise OAuthError("invalid_request", "redirect_uri not registered", redirect=False)
        try:
            if params.get("response_type") != "code":
                raise OAuthError("unsupported_response_type", "only code")
            if params.get("code_challenge_method") != "S256" or not params.get("code_challenge"):
                raise OAuthError("invalid_request", "PKCE with S256 required")
            scope = set(params.get("scope", "").split())
            if not scope or not scope <= client.scopes:
                raise OAuthError("invalid_scope", "scope not allowed for this client")
        except OAuthError as exc:
            return self._redirect(redirect_uri, {"error": exc.error, "state": params.get("state")})
        code = secrets.token_urlsafe(32)
        self.codes[code] = {"client_id": client.client_id, "redirect_uri": redirect_uri, "user": user, "scope": scope,
                            "challenge": params["code_challenge"], "exp": now + self.CODE_TTL, "used": False,
                            "resource": params.get("resource")}
        return self._redirect(redirect_uri, {"code": code, "state": params.get("state")})

    def _redirect(self, uri: str, values: dict) -> str:
        values = {k: v for k, v in values.items() if v is not None}
        values["iss"] = self.issuer                               # RFC 9207 issuer identification
        return uri + ("&" if "?" in uri else "?") + urlencode(values)

    # ---- pushed authorization requests (RFC 9126, Chapter 14) ---------------------------------------------
    def push(self, params: dict, auth: dict, now: float) -> dict:
        client = self.authenticate_client(auth, now)
        if params.get("client_id", client.client_id) != client.client_id or "request_uri" in params:
            raise OAuthError("invalid_request", "bad PAR parameters")
        request_uri = "urn:ietf:params:oauth:request_uri:" + secrets.token_urlsafe(24)
        self.par[request_uri] = {"params": {**params, "client_id": client.client_id}, "exp": now + self.PAR_TTL}
        return {"request_uri": request_uri, "expires_in": self.PAR_TTL}

    def _take_par(self, request_uri: str, client: Client, now: float) -> dict:
        entry = self.par.pop(request_uri, None)                  # one-time use
        if entry is None or entry["exp"] < now or entry["params"]["client_id"] != client.client_id:
            raise OAuthError("invalid_request", "request_uri unknown, expired, used or for another client", redirect=False)
        return entry["params"]

    # ---- client authentication -----------------------------------------------------------------------------
    def authenticate_client(self, auth: dict, now: float) -> Client:
        client = self.clients.get(auth.get("client_id"))
        if client is None:
            raise OAuthError("invalid_client", "unknown client", redirect=False)
        if client.public:
            return client
        if client.secret_hash and "client_secret" in auth:
            digest = hashlib.sha256(auth["client_secret"].encode()).hexdigest()
            if hmac.compare_digest(digest, client.secret_hash):
                return client
        if client.jwks and "client_assertion" in auth:
            return self._verify_client_assertion(client, auth, now)
        raise OAuthError("invalid_client", "client authentication failed", redirect=False)

    def _verify_client_assertion(self, client: Client, auth: dict, now: float) -> Client:
        if auth.get("client_assertion_type") != "urn:ietf:params:oauth:client-assertion-type:jwt-bearer":
            raise OAuthError("invalid_client", "wrong assertion type", redirect=False)
        assertion = auth["client_assertion"]
        try:
            header = jwt.get_unverified_header(assertion)
            key = {k["kid"]: jwt.PyJWK(k) for k in client.jwks["keys"]}[header.get("kid")]
            # Enterprise One profile: typed assertions required. RFC 10070 says clients SHOULD type them and that
            # rejecting untyped JWTs is NOT RECOMMENDED for general-purpose servers; a closed profile may require it.
            if header.get("typ") != "client-authentication+jwt":
                raise OAuthError("invalid_client", "assertion typ must be client-authentication+jwt", redirect=False)
            claims = jwt.decode(assertion, key.key, algorithms=["ES256"], audience=self.issuer, issuer=client.client_id,
                                options={"require": ["iss", "sub", "aud", "exp", "jti"], "verify_exp": False})
        except (KeyError, jwt.PyJWTError) as exc:
            raise OAuthError("invalid_client", f"client assertion invalid: {exc}", redirect=False) from exc
        if claims["aud"] != self.issuer:                          # RFC 10070: the issuer is the sole audience
            raise OAuthError("invalid_client", "aud must be exactly the issuer identifier", redirect=False)
        if claims["sub"] != client.client_id or claims["exp"] < now or claims["exp"] - now > 300:
            raise OAuthError("invalid_client", "sub, expiry or lifetime invalid", redirect=False)
        if claims["jti"] in self.seen_jti:
            raise OAuthError("invalid_client", "assertion replayed", redirect=False)
        self.seen_jti.add(claims["jti"])
        return client

    # ---- token endpoint ------------------------------------------------------------------------------------
    def token(self, form: dict, auth: dict, now: float, dpop: str | None = None) -> dict:
        client = self.authenticate_client(auth, now)
        grant = form.get("grant_type")
        if grant not in client.grant_types:
            raise OAuthError("unauthorized_client", f"{grant} not allowed for this client", redirect=False)
        jkt = self._check_dpop(dpop, "POST", self.issuer + "/token", now) if dpop else None
        if client.require_dpop and jkt is None:
            raise OAuthError("invalid_dpop_proof", "DPoP proof required", redirect=False)
        if grant == "authorization_code":
            return self._code_grant(form, client, now, jkt)
        if grant == "refresh_token":
            return self._refresh_grant(form, client, now, jkt)
        if grant == "client_credentials":
            if client.public:
                raise OAuthError("unauthorized_client", "public clients cannot use client_credentials", redirect=False)
            scope = set(form.get("scope", "").split()) or client.scopes
            if not scope <= client.scopes:
                raise OAuthError("invalid_scope", "scope not allowed", redirect=False)
            return {"access_token": self._access_token(client.client_id, client.client_id, scope, form.get("resource"), now, jkt),
                    "token_type": "DPoP" if jkt else "Bearer", "expires_in": self.AT_TTL}
        if grant == "urn:ietf:params:oauth:grant-type:device_code":
            return self._device_grant(form, client, now)
        raise OAuthError("unsupported_grant_type", grant or "", redirect=False)

    def _code_grant(self, form, client, now, jkt):
        code = self.codes.get(form.get("code"))
        if code is None or code["exp"] < now:
            raise OAuthError("invalid_grant", "unknown or expired code", redirect=False)
        if code["used"]:                                          # replay: revoke what the code produced
            self.revoked_families.add(code.get("family"))
            raise OAuthError("invalid_grant", "code already used; tokens from it revoked", redirect=False)
        code["used"] = True
        if code["client_id"] != client.client_id or code["redirect_uri"] != form.get("redirect_uri"):
            raise OAuthError("invalid_grant", "code was issued to another client or redirect_uri", redirect=False)
        if not hmac.compare_digest(s256(form.get("code_verifier", "")), code["challenge"]):
            raise OAuthError("invalid_grant", "PKCE verification failed", redirect=False)
        return self._issue(client, code["user"], code["scope"], code["resource"], now, jkt, code)

    def _issue(self, client, user, scope, resource, now, jkt, code=None, family=None):
        family = family or secrets.token_hex(8)
        if code is not None:
            code["family"] = family
        rt = secrets.token_urlsafe(32)
        self.refresh[rt] = {"client_id": client.client_id, "user": user, "scope": scope, "family": family,
                            "resource": resource, "used": False, "jkt": jkt}
        return {"access_token": self._access_token(user, client.client_id, scope, resource, now, jkt),
                "token_type": "DPoP" if jkt else "Bearer", "expires_in": self.AT_TTL, "refresh_token": rt,
                "scope": " ".join(sorted(scope))}

    def _refresh_grant(self, form, client, now, jkt):
        entry = self.refresh.get(form.get("refresh_token"))
        if entry is None or entry["client_id"] != client.client_id or entry["family"] in self.revoked_families:
            raise OAuthError("invalid_grant", "unknown, foreign or revoked refresh token", redirect=False)
        if entry["used"]:                                         # reuse of a rotated token: revoke the family
            self.revoked_families.add(entry["family"])
            raise OAuthError("invalid_grant", "refresh token reuse detected; family revoked", redirect=False)
        if entry["jkt"] and entry["jkt"] != jkt:                  # public client: refresh token bound to DPoP key
            raise OAuthError("invalid_grant", "refresh token bound to another DPoP key", redirect=False)
        scope = set(form.get("scope", "").split()) or entry["scope"]
        if not scope <= entry["scope"]:
            raise OAuthError("invalid_scope", "cannot widen scope on refresh", redirect=False)
        entry["used"] = True
        return self._issue(client, entry["user"], scope, entry["resource"], now, jkt, family=entry["family"])

    def _access_token(self, sub, client_id, scope, resource, now, jkt) -> str:
        claims = {"iss": self.issuer, "sub": sub, "client_id": client_id, "aud": resource or self.issuer + "/default-api",
                  "scope": " ".join(sorted(scope)), "iat": int(now), "exp": int(now) + self.AT_TTL,
                  "jti": secrets.token_hex(8)}
        if jkt:
            claims["cnf"] = {"jkt": jkt}
        return jwt.encode(claims, self.key, algorithm="ES256", headers={"kid": self.kid, "typ": "at+jwt"})

    # ---- device authorization grant (RFC 8628) -------------------------------------------------------------
    def device_authorization(self, client_id: str, scope: str, now: float) -> dict:
        client = self.clients[client_id]
        letters = "BCDFGHJKLMNPQRSTVWXZ"                          # no vowels: no accidental words (RFC 8628 §6.1)
        device_code = secrets.token_urlsafe(32)
        user_code = "-".join("".join(secrets.choice(letters) for _ in range(4)) for _ in range(2))
        self.devices[device_code] = {"client": client, "user_code": user_code, "scope": set(scope.split()),
                                     "user": None, "denied": False, "exp": now + 600, "last_poll": 0.0}
        return {"device_code": device_code, "user_code": user_code, "verification_uri": self.issuer + "/device",
                "expires_in": 600, "interval": 5}

    def device_approve(self, user_code: str, user: str, approve: bool = True):
        for d in self.devices.values():
            if d["user_code"] == user_code:
                d["user"], d["denied"] = (user, False) if approve else (None, True)
                return
        raise OAuthError("invalid_request", "unknown user code", redirect=False)

    def _device_grant(self, form, client, now):
        d = self.devices.get(form.get("device_code"))
        if d is None or d["client"].client_id != client.client_id:
            raise OAuthError("invalid_grant", "unknown device code", redirect=False)
        if d["exp"] < now:
            raise OAuthError("expired_token", "device code expired", redirect=False)
        if now - d["last_poll"] < 5:
            d["last_poll"] = now
            raise OAuthError("slow_down", "polling too fast", redirect=False)
        d["last_poll"] = now
        if d["denied"]:
            raise OAuthError("access_denied", "user denied", redirect=False)
        if d["user"] is None:
            raise OAuthError("authorization_pending", "", redirect=False)
        del self.devices[form["device_code"]]
        return self._issue(client, d["user"], d["scope"], None, now, None)

    # ---- DPoP (RFC 9449, Chapter 14) ----------------------------------------------------------------------
    def _check_dpop(self, proof: str, htm: str, htu: str, now: float, access_token: str | None = None) -> str:
        try:
            header = jwt.get_unverified_header(proof)
            if header.get("typ") != "dpop+jwt" or header.get("alg") != "ES256" or "jwk" not in header:
                raise OAuthError("invalid_dpop_proof", "typ, alg or jwk wrong", redirect=False)
            if "d" in header["jwk"]:
                raise OAuthError("invalid_dpop_proof", "private key in proof", redirect=False)
            claims = jwt.decode(proof, jwt.PyJWK(header["jwk"]).key, algorithms=["ES256"],
                                options={"require": ["jti", "htm", "htu", "iat"], "verify_aud": False})
        except jwt.PyJWTError as exc:
            raise OAuthError("invalid_dpop_proof", f"proof invalid: {exc}", redirect=False) from exc
        if claims["htm"] != htm or claims["htu"] != htu:
            raise OAuthError("invalid_dpop_proof", "htm or htu does not match this request", redirect=False)
        if abs(now - claims["iat"]) > self.PROOF_WINDOW:
            raise OAuthError("invalid_dpop_proof", "iat outside acceptance window", redirect=False)
        if claims["jti"] in self.seen_jti:
            raise OAuthError("invalid_dpop_proof", "proof replayed", redirect=False)
        self.seen_jti.add(claims["jti"])
        if access_token is not None and claims.get("ath") != b64u(hashlib.sha256(access_token.encode()).digest()):
            raise OAuthError("invalid_dpop_proof", "ath does not match the access token", redirect=False)
        return jwk_thumbprint(header["jwk"])


class ResourceServer:
    def __init__(self, auth_server: AuthorizationServer, audience: str, url: str):
        self.AS, self.audience, self.url = auth_server, audience, url

    def request(self, method: str, authorization: str, now: float, required_scope: str, dpop: str | None = None) -> dict:
        scheme, _, token = authorization.partition(" ")
        try:
            claims = jwt.decode(token, self.AS.key.public_key(), algorithms=["ES256"], audience=self.audience,
                                issuer=self.AS.issuer, options={"verify_exp": False})
        except jwt.PyJWTError as exc:
            raise OAuthError("invalid_token", str(exc), redirect=False) from exc
        if jwt.get_unverified_header(token).get("typ") != "at+jwt":
            raise OAuthError("invalid_token", "wrong typ", redirect=False)
        if claims["exp"] < now:
            raise OAuthError("invalid_token", "expired", redirect=False, expired=True)
        if "cnf" in claims:                                       # sender-constrained: proof of possession required
            if scheme != "DPoP" or dpop is None:
                raise OAuthError("invalid_token", "DPoP-bound token presented without proof", redirect=False)
            if self.AS._check_dpop(dpop, method, self.url, now, access_token=token) != claims["cnf"]["jkt"]:
                raise OAuthError("invalid_token", "proof key does not match cnf.jkt", redirect=False)
        elif scheme != "Bearer":
            raise OAuthError("invalid_token", "unknown scheme", redirect=False)
        if required_scope not in claims["scope"].split():
            raise OAuthError("insufficient_scope", required_scope, redirect=False)
        return claims


class ClientApp:
    """A public client (native or browser app) that keeps per-transaction state."""

    def __init__(self, client_id: str, redirect_uri: str, as_metadata: dict, dpop: bool = False):
        self.client_id, self.redirect_uri, self.meta = client_id, redirect_uri, as_metadata
        self.pending = {}
        self.dpop_key = ec.generate_private_key(ec.SECP256R1()) if dpop else None

    def start(self, scope: str, resource: str | None = None) -> dict:
        state, verifier = secrets.token_urlsafe(16), secrets.token_urlsafe(48)
        self.pending[state] = {"verifier": verifier, "issuer": self.meta["issuer"]}
        params = {"response_type": "code", "client_id": self.client_id, "redirect_uri": self.redirect_uri,
                  "scope": scope, "state": state, "code_challenge": s256(verifier), "code_challenge_method": "S256"}
        if resource:
            params["resource"] = resource
        return params

    def callback(self, redirect_url: str) -> dict:
        q = {k: v[0] for k, v in parse_qs(urlsplit(redirect_url).query).items()}
        txn = self.pending.pop(q.get("state"), None)
        if txn is None:
            raise OAuthError("invalid_request", "unknown or reused state (CSRF?)", redirect=False)
        if q.get("iss") != txn["issuer"]:                          # RFC 9207 mix-up defence
            raise OAuthError("invalid_request", "iss does not match the AS this request was sent to", redirect=False)
        if "error" in q:
            raise OAuthError(q["error"], "authorization error", redirect=False)
        return {"grant_type": "authorization_code", "code": q["code"], "redirect_uri": self.redirect_uri,
                "code_verifier": txn["verifier"]}

    def dpop_proof(self, htm: str, htu: str, now: float, access_token: str | None = None) -> str:
        nums = self.dpop_key.public_key().public_numbers()
        jwk = {"kty": "EC", "crv": "P-256", "x": b64u(nums.x.to_bytes(32, "big")), "y": b64u(nums.y.to_bytes(32, "big"))}
        claims = {"jti": secrets.token_hex(12), "htm": htm, "htu": htu, "iat": int(now)}
        if access_token:
            claims["ath"] = b64u(hashlib.sha256(access_token.encode()).digest())
        return jwt.encode(claims, self.dpop_key, algorithm="ES256", headers={"typ": "dpop+jwt", "jwk": jwk})


def client_assertion(client_id: str, key, kid: str, audience: str, now: float, typ="client-authentication+jwt") -> str:
    """Private Key JWT (RFC 7523 as updated by RFC 10070): iss = sub = client_id, aud = the AS issuer identifier."""
    return jwt.encode({"iss": client_id, "sub": client_id, "aud": audience, "iat": int(now), "exp": int(now) + 60,
                       "jti": secrets.token_hex(12)}, key, algorithm="ES256", headers={"kid": kid, "typ": typ})

