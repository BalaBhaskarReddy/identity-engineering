"""Lab 23 — Service-to-service authentication and authorization: X.509-SVID mutual TLS plus Txn-Token propagation
(Chapter 30). SVIDs come from Lab 21's SPIRE teaching model; TLS 1.3 handshakes are real (Python ssl/OpenSSL).

Each hop answers two questions separately: *which workload is calling?* (the peer SPIFFE ID from the mTLS handshake)
and *on whose behalf, for what transaction?* (a Txn-Token shaped per draft-ietf-oauth-transaction-tokens-11).
Teaching code: JSON lines over TLS instead of HTTP; the Txn-Token travels in a field named after the `Txn-Token` header.
"""
import json
import secrets
import socket
import ssl
import tempfile
import threading
import time

import jwt
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import ec

TXN_TYP = "txntoken+jwt"
TOKEN_EXCHANGE = "urn:ietf:params:oauth:grant-type:token-exchange"
TXN_TOKEN_TYPE = "urn:ietf:params:oauth:token-type:txn_token"


class Denied(Exception):
    pass


def spiffe_id_of(der: bytes) -> str:
    san = x509.load_der_x509_certificate(der).extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    uris = [u for u in san.get_values_for_type(x509.UniformResourceIdentifier) if u.startswith("spiffe://")]
    if len(uris) != 1:
        raise Denied("peer certificate must carry exactly one SPIFFE ID")
    return uris[0]


def svid_files(svid: dict, bundle_pem: str) -> tuple[str, str, str]:
    d = tempfile.mkdtemp(prefix="lab23-svid-")
    paths = (f"{d}/svid.pem", f"{d}/svid.key", f"{d}/bundle.pem")
    for p, data in zip(paths, (svid["x509_svid"], svid["x509_svid_key"], bundle_pem)):
        with open(p, "w") as f:
            f.write(data)
    return paths


def tls_context(svid: dict, bundle_pem: str, server: bool) -> ssl.SSLContext:
    """SPIFFE-style mTLS: trust the trust domain's bundle, present our SVID, authenticate peers by SPIFFE ID
    (checked after the handshake), not by DNS host name."""
    cert, key, bundle = svid_files(svid, bundle_pem)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER if server else ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(cert, key)
    ctx.load_verify_locations(bundle)
    if not server:
        ctx.check_hostname = False                 # identity is matched on the SPIFFE ID below
    ctx.verify_mode = ssl.CERT_REQUIRED
    return ctx


class TransactionTokenService:
    """One logical TTS per trust domain. Only edge workloads may request Txn-Tokens."""

    def __init__(self, trust_domain: str, external_issuer: str, external_key, edge_workloads: set[str], clock=time.time):
        self.td, self.ext_iss, self.ext_key, self.edge, self.clock = trust_domain, external_issuer, external_key, edge_workloads, clock
        self.key, self.kid = ec.generate_private_key(ec.SECP256R1()), secrets.token_hex(6)

    def exchange(self, requester: str, form: dict) -> str:
        if requester not in self.edge:
            raise Denied(f"{requester} may not request transaction tokens")
        if form.get("grant_type") != TOKEN_EXCHANGE or form.get("requested_token_type") != TXN_TOKEN_TYPE:
            raise Denied("not a Txn-Token request")
        if form.get("audience") != self.td:
            raise Denied("audience must be this trust domain")
        if form.get("subject_token_type") == TXN_TOKEN_TYPE:
            return self._replace(form)
        try:
            ext = jwt.decode(form["subject_token"], self.ext_key.public_key(), algorithms=["ES256"],
                             audience="https://api.enterprise-one.test", issuer=self.ext_iss)
        except jwt.PyJWTError as exc:
            raise Denied(f"subject token rejected: {exc}") from exc
        wanted = set(form["scope"].split())
        if not wanted <= set(ext.get("scope", "").split()):
            raise Denied("requested scope exceeds the subject token's scope")
        now = int(self.clock())
        claims = {"iat": now, "aud": self.td, "exp": now + 60, "txn": secrets.token_hex(12), "sub": ext["sub"],
                  "scope": " ".join(sorted(wanted)), "req_wl": requester,
                  "tctx": json.loads(form.get("request_details", "{}")),
                  "rctx": json.loads(form.get("request_context", "{}"))}
        return jwt.encode(claims, self.key, algorithm="ES256", headers={"typ": TXN_TYP, "kid": self.kid})

    def _replace(self, form: dict) -> str:
        old = self.verify(form["subject_token"])                   # expired tokens are never replaced
        if not set(form["scope"].split()) <= set(old["scope"].split()):
            raise Denied("a replacement Txn-Token must not expand permitted actions")
        now = int(self.clock())
        new = dict(old, iat=now, exp=now + 60, scope=form["scope"])  # txn, sub and aud carried unchanged
        return jwt.encode(new, self.key, algorithm="ES256", headers={"typ": TXN_TYP, "kid": self.kid})

    def verify(self, token: str) -> dict:
        try:
            header = jwt.get_unverified_header(token)
            if header.get("typ") != TXN_TYP:
                raise Denied(f"not a Txn-Token (typ={header.get('typ')})")
            return jwt.decode(token, self.key.public_key(), algorithms=["ES256"], audience=self.td,
                              options={"require": ["iat", "aud", "exp", "txn", "sub", "scope", "req_wl"]})
        except jwt.PyJWTError as exc:
            raise Denied(f"Txn-Token rejected: {exc}") from exc


class Service:
    """A workload that accepts mTLS from listed peers, requires a Txn-Token, and may call one downstream service."""

    def __init__(self, name: str, svid: dict, bundle_pem: str, tts: TransactionTokenService, allowed_peers: set[str],
                 required_scope: str, downstream=None, limit=None):
        self.name, self.svid, self.bundle, self.tts = name, svid, bundle_pem, tts
        self.allowed_peers, self.required_scope, self.downstream, self.limit = allowed_peers, required_scope, downstream, limit
        self.audit = []
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self.ctx = tls_context(svid, bundle_pem, server=True)
        threading.Thread(target=self._serve, daemon=True).start()

    def decide(self, peer: str, msg: dict) -> dict:
        if peer not in self.allowed_peers:                                     # workload-level (AZ-06)
            raise Denied(f"peer {peer} not allowed to call {self.name}")
        txn = self.tts.verify(msg.get("Txn-Token", ""))                         # transaction-level context
        if self.required_scope not in txn["scope"].split():
            raise Denied(f"Txn-Token scope lacks {self.required_scope}")
        if self.limit:                                                         # fail closed: no amount, no pass
            try:
                amount = float(txn["tctx"]["amount"])
            except (KeyError, TypeError, ValueError):
                raise Denied("transaction context has no valid amount") from None
            if not amount <= self.limit:                                       # also refuses NaN
                raise Denied("amount above this service's limit")
        self.audit.append({"peer": peer, "sub": txn["sub"], "txn": txn["txn"], "op": msg.get("op")})
        if self.downstream:
            target_port, target_id = self.downstream
            return call(self.svid, self.bundle, target_port, target_id, {"op": "post-entry", "Txn-Token": msg["Txn-Token"]})
        return {"ok": True, "by": self.name, "sub": txn["sub"], "txn": txn["txn"]}

    def _serve(self):
        while True:
            try:
                raw, _ = self.sock.accept()
            except OSError:
                return
            # One bad connection must never stop the service: a client may close after checking our SPIFFE ID
            # without sending a request (call() does exactly that on a mismatch), or send something that is not JSON.
            try:
                with self.ctx.wrap_socket(raw, server_side=True) as tls:
                    peer = spiffe_id_of(tls.getpeercert(binary_form=True))
                    line = tls.makefile().readline()
                    if not line.strip():
                        continue                                  # peer closed without a request
                    try:
                        reply = self.decide(peer, json.loads(line))
                    except Denied as exc:
                        reply = {"ok": False, "error": str(exc)}
                    except ValueError:
                        reply = {"ok": False, "error": "malformed request"}
                    tls.sendall((json.dumps(reply) + "\n").encode())
            except (ssl.SSLError, OSError, ValueError):
                raw.close()

    def close(self):
        self.sock.close()


def call(svid: dict, bundle_pem: str, port: int, expected_server: str, msg: dict) -> dict:
    ctx = tls_context(svid, bundle_pem, server=False)
    with socket.create_connection(("127.0.0.1", port), timeout=5) as raw, ctx.wrap_socket(raw) as tls:
        actual = spiffe_id_of(tls.getpeercert(binary_form=True))
        if actual != expected_server:                     # authenticate the server by SPIFFE ID before sending anything
            raise Denied(f"server presented {actual}, expected {expected_server}")
        tls.sendall((json.dumps(msg) + "\n").encode())
        return json.loads(tls.makefile().readline())
