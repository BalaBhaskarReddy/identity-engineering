"""Lab 01 initialization: generate the reporting service's key pair and a test user password,
and render the realm files that Keycloak imports. Run once: python3 src/init_lab.py

Writes to .generated/ (git-ignored). The private key and password are ILLUSTRATIVE, generated
locally for this lab only; never reuse them anywhere else.
"""
import json
import os
import secrets
import stat
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from e1lab import b64u

os.umask(0o077)                                                # every file below is created owner-only
LAB = Path(__file__).resolve().parent.parent
GEN = LAB / ".generated"
(GEN / "import").mkdir(parents=True, exist_ok=True)

key = ec.generate_private_key(ec.SECP256R1())
pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
key_path = GEN / "reporting-service-key.pem"
key_path.write_bytes(pem)
os.chmod(key_path, stat.S_IRUSR | stat.S_IWUSR)               # 0600: owner read/write only

nums = key.public_key().public_numbers()
kid = "reporting-" + secrets.token_hex(4)
jwks = {"keys": [{"kty": "EC", "crv": "P-256", "use": "sig", "alg": "ES256", "kid": kid,
                  "x": b64u(nums.x.to_bytes(32, "big")), "y": b64u(nums.y.to_bytes(32, "big"))}]}
password = secrets.token_urlsafe(18)                           # 24 characters; illustrative test credential

workforce = (LAB / "realms" / "e1-workforce.template.json").read_text()
workforce = workforce.replace("@@REPORTING_JWKS@@", json.dumps(jwks).replace('"', '\\"')).replace("@@ASHA_PASSWORD@@", password)
json.loads(workforce)                                          # fail early if the template is broken
for name, text in (("e1-workforce.json", workforce),
                   ("e1-customers.json", (LAB / "realms" / "e1-customers.template.json").read_text())):
    path = GEN / "import" / name
    path.write_text(text)
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)               # 0600: the workforce file holds a test password
(GEN / "lab.json").write_text(json.dumps({"reporting_kid": kid, "asha_password": password}, indent=2))
os.chmod(GEN / "lab.json", stat.S_IRUSR | stat.S_IWUSR)
print(f"Generated key {kid}, realm files in {GEN / 'import'}")
