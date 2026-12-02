"""Helpers for Lab 01 (Chapter 4). Standard library plus the `cryptography` package.

TEACHING CODE: a minimal JWT verifier and client-assertion builder so that every check in the
lab is visible. Production code uses a maintained library (for example Nimbus JOSE + JWT or
Spring Security in Java, PyJWT or Authlib in Python) - Chapter 12A explains what such libraries
must check.
"""
from __future__ import annotations

import base64
import json
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def b64u_dec(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def http(method: str, url: str, form: dict | None = None, auth: tuple[str, str] | None = None,
         follow: bool = True) -> tuple[int, dict, bytes]:
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    if auth:
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{auth[0]}:{auth[1]}".encode()).decode())

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener(*( [] if follow else [NoRedirect()] ))
    try:
        with opener.open(req, timeout=20) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def get_json(url: str) -> dict:
    status, _, body = http("GET", url)
    if status != 200:
        raise RuntimeError(f"GET {url} -> {status}")
    return json.loads(body)


# ------------------------------------------------------------------ client authentication (RFC 7523)
def client_assertion(key: ec.EllipticCurvePrivateKey, kid: str, client_id: str, audience: str,
                     jti: str | None = None, lifetime: int = 60, typ: str = "client-authentication+jwt") -> str:
    """A private_key_jwt client assertion signed with ES256.

    `audience` is the authorization server's issuer identifier, which RFC 10070 (Nov 2026, updating
    RFC 7523) requires as the sole `aud` value; the header is explicitly typed
    client-authentication+jwt as RFC 10070 recommends. Keycloak 26.8.2 accepts it - and also still
    accepts the token endpoint URL as audience, which RFC 10070 says MUST NOT be used.
    """
    now = int(time.time())
    header = {"alg": "ES256", "typ": typ, "kid": kid}
    claims = {"iss": client_id, "sub": client_id, "aud": audience, "iat": now, "exp": now + lifetime,
              "jti": jti or secrets.token_urlsafe(16)}
    signing_input = f"{b64u(json.dumps(header).encode())}.{b64u(json.dumps(claims).encode())}".encode()
    r, s = decode_dss_signature(key.sign(signing_input, ec.ECDSA(hashes.SHA256())))
    return signing_input.decode() + "." + b64u(r.to_bytes(32, "big") + s.to_bytes(32, "big"))


# ------------------------------------------------------------------ token verification
class TokenRejected(Exception):
    pass


def _public_key(jwk: dict):
    if jwk["kty"] == "RSA":
        return rsa.RSAPublicNumbers(int.from_bytes(b64u_dec(jwk["e"]), "big"),
                                    int.from_bytes(b64u_dec(jwk["n"]), "big")).public_key()
    if jwk["kty"] == "EC" and jwk.get("crv") == "P-256":
        return ec.EllipticCurvePublicNumbers(int.from_bytes(b64u_dec(jwk["x"]), "big"),
                                             int.from_bytes(b64u_dec(jwk["y"]), "big"), ec.SECP256R1()).public_key()
    raise TokenRejected(f"unsupported key type {jwk.get('kty')}")


def _key_algorithm(jwk: dict) -> str:
    """The one algorithm this key may be used with: its JWK `alg`, else the default for its key type."""
    if jwk.get("alg"):
        return jwk["alg"]
    return {"RSA": "RS256", "EC": "ES256"}.get(jwk.get("kty"), "")


def verify_access_token(token: str, jwks: dict, issuer: str, audience: str, leeway: int = 30,
                        allowed_algs: frozenset = frozenset({"RS256"}), token_type: str = "Bearer") -> dict:
    """Verify algorithm (bound to the key), signature, token type, issuer, audience and lifetime.

    allowed_algs is configured per issuer (Lab 01's realms sign with RS256). token_type is the
    issuer's access-token marker: Keycloak puts typ="Bearer" in the payload; an RFC 9068 issuer
    sets the header typ to "at+jwt" instead. Raises TokenRejected with the reason.
    """
    try:
        h64, p64, s64 = token.split(".")
        header, claims, sig = json.loads(b64u_dec(h64)), json.loads(b64u_dec(p64)), b64u_dec(s64)
        alg = header.get("alg")
        if alg not in allowed_algs:                  # never "none", never an algorithm this issuer does not use
            raise TokenRejected(f"algorithm {alg!r} not allowed for this issuer")
        if header.get("crit"):                       # RFC 7515 4.1.11: no critical extensions are understood here
            raise TokenRejected(f"unsupported critical header parameters {header['crit']!r}")
        keys = [k for k in jwks.get("keys", []) if k.get("kid") == header.get("kid") and k.get("use", "sig") == "sig"]
        if not keys:
            raise TokenRejected("signing key not found in the issuer's JWKS")
        if _key_algorithm(keys[0]) != alg:           # the key, not the token, decides the algorithm
            raise TokenRejected(f"algorithm {alg!r} does not match the key's algorithm {_key_algorithm(keys[0])!r}")
        key, signing_input = _public_key(keys[0]), f"{h64}.{p64}".encode()
        try:
            if alg == "RS256":
                key.verify(sig, signing_input, padding.PKCS1v15(), hashes.SHA256())
            elif alg == "PS256":
                key.verify(sig, signing_input, padding.PSS(padding.MGF1(hashes.SHA256()), 32), hashes.SHA256())
            elif alg == "ES256" and len(sig) == 64:
                key.verify(encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")),
                           signing_input, ec.ECDSA(hashes.SHA256()))
            else:
                raise ValueError("bad signature length")
        except Exception as exc:
            raise TokenRejected("signature invalid") from exc
        if claims.get("typ") != token_type and header.get("typ") != "at+jwt":
            raise TokenRejected(f"not an access token (typ {claims.get('typ')!r})")
        if claims.get("iss") != issuer:
            raise TokenRejected(f"issuer {claims.get('iss')!r} is not {issuer!r}")
        aud = claims.get("aud")
        if audience not in (aud if isinstance(aud, list) else [aud]):
            raise TokenRejected(f"audience {aud!r} does not include {audience!r}")
        exp, nbf = claims.get("exp"), claims.get("nbf", 0)
        if not isinstance(exp, (int, float)) or not isinstance(nbf, (int, float)):
            raise TokenRejected("exp missing or not numeric")
        now = time.time()
        if exp < now - leeway:
            raise TokenRejected("token expired")
        if nbf > now + leeway:
            raise TokenRejected("token not yet valid")
        return claims
    except TokenRejected:
        raise
    except Exception as exc:                         # malformed input of any kind is a rejection
        raise TokenRejected("malformed token") from exc
