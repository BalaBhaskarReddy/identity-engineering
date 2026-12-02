"""Lab 16 - an API gateway PEP and a fine-grained policy decision for Enterprise One's accounts API (Chapter 45).

TEACHING CODE (Python 3.13, PyJWT 2.15, cryptography 50, real OPA 1.22.4 for the AZ-02 decision).
The gateway C-18 performs coarse admission (AZ-01): token validation (JWT or opaque via introspection), audience,
scope, rate limits; it publishes RFC 9728 protected resource metadata and answers with RFC 6750 / RFC 9728 /
RFC 9470 challenges. The service-level decision (AZ-02: object, function and property level, step-up) is made by OPA
with policy/api.rego. Identifiers are illustrative; keys are generated per run; nothing here is a real credential.
"""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

LAB = Path(__file__).resolve().parents[1]
RESOURCE = "https://api.enterprise-one.example/accounts"
METADATA_URL = "https://api.enterprise-one.example/.well-known/oauth-protected-resource/accounts"
ISSUER = "https://login.enterprise-one.example"


def opa_binary() -> str:
    for c in (os.environ.get("OPA"), str(Path.home() / ".cache/identity-engineering/bin/opa"), shutil.which("opa")):
        if c and Path(c).exists():
            return c
    raise FileNotFoundError("OPA not found: run `make tools` or set OPA=/path/to/opa")


class AuthorizationServer:
    """Stand-in for the customer AS C-03: signs JWT access tokens and keeps opaque ones for introspection."""

    def __init__(self):
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.opaque, self.revoked = {}, set()

    def jwt_token(self, now, **claims) -> str:
        base = {"iss": ISSUER, "aud": RESOURCE, "iat": int(now), "exp": int(now) + 300, "jti": secrets.token_hex(8)}
        return jwt.encode({**base, **claims}, self.key, algorithm="ES256", headers={"typ": "at+jwt", "kid": "c03-1"})

    def opaque_token(self, now, **claims) -> str:
        handle = secrets.token_urlsafe(32)
        self.opaque[handle] = {"iss": ISSUER, "aud": RESOURCE, "exp": int(now) + 300, **claims}
        return handle

    def introspect(self, token, now) -> dict:
        """RFC 7662: an inactive token reveals nothing else."""
        c = self.opaque.get(token)
        if c is None or token in self.revoked or c["exp"] <= now:
            return {"active": False}
        return {"active": True, **c}


@dataclass
class Response:
    status: int
    headers: dict = field(default_factory=dict)
    body: dict = field(default_factory=dict)
    reasons: list = field(default_factory=list)


class TokenBucket:
    def __init__(self, capacity: int, per_second: float):
        self.capacity, self.rate, self.buckets = capacity, per_second, {}

    def take(self, key: str, now: float) -> float:
        """Returns 0 if allowed, else the seconds until a token is available."""
        tokens, last = self.buckets.get(key, (self.capacity, now))
        tokens = min(self.capacity, tokens + (now - last) * self.rate)
        if tokens >= 1:
            self.buckets[key] = (tokens - 1, now)
            return 0.0
        self.buckets[key] = (tokens, now)
        return (1 - tokens) / self.rate


ROUTES = {  # method + template -> scope the gateway checks coarsely (AZ-01); OPA repeats it (defence in depth)
    ("GET", "/accounts/{id}"): "accounts:read",
    ("PATCH", "/accounts/{id}"): "accounts:write",
    ("POST", "/accounts/{id}/payments"): "payments:initiate",
    ("POST", "/admin/accounts/{id}/freeze"): "accounts:admin",
}


def match(method: str, path: str):
    parts = path.strip("/").split("/")
    for (m, template), scope in ROUTES.items():
        t = template.strip("/").split("/")
        if m == method and len(t) == len(parts) and all(a == b or a == "{id}" for a, b in zip(t, parts)):
            return f"{m} {template}", parts[t.index("{id}")] if "{id}" in t else None, scope
    return None, None, None


class Gateway:
    INTROSPECTION_CACHE = 30   # seconds; never longer than the token's own exp

    def __init__(self, as_: AuthorizationServer, accounts: dict, api_keys: dict | None = None, opa: str | None = None):
        self.AS, self.accounts, self.api_keys = as_, accounts, api_keys or {}
        self.opa = opa if opa is not None else opa_binary()
        self.limits = TokenBucket(capacity=5, per_second=1.0)
        self.cache, self.log = {}, []

    def protected_resource_metadata(self) -> dict:
        """RFC 9728 document served at METADATA_URL; `resource` MUST equal the resource identifier (RFC 9728 §3.3)."""
        return {"resource": RESOURCE, "authorization_servers": [ISSUER], "bearer_methods_supported": ["header"],
                "scopes_supported": sorted(set(ROUTES.values())), "resource_name": "Enterprise One accounts API",
                "dpop_bound_access_tokens_required": False}

    def _challenge(self, status, error=None, **params) -> Response:
        items = [f'resource_metadata="{METADATA_URL}"'] + ([f'error="{error}"'] if error else [])
        items += [f'{k}="{v}"' for k, v in params.items()]
        return Response(status, {"WWW-Authenticate": "Bearer " + ", ".join(items)}, reasons=[error or "no token"])

    def validate(self, token: str, now: float) -> dict:
        """AZ-01 token validation. JWTs locally; anything else by introspection with a bounded cache."""
        if token.count(".") == 2:
            header = jwt.get_unverified_header(token)
            if header.get("typ") not in ("at+jwt", "application/at+jwt"):   # RFC 9068 §4: refuse ID tokens, other JWTs
                raise ValueError("typ is not at+jwt")
            claims = jwt.decode(token, self.AS.key.public_key(), algorithms=["ES256"],   # allow-list, never from header
                                audience=RESOURCE, issuer=ISSUER,
                                options={"require": ["exp", "iat", "sub", "client_id", "jti"],
                                         "verify_exp": False, "verify_iat": False, "verify_nbf": False})
            if claims["exp"] + 30 <= now:                       # explicit clock (30 s leeway) for deterministic tests
                raise ValueError("token has expired")
            return claims
        cached = self.cache.get(token)
        if cached and cached[0] > now:
            return cached[1]
        result = self.AS.introspect(token, now)
        if not result.get("active") or result.get("aud") != RESOURCE:
            raise ValueError("inactive or wrong audience")
        self.cache[token] = (min(now + self.INTROSPECTION_CACHE, result["exp"]), result)
        return result

    def decide(self, opa_input: dict) -> dict:
        query = "x := {\"allow\": data.e1.api.allow, \"deny\": data.e1.api.deny}"
        out = subprocess.run([self.opa, "eval", "--format", "json", "--stdin-input", "-d", str(LAB / "policy" / "api.rego"),
                              query], input=json.dumps(opa_input), capture_output=True, text=True, check=True, timeout=20)
        return json.loads(out.stdout)["result"][0]["bindings"]["x"]

    def handle(self, method: str, path: str, headers: dict, body: dict | None = None, now: float | None = None,
               client_ip: str = "198.51.100.7") -> Response:
        now = time.time() if now is None else now
        if "access_token=" in path:                             # RFC 6750 query form leaks into logs: refuse
            return Response(400, reasons=["token in URI query refused"])
        route, object_id, scope = match(method, path.split("?")[0])
        if "X-API-Key" in headers:                              # identifies a client application, never a user
            if path == "/status" and headers["X-API-Key"] in self.api_keys:
                return Response(200, body={"status": "ok"}, reasons=["api key: status only"])
            return Response(401, reasons=["API key cannot authorize access to customer data"])
        auth = headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            wait = self.limits.take("ip:" + client_ip, now)
            return Response(429, {"Retry-After": str(int(wait) + 1)}, reasons=["rate limited"]) if wait else self._challenge(401)
        try:
            claims = self.validate(auth[7:], now)
        except (jwt.PyJWTError, ValueError) as exc:
            return self._challenge(401, "invalid_token", error_description=str(exc).replace('"', "'"))
        wait = self.limits.take(f"client:{claims.get('client_id')}:{route}", now)
        if wait:
            return Response(429, {"Retry-After": str(int(wait) + 1)}, reasons=["rate limited"])
        if route is None:
            return Response(404, reasons=["unknown route"])
        granted = claims.get("scope", "").split()
        if scope not in granted:
            return self._challenge(403, "insufficient_scope", scope=scope)
        account = self.accounts.get(object_id)
        if account is None:
            return Response(404, reasons=["no such object"])
        opa_input = {"route": route, "now": now, "body": body or {},
                     "token": {"sub": claims["sub"], "scope": granted, "roles": claims.get("roles", []),
                               "acr": claims.get("acr", "aal1"), "auth_time": claims.get("auth_time", 0)},
                     "resource": {"owner": account["owner"], "delegates": account.get("delegates", [])}}
        try:
            decision = self.decide(opa_input)
        except (subprocess.SubprocessError, OSError, KeyError, json.JSONDecodeError):
            self._record(claims, route, "error", ["PDP unavailable: fail closed"])
            return Response(503, reasons=["PDP unavailable: fail closed"])
        reasons = sorted(decision["deny"])
        self._record(claims, route, "permit" if decision["allow"] else "deny", reasons)
        if decision["allow"]:
            visible = {"id", "nickname", "balance", "currency", "statement_language"}
            return Response(200, body={k: v for k, v in account.items() if k in visible}, reasons=["permit"])
        if any("BOLA" in r for r in reasons):
            return Response(404, reasons=reasons)               # do not confirm that someone else's object exists
        if any("step-up" in r for r in reasons):                # RFC 9470 challenge
            return Response(401, {"WWW-Authenticate": 'Bearer error="insufficient_user_authentication", '
                                                      'acr_values="aal2", max_age="300"'}, reasons=reasons)
        return Response(403, reasons=reasons)

    def _record(self, claims, route, decision, reasons):
        """Decision log for C-38: identifiers and reasons, never the token itself."""
        self.log.append({"jti": claims.get("jti"), "sub": claims.get("sub"), "client_id": claims.get("client_id"),
                         "route": route, "decision": decision, "reasons": reasons})
