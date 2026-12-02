"""Wait until both lab realms publish OpenID Provider metadata (max ~3 minutes)."""
import sys
import time
import urllib.request

base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
for _ in range(60):
    try:
        for realm in ("e1-workforce", "e1-customers"):
            urllib.request.urlopen(f"{base}/realms/{realm}/.well-known/openid-configuration", timeout=5)
        print("Keycloak is ready")
        sys.exit(0)
    except Exception:
        time.sleep(3)
print("Keycloak did not become ready; see the log", file=sys.stderr)
sys.exit(1)
