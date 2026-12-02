"""Lab 19 — Mutual TLS between two services over real TLS 1.3 sockets on the loopback interface (Chapter 31).

Uses Python's `ssl` module (OpenSSL) for the handshake and Lab 20's CA for certificates. Authentication (the TLS
handshake validates the peer's chain, validity, EKU and, optionally, revocation) is kept separate from authorization
(the service decides what an authenticated peer may do, from the identity in its certificate's SAN).
Teaching code: one request per connection, no HTTP framing.
"""
import socket
import ssl
import threading

from cryptography import x509


def server_context(cert_pem: str, key_pem: str, trust_pem: str, crl_pem: str | None = None) -> ssl.SSLContext:
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(cert_pem, key_pem)
    ctx.load_verify_locations(trust_pem)          # the CAs whose client certificates we accept, nothing else
    ctx.verify_mode = ssl.CERT_REQUIRED           # no certificate, no connection
    if crl_pem:
        ctx.load_verify_locations(crl_pem)
        ctx.verify_flags |= ssl.VERIFY_CRL_CHECK_LEAF
    return ctx


def client_context(trust_pem: str, cert_pem: str | None = None, key_pem: str | None = None,
                   max_version: ssl.TLSVersion | None = None) -> ssl.SSLContext:
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)  # check_hostname and CERT_REQUIRED are on by default
    ctx.load_verify_locations(trust_pem)
    if max_version:
        ctx.maximum_version = max_version
    if cert_pem:
        ctx.load_cert_chain(cert_pem, key_pem)
    return ctx


def peer_identities(der: bytes) -> dict:
    """Extract the names a policy may use: SAN DNS names and URIs. The CN is deliberately not used."""
    cert = x509.load_der_x509_certificate(der)
    san = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    return {"dns": san.get_values_for_type(x509.DNSName), "uri": san.get_values_for_type(x509.UniformResourceIdentifier)}


class MtlsService:
    """A service that requires client certificates and authorizes callers by SAN against a per-operation allowlist."""

    def __init__(self, ctx: ssl.SSLContext, allow: dict[str, set[str]]):
        self.ctx, self.allow, self.log = ctx, allow, []
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self._t = threading.Thread(target=self._serve, daemon=True)
        self._t.start()

    def _serve(self):
        while True:
            try:
                raw, _ = self.sock.accept()
            except OSError:
                return
            try:
                with self.ctx.wrap_socket(raw, server_side=True) as tls:
                    ids = peer_identities(tls.getpeercert(binary_form=True))
                    op = tls.recv(256).decode().strip()
                    caller = (ids["uri"] or ids["dns"] or ["?"])[0]
                    allowed = caller in self.allow.get(op, set())
                    self.log.append((caller, op, allowed))
                    tls.sendall(b"OK " + op.encode() if allowed else b"DENY not authorized for " + op.encode())
            except (ssl.SSLError, OSError) as exc:
                self.log.append(("<handshake failed>", type(exc).__name__, str(exc)[:120]))
                raw.close()

    def close(self):
        self.sock.close()


def call(ctx: ssl.SSLContext, port: int, server_name: str, op: str) -> str:
    with socket.create_connection(("127.0.0.1", port), timeout=5) as raw:
        with ctx.wrap_socket(raw, server_hostname=server_name) as tls:
            tls.sendall(op.encode())
            data = tls.recv(256)
            if not data:
                raise ConnectionError("server closed the connection (client certificate rejected)")
            return data.decode()
