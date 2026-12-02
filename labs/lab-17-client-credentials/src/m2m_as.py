"""Lab 17 — A machine-to-machine authorization server for the client credentials grant (Chapter 34; C-07).

Extends Lab 18's authorization server (itself Lab 05's) with: client_secret_basic with overlapping secret versions for
rotation; tls_client_auth (RFC 8705 §2.1) by a registered SAN URI over a real TLS connection; resource indicators
(RFC 8707) checked against a per-client allowlist; certificate-bound access tokens (`cnf.x5t#S256`, RFC 8705 §3)
whenever the client connected with a certificate; no refresh tokens (RFC 6749 §4.4.3). Served over HTTPS with optional
client certificates so that one endpoint supports all three authentication methods. Teaching code.
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import ssl
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import jwt
from cryptography import x509

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "..", "lab-18-private-key-jwt", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lab-20-ca-pki", "src"))
from ca import x5t_s256  # noqa: E402
from pkjwt import JwksUriAuthorizationServer  # noqa: E402  (puts Lab 05 on the path)
from oauth_lab import OAuthError  # noqa: E402


class M2MAuthorizationServer(JwksUriAuthorizationServer):
    AT_TTL = 300

    def __init__(self, issuer, jwks_cache, clock=time.time):
        super().__init__(issuer, jwks_cache, clock)
        self.clock = clock
        self.secret_versions: dict[str, list[tuple[str, float]]] = {}   # client_id -> [(sha256 hex, not_after)]
        self.tls_clients: dict[str, str] = {}                             # client_id -> registered SAN URI
        self.resources: dict[str, set[str]] = {}                          # client_id -> allowed resource indicators

    # ---- registration --------------------------------------------------------------------------------------
    def add_secret(self, client_id: str, secret: str, not_after: float = float("inf")) -> None:
        self.secret_versions.setdefault(client_id, []).append((hashlib.sha256(secret.encode()).hexdigest(), not_after))
        self.clients[client_id].secret_hash = "rotating"      # marks the client confidential for Lab 05's checks

    def register_tls_client(self, client, san_uri: str):
        client.secret_hash = "mtls"
        self.tls_clients[client.client_id] = san_uri
        return self.register(client)

    # ---- client authentication -----------------------------------------------------------------------------
    def authenticate_client(self, auth: dict, now: float):
        cid = auth.get("client_id")
        if cid in self.tls_clients:
            der = auth.get("client_cert")
            if der is None:
                raise OAuthError("invalid_client", "tls_client_auth requires a client certificate", redirect=False)
            san = x509.load_der_x509_certificate(der).extensions.get_extension_for_class(x509.SubjectAlternativeName).value
            if self.tls_clients[cid] not in san.get_values_for_type(x509.UniformResourceIdentifier):
                raise OAuthError("invalid_client", "certificate does not match the registered SAN URI", redirect=False)
            return self.clients[cid]
        if cid in self.secret_versions and "client_secret" in auth:
            digest = hashlib.sha256(auth["client_secret"].encode()).hexdigest()
            for stored, not_after in self.secret_versions[cid]:
                if hmac.compare_digest(stored, digest):
                    if now > not_after:
                        raise OAuthError("invalid_client", "client secret version has expired", redirect=False)
                    return self.clients[cid]
            raise OAuthError("invalid_client", "client authentication failed", redirect=False)
        return super().authenticate_client(auth, now)

    # ---- token endpoint ------------------------------------------------------------------------------------
    def client_credentials(self, form: dict, auth: dict) -> dict:
        now = self.clock()
        client = self.authenticate_client(auth, now)
        if form.get("grant_type") != "client_credentials":
            raise OAuthError("unsupported_grant_type", form.get("grant_type", ""), redirect=False)
        if client.public:                                  # no credential, no client credentials grant
            raise OAuthError("unauthorized_client", "public clients cannot use client_credentials", redirect=False)
        if "client_credentials" not in client.grant_types:
            raise OAuthError("unauthorized_client", "client_credentials not allowed for this client", redirect=False)
        resource = form.get("resource")
        if resource not in self.resources.get(client.client_id, set()):
            raise OAuthError("invalid_target", f"resource {resource} not allowed for this client", redirect=False)
        scope = set(form.get("scope", "").split()) or client.scopes
        if not scope <= client.scopes:
            raise OAuthError("invalid_scope", "scope not allowed", redirect=False)
        claims = {"iss": self.issuer, "sub": client.client_id, "client_id": client.client_id, "aud": resource,
                  "scope": " ".join(sorted(scope)), "iat": int(now), "exp": int(now) + self.AT_TTL, "jti": secrets.token_hex(8)}
        if auth.get("client_cert"):                       # certificate-bound whenever the client used mTLS
            claims["cnf"] = {"x5t#S256": x5t_s256(x509.load_der_x509_certificate(auth["client_cert"]))}
        token = jwt.encode(claims, self.key, algorithm="ES256", headers={"kid": self.kid, "typ": "at+jwt"})
        return {"access_token": token, "token_type": "Bearer", "expires_in": self.AT_TTL, "scope": claims["scope"]}


def https_server(handler_factory, cert_pem: str, key_pem: str, trust_pem: str) -> ThreadingHTTPServer:
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler_factory)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(cert_pem, key_pem)
    ctx.load_verify_locations(trust_pem)
    ctx.verify_mode = ssl.CERT_OPTIONAL                   # a certificate, if sent, must chain to the trusted CA
    httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def token_endpoint(as_: M2MAuthorizationServer):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            form = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()))
            auth = {k: form.pop(k) for k in ("client_id", "client_assertion", "client_assertion_type") if k in form}
            basic = self.headers.get("Authorization", "")
            if basic.startswith("Basic "):
                cid, _, secret = base64.b64decode(basic[6:]).decode().partition(":")
                auth.update(client_id=urllib.parse.unquote_plus(cid), client_secret=urllib.parse.unquote_plus(secret))
            der = self.connection.getpeercert(binary_form=True)
            if der:
                auth["client_cert"] = der
            try:
                body, status = as_.client_credentials(form, auth), 200
            except OAuthError as exc:
                body = {"error": exc.error, "error_description": exc.description}
                status = 401 if exc.error == "invalid_client" else 400
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            if status == 401 and basic:
                self.send_header("WWW-Authenticate", 'Basic realm="token"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    return Handler


def resource_endpoint(as_: M2MAuthorizationServer, audience: str, required_scope: str, require_binding: bool):
    """An RS that validates the JWT access token and, for bound tokens, the presented client certificate."""
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            status, body = 200, {"ok": True}
            try:
                token = self.headers.get("Authorization", "").removeprefix("Bearer ")
                if jwt.get_unverified_header(token).get("typ") != "at+jwt":
                    raise ValueError("not an access token")
                claims = jwt.decode(token, as_.key.public_key(), algorithms=["ES256"], audience=audience, issuer=as_.issuer)
                bound = claims.get("cnf", {}).get("x5t#S256")
                der = self.connection.getpeercert(binary_form=True)
                if bound:
                    if not der or x5t_s256(x509.load_der_x509_certificate(der)) != bound:
                        raise ValueError("certificate does not match cnf x5t#S256")
                elif require_binding:
                    raise ValueError("this API requires certificate-bound tokens")
                if required_scope not in claims["scope"].split():
                    status, body = 403, {"error": "insufficient_scope"}
                else:
                    body["client_id"] = claims["client_id"]
            except (ValueError, jwt.PyJWTError) as exc:
                status, body = 401, {"error": "invalid_token", "error_description": str(exc)}
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    return Handler
