"""Obtain a token for the reporting service and print its decoded header and claims.
Usage: python3 src/show_token.py [base_url]
"""
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization

from e1lab import b64u_dec, client_assertion, get_json, http

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
GEN = Path(__file__).resolve().parent.parent / ".generated"
lab = json.loads((GEN / "lab.json").read_text())
key = serialization.load_pem_private_key((GEN / "reporting-service-key.pem").read_bytes(), None)
meta = get_json(f"{BASE}/realms/e1-workforce/.well-known/openid-configuration")
status, _, body = http("POST", meta["token_endpoint"], {
    "grant_type": "client_credentials", "client_id": "e1-reporting-service",
    "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
    "client_assertion": client_assertion(key, lab["reporting_kid"], "e1-reporting-service", meta["issuer"])})
token = json.loads(body)["access_token"]
h, p, _ = token.split(".")
print(json.dumps({"header": json.loads(b64u_dec(h)), "claims": json.loads(b64u_dec(p))}, indent=2))
