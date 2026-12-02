"""Lab 21 — A teaching model of SPIRE: server, agent, attestation, SVID issuance, bundles and federation (Chapter 32).

Labelled teaching model (recorded deviation): real SPIRE binaries could not be obtained in the authoring environment.
What is real here: the Workload API is served on a Unix domain socket and the agent attests callers with the kernel's
SO_PEERCRED credentials (pid, uid, gid) and /proc — the out-of-band attestation the SPIFFE Workload Endpoint
specification requires; X.509-SVIDs and JWT-SVIDs are real certificates and JWTs, and the tests validate them with the
SPIFFE project's Python library (py-spiffe). What is simplified: JSON lines instead of gRPC, an in-process call
instead of the SPIRE Server API, one CA key, no datastore, join-token node attestation only.
"""
import base64
import datetime as dt
import json
import os
import secrets
import socket
import struct
import threading
import time
import uuid
from dataclasses import dataclass, field

import jwt
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

UTC = dt.timezone.utc
HEADER = "workload.spiffe.io"          # mandatory Workload API security header (value "true")


def pem(cert: x509.Certificate) -> str:
    return cert.public_bytes(serialization.Encoding.PEM).decode()


def b64(der: bytes) -> str:
    return base64.b64encode(der).decode()


class Refused(Exception):
    pass


@dataclass
class Entry:
    spiffe_id: str
    parent_id: str
    selectors: frozenset
    x509_ttl: int = 3600
    jwt_ttl: int = 300
    federates_with: tuple = ()
    entry_id: str = field(default_factory=lambda: str(uuid.uuid4()))


class SpireServer:
    def __init__(self, trust_domain: str, clock=time.time):
        self.td, self.clock = trust_domain, clock
        self.ca_key = ec.generate_private_key(ec.SECP256R1())
        now = dt.datetime.fromtimestamp(clock(), UTC)
        name = x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "SPIRE teaching model"),
                          x509.NameAttribute(NameOID.COMMON_NAME, f"{trust_domain} CA")])
        self.ca_cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(self.ca_key.public_key())
                        .serial_number(x509.random_serial_number()).not_valid_before(now - dt.timedelta(minutes=1))
                        .not_valid_after(now + dt.timedelta(days=1))
                        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
                        .add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
                        .add_extension(x509.SubjectKeyIdentifier.from_public_key(self.ca_key.public_key()), critical=False)
                        .add_extension(x509.SubjectAlternativeName([x509.UniformResourceIdentifier(f"spiffe://{trust_domain}")]), critical=False)
                        .sign(self.ca_key, hashes.SHA256()))
        self.jwt_key, self.jwt_kid = ec.generate_private_key(ec.SECP256R1()), secrets.token_hex(8)
        self.entries: dict[str, Entry] = {}
        self.join_tokens: dict[str, float] = {}
        self.agents: set[str] = set()
        self.federated: dict[str, dict] = {}
        self.sequence = 1

    # ---- node attestation --------------------------------------------------------------------------------
    def create_join_token(self, ttl: int = 600) -> str:
        token = str(uuid.uuid4())
        self.join_tokens[token] = self.clock() + ttl
        return token

    def attest_agent(self, token: str, csr: x509.CertificateSigningRequest) -> tuple[str, x509.Certificate]:
        expiry = self.join_tokens.pop(token, None)                 # single use: removed whatever happens next
        if expiry is None:
            raise Refused("join token unknown or already used")
        if self.clock() > expiry:
            raise Refused("join token expired")
        agent_id = f"spiffe://{self.td}/spire/agent/join_token/{token}"
        self.agents.add(agent_id)
        return agent_id, self._sign(agent_id, csr.public_key(), 3600)

    # ---- registration and issuance -----------------------------------------------------------------------
    def create_entry(self, spiffe_id: str, parent_id: str, selectors: set[str], **kw) -> Entry:
        if not spiffe_id.startswith(f"spiffe://{self.td}/"):
            raise Refused("entries may only name identities in this server's trust domain")
        e = Entry(spiffe_id, parent_id, frozenset(selectors), **kw)
        self.entries[e.entry_id] = e
        return e

    def authorized_entries(self, agent_id: str) -> list[Entry]:
        if agent_id not in self.agents:
            raise Refused("unknown agent")
        return [e for e in self.entries.values() if e.parent_id == agent_id]

    def sign_x509_svid(self, agent_id: str, entry_id: str, csr: x509.CertificateSigningRequest) -> x509.Certificate:
        entry = self.entries.get(entry_id)
        # The check CVE-2021-27098 was about: an agent may only obtain SVIDs for entries it is the parent of.
        if entry is None or entry.parent_id != agent_id:
            raise Refused("agent is not authorized for this entry")
        if not csr.is_signature_valid:
            raise Refused("CSR signature invalid")
        return self._sign(entry.spiffe_id, csr.public_key(), entry.x509_ttl)   # SPIFFE ID from the entry, not the CSR

    def sign_jwt_svid(self, agent_id: str, entry_id: str, audience: list[str]) -> str:
        entry = self.entries.get(entry_id)
        if entry is None or entry.parent_id != agent_id:
            raise Refused("agent is not authorized for this entry")
        if not audience:
            raise Refused("JWT-SVIDs require an audience")
        now = int(self.clock())
        return jwt.encode({"sub": entry.spiffe_id, "aud": audience, "iat": now, "exp": now + entry.jwt_ttl},
                          self.jwt_key, algorithm="ES256", headers={"kid": self.jwt_kid, "typ": "JWT"})

    def _sign(self, spiffe_id: str, public_key, ttl: int, extra_uris: tuple = ()) -> x509.Certificate:
        now = dt.datetime.fromtimestamp(self.clock(), UTC)
        uris = [x509.UniformResourceIdentifier(spiffe_id)] + [x509.UniformResourceIdentifier(u) for u in extra_uris]
        return (x509.CertificateBuilder()
                .subject_name(x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "SPIRE teaching model")]))
                .issuer_name(self.ca_cert.subject).public_key(public_key).serial_number(x509.random_serial_number())
                .not_valid_before(now - dt.timedelta(seconds=30)).not_valid_after(now + dt.timedelta(seconds=ttl))
                .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
                .add_extension(x509.KeyUsage(True, False, True, False, True, False, False, False, False), critical=True)
                .add_extension(x509.ExtendedKeyUsage([x509.oid.ExtendedKeyUsageOID.SERVER_AUTH,
                                                      x509.oid.ExtendedKeyUsageOID.CLIENT_AUTH]), critical=False)
                .add_extension(x509.SubjectAlternativeName(uris), critical=False)
                .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(self.ca_key.public_key()), critical=False)
                .sign(self.ca_key, hashes.SHA256()))

    # ---- bundles and federation -------------------------------------------------------------------------
    def bundle(self) -> dict:
        """SPIFFE bundle (a JWK Set): X.509 authorities with use x509-svid, JWT keys with use jwt-svid and a kid."""
        nums = self.jwt_key.public_key().public_numbers()
        jwk = {"kty": "EC", "crv": "P-256", "use": "jwt-svid", "kid": self.jwt_kid,
               "x": base64.urlsafe_b64encode(nums.x.to_bytes(32, "big")).rstrip(b"=").decode(),
               "y": base64.urlsafe_b64encode(nums.y.to_bytes(32, "big")).rstrip(b"=").decode()}
        ca_jwk = {"kty": "EC", "crv": "P-256", "use": "x509-svid",
                  "x5c": [b64(self.ca_cert.public_bytes(serialization.Encoding.DER))]}
        return {"keys": [ca_jwk, jwk], "spiffe_sequence": self.sequence, "spiffe_refresh_hint": 300}

    def set_federated_bundle(self, trust_domain: str, bundle: dict) -> None:
        if trust_domain == self.td:
            raise Refused("a trust domain cannot federate with itself")
        self.federated[trust_domain] = bundle


def x509_authorities(bundle: dict) -> list[x509.Certificate]:
    return [x509.load_der_x509_certificate(base64.b64decode(k["x5c"][0]))
            for k in bundle["keys"] if k.get("use") == "x509-svid" and k.get("x5c")]


def jwt_authorities(bundle: dict) -> dict:
    return {"keys": [k for k in bundle["keys"] if k.get("use") == "jwt-svid"]}


class SpireAgent:
    """Node agent: attests itself with a join token, then serves the Workload API on a Unix domain socket."""

    def __init__(self, server: SpireServer, join_token: str, socket_path: str, clock=time.time):
        self.server, self.clock, self.socket_path = server, clock, socket_path
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.agent_id, self.svid = server.attest_agent(join_token, _csr(self.key))
        self.cache: dict[str, tuple] = {}                         # entry_id -> (key, cert, issued_at)
        self.events = []
        if os.path.exists(socket_path):
            os.unlink(socket_path)
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.bind(socket_path)
        os.chmod(socket_path, 0o777)                              # any local process may ask; attestation decides
        self.sock.listen(8)
        threading.Thread(target=self._serve, daemon=True).start()

    # ---- workload attestation ----------------------------------------------------------------------------
    @staticmethod
    def attest(conn: socket.socket) -> set[str]:
        pid, uid, gid = struct.unpack("3i", conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")))
        selectors = {f"unix:uid:{uid}", f"unix:gid:{gid}"}
        try:
            selectors.add(f"unix:path:{os.readlink(f'/proc/{pid}/exe')}")
        except OSError:
            pass
        return selectors

    def matching(self, selectors: set[str]) -> list[Entry]:
        return [e for e in self.server.authorized_entries(self.agent_id) if e.selectors <= selectors]

    def x509_svid(self, entry: Entry) -> tuple:
        cached = self.cache.get(entry.entry_id)
        if cached and self.clock() - cached[2] < entry.x509_ttl / 2:      # lab policy: renew at half of the TTL
            return cached
        key = ec.generate_private_key(ec.SECP256R1())                     # a new key for every SVID
        cert = self.server.sign_x509_svid(self.agent_id, entry.entry_id, _csr(key))
        self.cache[entry.entry_id] = (key, cert, self.clock())
        self.events.append(("rotated" if cached else "issued", entry.spiffe_id))
        return self.cache[entry.entry_id]

    def handle(self, request: dict, selectors: set[str]) -> dict:
        if request.get("metadata", {}).get(HEADER) != "true":
            return {"error": "InvalidArgument", "message": f"missing {HEADER} security header"}
        entries = self.matching(selectors)
        if not entries:
            return {"error": "PermissionDenied", "message": "no identity issued"}
        method = request.get("method")
        if method == "FetchX509SVID":
            svids = []
            for e in entries:
                key, cert, _ = self.x509_svid(e)
                svids.append({"spiffe_id": e.spiffe_id, "x509_svid": pem(cert) + pem(self.server.ca_cert),
                              "x509_svid_key": key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                                 serialization.NoEncryption()).decode()})
            federated = {td: [pem(c) for c in x509_authorities(b)] for td, b in self.server.federated.items()
                         if any(td in e.federates_with for e in entries)}
            return {"svids": svids, "bundle": pem(self.server.ca_cert), "federated_bundles": federated}
        if method == "FetchJWTSVID":
            wanted = request.get("spiffe_id")
            e = next((e for e in entries if wanted in (None, e.spiffe_id)), None)
            if e is None:
                return {"error": "PermissionDenied", "message": "caller is not entitled to that SPIFFE ID"}
            return {"svids": [{"spiffe_id": e.spiffe_id, "svid": self.server.sign_jwt_svid(self.agent_id, e.entry_id, request.get("audience", []))}]}
        if method == "FetchJWTBundles":
            return {"bundles": {self.server.td: jwt_authorities(self.server.bundle())}}
        return {"error": "Unimplemented", "message": method}

    def _serve(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            with conn:
                selectors = self.attest(conn)
                try:
                    reply = self.handle(json.loads(conn.makefile().readline()), selectors)
                except (Refused, ValueError) as exc:
                    reply = {"error": "Internal", "message": str(exc)}
                conn.sendall((json.dumps(reply) + "\n").encode())

    def close(self):
        self.sock.close()


def _csr(key) -> x509.CertificateSigningRequest:
    return x509.CertificateSigningRequestBuilder().subject_name(x509.Name([])).sign(key, hashes.SHA256())


def workload_call(socket_path: str, method: str, header: bool = True, **params) -> dict:
    """What a workload's SPIFFE library does: connect to the agent's socket and ask (JSON lines here, gRPC in SPIRE)."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.connect(socket_path)
        req = {"method": method, "metadata": {HEADER: "true"} if header else {}, **params}
        s.sendall((json.dumps(req) + "\n").encode())
        return json.loads(s.makefile().readline())
