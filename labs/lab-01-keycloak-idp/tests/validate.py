"""Lab 01 validation: positive and negative checks against the running Keycloak.

Usage: python3 tests/validate.py [base_url]   (default http://localhost:8080)
Exits non-zero if any check fails. Prints one line per check.
"""
import json
import secrets
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from cryptography.hazmat.primitives import serialization  # noqa: E402
from e1lab import TokenRejected, b64u, b64u_dec, client_assertion, get_json, http, verify_access_token  # noqa: E402

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
GEN = Path(__file__).resolve().parent.parent / ".generated"
LAB = json.loads((GEN / "lab.json").read_text())
KEY = serialization.load_pem_private_key((GEN / "reporting-service-key.pem").read_bytes(), None)
API = "https://api.enterprise-one.test/reports"
failures = 0


def check(name, ok, detail=""):
    global failures
    print(("PASS " if ok else "FAIL ") + name + (f" - {detail}" if detail else ""))
    failures += 0 if ok else 1


wf = get_json(f"{BASE}/realms/e1-workforce/.well-known/openid-configuration")
cu = get_json(f"{BASE}/realms/e1-customers/.well-known/openid-configuration")
wf_jwks, cu_jwks = get_json(wf["jwks_uri"]), get_json(cu["jwks_uri"])

# 1. Separate planes: separate issuers and separate signing keys (AP-02).
check("workforce and customer realms have different issuers", wf["issuer"] != cu["issuer"], wf["issuer"])
def key_material(jwks):
    return {k.get("n") or k.get("x") for k in jwks["keys"]}


check("workforce and customer realms share no key material", not (key_material(wf_jwks) & key_material(cu_jwks)),
      f"{len(wf_jwks['keys'])} and {len(cu_jwks['keys'])} keys compared by modulus or curve point")


def token_request(form, auth=None):
    status, _, body = http("POST", wf["token_endpoint"], form, auth=auth)
    return status, json.loads(body or b"{}")


def client_credentials(jti=None):
    return token_request({"grant_type": "client_credentials", "client_id": "e1-reporting-service",
                          "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
                          "client_assertion": client_assertion(KEY, LAB["reporting_kid"], "e1-reporting-service",
                                                               wf["issuer"], jti=jti)})


# 2. A confidential client authenticates with private_key_jwt and receives an audience-restricted token.
status, tok = client_credentials()
check("private_key_jwt client credentials grant succeeds", status == 200 and "access_token" in tok, f"HTTP {status}")
access = tok.get("access_token", "")
try:
    claims = verify_access_token(access, wf_jwks, wf["issuer"], API)
    check("access token verifies: signature, issuer, audience, lifetime", True,
          f"azp={claims.get('azp')} aud={claims.get('aud')} lifetime={claims['exp'] - claims['iat']}s")
    check("access token lifetime is at most 300 seconds", claims["exp"] - claims["iat"] <= 300)
except TokenRejected as exc:
    check("access token verifies: signature, issuer, audience, lifetime", False, str(exc))

# ---- security checks: each of these MUST fail, for the stated reason ----
def rejected(name, token, jwks_, issuer, audience, reason):
    try:
        verify_access_token(token, jwks_, issuer, audience)
        check(name, False, "token was accepted")
    except TokenRejected as exc:
        check(name, reason in str(exc), str(exc))


h, p, sg = access.split(".")
payload = json.loads(b64u_dec(p))
# 3. Audience, issuer and key checks on the real token.
rejected("token rejected for a different audience", access, wf_jwks, wf["issuer"],
         "https://api.enterprise-one.test/payments", "audience")
rejected("token rejected by the customer realm's keys (key lookup)", access, cu_jwks, cu["issuer"], API, "signing key not found")
rejected("token rejected for the customer issuer even with the workforce keys", access, wf_jwks, cu["issuer"], API, "issuer")
# 4. Payload edited (audience changed to another API), signature kept.
payload_t = dict(payload, aud="https://api.enterprise-one.test/payments")
tampered = ".".join([h, b64u(json.dumps(payload_t).encode()), sg])
rejected("tampered payload rejected", tampered, wf_jwks, wf["issuer"], "https://api.enterprise-one.test/payments", "signature invalid")
# 5. A token with alg "none" is rejected by the verifier.
rejected("unsigned (alg none) token rejected", ".".join([b64u(b'{"alg":"none","typ":"JWT"}'), p, ""]),
         wf_jwks, wf["issuer"], API, "not allowed")
# (Expiry, crit, token type and algorithm-to-key binding are tested offline in tests/test_verifier.py:
#  an expired token cannot be produced with the realm's keys without waiting out its lifetime.)

# 6. A replayed client assertion (same jti) is refused.
jti = secrets.token_urlsafe(16)
first, _ = client_credentials(jti)
second, err = client_credentials(jti)
check("replayed client assertion refused", first == 200 and second in (400, 401), f"first {first}, replay {second} {err.get('error')}")

# 7. The private_key_jwt client cannot fall back to a shared secret - not even the secret Keycloak
#    stores for it. Read that dormant secret through the admin API, then try it both ways.
def admin_token():
    env = dict(line.split("=", 1) for line in (GEN / ".env").read_text().split())
    st, _, body = http("POST", f"{BASE}/realms/master/protocol/openid-connect/token",
                       {"grant_type": "password", "client_id": "admin-cli", "username": "lab-admin",
                        "password": env["E1_ADMIN_PASSWORD"]})
    return json.loads(body)["access_token"] if st == 200 else None


def admin_get(path, token):
    import urllib.request
    req = urllib.request.Request(f"{BASE}/admin/realms/e1-workforce{path}", headers={"Authorization": "Bearer " + token})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


adm = admin_token()
if adm is None:
    check("admin API reachable to read the client's stored secret", False, "bootstrap admin token refused")
else:
    client = admin_get("/clients?clientId=e1-reporting-service", adm)[0]
    stored = admin_get(f"/clients/{client['id']}/client-secret", adm).get("value", "")
    s1, e1 = token_request({"grant_type": "client_credentials"}, auth=("e1-reporting-service", stored))
    s2, e2 = token_request({"grant_type": "client_credentials", "client_id": "e1-reporting-service", "client_secret": stored})
    check("stored secret refused for a private_key_jwt client (basic and post)",
          bool(stored) and client.get("clientAuthenticatorType") == "client-jwt" and s1 == 400 and s2 == 400
          and e1.get("error") == e2.get("error") == "invalid_client",
          f"authenticator {client.get('clientAuthenticatorType')}, stored secret {len(stored)} chars, HTTP {s1}/{s2} {e1.get('error')}")

# 8. The browser client cannot use the resource owner password grant.
status, err = token_request({"grant_type": "password", "client_id": "e1-hr-portal", "username": "asha",
                             "password": LAB["asha_password"], "scope": "openid"})
check("password grant refused for the HR portal", status in (400, 401), f"HTTP {status} {err.get('error')}")

# 9. An authorization request without PKCE is refused for the HR portal.
q = urllib.parse.urlencode({"client_id": "e1-hr-portal", "response_type": "code", "scope": "openid",
                            "redirect_uri": "https://hr.enterprise-one.test/callback", "state": "s1"})
status, headers, _ = http("GET", f"{wf['authorization_endpoint']}?{q}", follow=False)
loc = headers.get("Location", headers.get("location", ""))
check("authorization request without PKCE refused", status in (302, 303) and "error=invalid_request" in loc,
      f"HTTP {status} {urllib.parse.unquote(loc.split('error_description=')[-1].split('&')[0]) if 'error' in loc else loc}")

# 10. An unregistered redirect URI is refused (no redirect to the attacker).
q = urllib.parse.urlencode({"client_id": "e1-hr-portal", "response_type": "code", "scope": "openid",
                            "redirect_uri": "https://evil.example/callback", "code_challenge": "x" * 43,
                            "code_challenge_method": "S256"})
status, headers, body = http("GET", f"{wf['authorization_endpoint']}?{q}", follow=False)
check("unregistered redirect URI refused without redirecting",
      status == 400 and "evil.example" not in headers.get("Location", headers.get("location", "")),
      f"HTTP {status}")

print(f"\n{'All checks passed' if not failures else f'{failures} check(s) FAILED'}")
sys.exit(1 if failures else 0)
