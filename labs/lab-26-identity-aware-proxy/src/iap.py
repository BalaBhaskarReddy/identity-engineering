"""Lab 26 - an identity-aware access proxy (C-19) in front of internal web applications (teaching code, Python 3.13).

Every request must arrive over TLS with a device certificate from the device CA (the device identity of Chapter 31A)
and a bearer ID token from the workforce IdP (C-01). The proxy checks the token, looks the device up in device
management, applies the route's policy, strips any identity headers the client sent, and forwards to the backend with
its own short-lived signed assertion. Backends accept requests only with a valid assertion for their own audience.
Real TLS 1.3 sockets; the IdP, device inventory and backends are illustrative.
"""
import http.client
import json
import ssl
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import jwt

IAP_ISS = "https://iap.enterprise-one.example"
HOP_HEADERS = {"connection", "keep-alive", "transfer-encoding", "upgrade", "host", "authorization", "content-length"}


class Policy:
    def __init__(self, idp_key, issuer, audience, devices: dict, routes: dict, assertion_key, max_auth_age=8 * 3600):
        self.idp_key, self.issuer, self.audience, self.devices, self.routes = idp_key, issuer, audience, devices, routes
        self.assertion_key, self.max_auth_age = assertion_key, max_auth_age

    def route(self, path):
        best = max((p for p in self.routes if path == p or path.startswith(p.rstrip("/") + "/")), key=len, default=None)
        return self.routes.get(best)

    def evaluate(self, path: str, token: str | None, device_cn: str | None, now: float) -> tuple[dict | None, str]:
        r = self.route(path)
        if r is None:
            return None, "no route: default deny"
        if not device_cn:
            return None, "no device certificate"
        if not token:
            return None, "no ID token: redirect to sign-in"
        try:
            c = jwt.decode(token, self.idp_key, algorithms=["EdDSA"], audience=self.audience, issuer=self.issuer,
                           options={"require": ["exp", "iat", "sub", "auth_time"]})
        except jwt.ExpiredSignatureError:
            return None, "ID token expired: redirect to sign-in"
        except jwt.InvalidTokenError as e:
            return None, f"ID token rejected: {type(e).__name__}"
        if now - c["auth_time"] > self.max_auth_age:
            return None, "authentication too old: reauthenticate"
        dev = self.devices.get(device_cn)
        if dev is None or dev.get("owner") != c["sub"]:
            return None, "device is not registered to this user"
        if r.get("require_compliant") and not dev.get("compliant"):
            return None, "device is not compliant"
        if r["group"] not in c.get("groups", []):
            return None, "user lacks the application's group"
        return {**r, "sub": c["sub"], "email": c.get("email"), "groups": c.get("groups", []), "device": device_cn}, "allowed"


class IapHandler(BaseHTTPRequestHandler):
    server_version = "e1-iap"

    def log_message(self, *a):
        pass

    def _deny(self, code, reason):
        body = json.dumps({"error": "access_denied", "reason": reason}).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        self.server.decisions.append({"path": self.path, "allow": False, "reason": reason})

    def do_GET(self):
        cert = self.connection.getpeercert() or {}
        cn = next((v for rdn in cert.get("subject", ()) for k, v in rdn if k == "commonName"), None)
        auth = self.headers.get("Authorization", "")
        token = auth[7:] if auth.startswith("Bearer ") else None
        ctx, reason = self.server.policy.evaluate(self.path, token, cn, time.time())
        if ctx is None:
            return self._deny(401 if "sign-in" in reason or "reauthenticate" in reason else 403, reason)
        now = int(time.time())
        assertion = jwt.encode({"iss": IAP_ISS, "aud": ctx["audience"], "sub": ctx["sub"], "email": ctx["email"],
                                "groups": ctx["groups"], "device": ctx["device"], "iat": now, "exp": now + 60},
                               self.server.policy.assertion_key, algorithm="EdDSA")
        headers = {k: v for k, v in self.headers.items()
                   if k.lower() not in HOP_HEADERS and not k.lower().startswith("x-e1-")}   # strip spoofable identity headers
        headers["X-E1-IAP-Assertion"] = assertion
        host, port = ctx["backend"]
        conn = http.client.HTTPConnection(host, port, timeout=5)
        conn.request("GET", self.path, headers=headers)
        resp = conn.getresponse()
        data = resp.read()
        self.send_response(resp.status)
        self.send_header("Content-Type", resp.getheader("Content-Type", "application/json"))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        self.server.decisions.append({"path": self.path, "allow": True, "reason": "allowed", "sub": ctx["sub"]})


class BackendHandler(BaseHTTPRequestHandler):
    """An internal application that trusts only the proxy's assertion for its own audience."""

    def log_message(self, *a):
        pass

    def do_GET(self):
        a = self.headers.get("X-E1-IAP-Assertion")
        try:
            if not a:
                raise jwt.InvalidTokenError("missing assertion")
            c = jwt.decode(a, self.server.iap_key, algorithms=["EdDSA"], audience=self.server.audience, issuer=IAP_ISS,
                           options={"require": ["exp", "sub"]})
            code, body = 200, {"app": self.server.audience, "user": c["sub"], "device": c["device"],
                               "client_supplied_x_e1_user": self.headers.get("X-E1-User")}
        except jwt.InvalidTokenError as e:
            code, body = 401, {"error": "not via the access proxy", "detail": type(e).__name__}
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def start_backend(iap_public_key, audience):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), BackendHandler)
    srv.iap_key, srv.audience = iap_public_key, audience
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def start_proxy(policy: Policy, cert, key, device_ca):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(cert, key)
    ctx.load_verify_locations(device_ca)
    ctx.verify_mode = ssl.CERT_REQUIRED          # no device certificate, no TLS session
    srv = ThreadingHTTPServer(("127.0.0.1", 0), IapHandler)
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    srv.policy, srv.decisions = policy, []
    srv.handle_error = lambda *a: None           # failed handshakes are expected in the tests
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
