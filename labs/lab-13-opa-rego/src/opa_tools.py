"""Lab 13 - helpers around the real OPA binary: evaluation, signed bundles and a verified OPA server (teaching code).

Keys are generated per run with openssl; nothing secret is stored in the repository.
"""
import io
import json
import os
import shutil
import socket
import subprocess
import tarfile
import time
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
POLICY = LAB / "policy"


def opa() -> str:
    for c in (os.environ.get("OPA"), str(Path.home() / ".cache/identity-engineering/bin/opa"), shutil.which("opa")):
        if c and Path(c).exists():
            return c
    raise FileNotFoundError("OPA not found: run labs/_engines/fetch.sh or set OPA=/path/to/opa")


def evaluate(opa_input: dict, query: str = "data.e1.customer_api.allow", policy: Path = POLICY / "customer_api.rego"):
    out = subprocess.run([opa(), "eval", "--format", "json", "--stdin-input", "-d", str(policy), query],
                         input=json.dumps(opa_input), capture_output=True, text=True, check=True, timeout=20)
    result = json.loads(out.stdout).get("result")
    return result[0]["expressions"][0]["value"] if result else None


def keypair(directory: Path) -> tuple[Path, Path]:
    key, pub = directory / "signing.pem", directory / "verify.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048", "-out", str(key)],
                   check=True, capture_output=True)
    subprocess.run(["openssl", "pkey", "-in", str(key), "-pubout", "-out", str(pub)], check=True, capture_output=True)
    return key, pub


def build_signed_bundle(directory: Path, key: Path, revision: str) -> Path:
    """Bundle only the policy (tests excluded), sign it, and stamp a revision into the manifest."""
    src = directory / "bundle-src"
    src.mkdir()
    shutil.copy(POLICY / "customer_api.rego", src / "customer_api.rego")
    out = directory / "bundle.tar.gz"
    subprocess.run([opa(), "build", "-b", str(src), "--signing-key", str(key), "--revision", revision, "-o", str(out)],
                   check=True, capture_output=True)
    return out


def tamper(bundle: Path, out: Path, old: str, new: str) -> Path:
    """Rewrite one policy file inside the tarball, keeping the original .signatures.json (an attacker without the key)."""
    with tarfile.open(bundle) as tin, tarfile.open(out, "w:gz") as tout:
        for m in tin.getmembers():
            data = tin.extractfile(m).read() if m.isfile() else None
            if m.name.endswith(".rego"):
                data = data.decode().replace(old, new).encode()
                m.size = len(data)
            tout.addfile(m, io.BytesIO(data) if data is not None else None)
    return out


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class OpaServer:
    """`opa run --server` with a signed bundle; start() returns False if OPA refuses the bundle."""

    def __init__(self, bundle: Path, verification_key: Path):
        self.port = free_port()
        self.cmd = [opa(), "run", "--server", "--addr", f"127.0.0.1:{self.port}", "--log-level", "error",
                    "--bundle", str(bundle), "--verification-key", str(verification_key)]
        self.proc = None

    def start(self, timeout: float = 10.0) -> bool:
        self.proc = subprocess.Popen(self.cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.proc.poll() is not None:
                return False
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/health", timeout=1) as r:
                    if r.status == 200:
                        return True
            except OSError:
                time.sleep(0.1)
        return False

    def query(self, path: str, opa_input: dict):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/v1/data/{path}", method="POST",
                                     data=json.dumps({"input": opa_input}).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read()).get("result")

    def stop(self) -> str:
        """Stop the server and return everything it printed (OPA reports load errors on stdout or stderr)."""
        if not self.proc:
            return ""
        if self.proc.poll() is None:
            self.proc.terminate()
        out, err = self.proc.communicate(timeout=5)
        return out + err
