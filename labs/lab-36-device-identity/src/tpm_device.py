"""Lab 36 — Device side: a software TPM 2.0 (swtpm) driven with tpm2-tools and the tpm2-openssl provider (Chapter 31A).

The device creates an endorsement key (EK), an attestation key (AK) and a TPM-resident device key that never leaves the
TPM, proves the AK lives in the same TPM as the EK (credential activation), quotes PCRs over a verifier nonce, has the
AK certify the device key, and creates a CSR signed inside the TPM. All TPM operations are real tpm2-tools commands.
"""
import os
import shutil
import socket
import subprocess
import tempfile
import time

DEVICE_KEY_HANDLE = "0x81000010"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class SoftTpmDevice:
    def __init__(self, serial: str):
        self.serial = serial
        self.dir = tempfile.mkdtemp(prefix=f"lab36-{serial}-")
        os.makedirs(f"{self.dir}/state")
        for attempt in range(10):                              # the swtpm TCTI expects the control channel at port + 1
            self.port = free_port()
            r = subprocess.run(["swtpm", "socket", "--tpmstate", f"dir={self.dir}/state", "--tpm2",
                                "--server", f"type=tcp,port={self.port}", "--ctrl", f"type=tcp,port={self.port + 1}",
                                "--flags", "not-need-init,startup-clear", "--daemon", "--pid", f"file={self.dir}/swtpm.pid"],
                               capture_output=True)
            if r.returncode == 0:
                break
        else:
            raise RuntimeError("could not start swtpm")
        self.tcti = f"swtpm:host=127.0.0.1,port={self.port}"
        self.env = {**os.environ, "TPM2TOOLS_TCTI": self.tcti, "TPM2OPENSSL_TCTI": self.tcti}
        for _ in range(50):
            if self._ok(["tpm2_getcap", "properties-fixed"]):
                break
            time.sleep(0.05)

    def p(self, name: str) -> str:
        return f"{self.dir}/{name}"

    def _ok(self, cmd) -> bool:
        return subprocess.run(cmd, env=self.env, capture_output=True).returncode == 0

    def tpm(self, *cmd, flush=True) -> str:
        r = subprocess.run(list(cmd), env=self.env, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"{cmd[0]} failed: {r.stderr.strip()[-300:]}")
        if flush:
            subprocess.run(["tpm2_flushcontext", "-t"], env=self.env, capture_output=True)
        return r.stdout

    # ---- provisioning ----------------------------------------------------------------------------------
    def provision(self) -> dict:
        """EK (manufacturer-rooted in real devices), AK (restricted signing key) — public parts only are returned."""
        self.tpm("tpm2_createek", "-c", self.p("ek.ctx"), "-G", "ecc", "-u", self.p("ek.pub"))
        self.tpm("tpm2_readpublic", "-c", self.p("ek.ctx"), "-f", "pem", "-o", self.p("ek.pem"), flush=False)
        self.tpm("tpm2_createak", "-C", self.p("ek.ctx"), "-c", self.p("ak.ctx"), "-G", "ecc", "-g", "sha256", "-s", "ecdsa",
                 "-u", self.p("ak.pub"), "-n", self.p("ak.name"))
        self.tpm("tpm2_readpublic", "-c", self.p("ak.ctx"), "-f", "pem", "-o", self.p("ak.pem"), flush=False)
        return {"ek_pem": open(self.p("ek.pem")).read(), "ak_public": open(self.p("ak.pub"), "rb").read().hex(),
                "ak_pem": open(self.p("ak.pem")).read()}

    def create_device_key(self) -> bytes:
        """A non-exportable signing key, persisted at a handle so that OpenSSL can use it through the tpm2 provider."""
        self.tpm("tpm2_createprimary", "-C", "o", "-c", self.p("prim.ctx"), "-G", "ecc256")
        self.tpm("tpm2_create", "-C", self.p("prim.ctx"), "-G", "ecc256:ecdsa", "-u", self.p("key.pub"), "-r", self.p("key.priv"))
        self.tpm("tpm2_load", "-C", self.p("prim.ctx"), "-u", self.p("key.pub"), "-r", self.p("key.priv"), "-c", self.p("key.ctx"))
        self.tpm("tpm2_evictcontrol", "-C", "o", "-c", self.p("key.ctx"), DEVICE_KEY_HANDLE)
        return open(self.p("key.pub"), "rb").read()

    # ---- attestation -----------------------------------------------------------------------------------
    def activate_credential(self, credential_blob: bytes) -> bytes:
        with open(self.p("cred.in"), "wb") as f:
            f.write(credential_blob)
        self.tpm("tpm2_startauthsession", "--policy-session", "-S", self.p("sess.ctx"), flush=False)
        self.tpm("tpm2_policysecret", "-S", self.p("sess.ctx"), "-c", "e", flush=False)
        self.tpm("tpm2_activatecredential", "-c", self.p("ak.ctx"), "-C", self.p("ek.ctx"), "-i", self.p("cred.in"),
                 "-o", self.p("secret.out"), "-P", f"session:{self.p('sess.ctx')}", flush=False)
        self.tpm("tpm2_flushcontext", self.p("sess.ctx"))
        return open(self.p("secret.out"), "rb").read()

    def measure(self, pcr: int, event: bytes) -> None:
        """Extend a PCR as firmware would when measuring a boot component (here: a description of it)."""
        import hashlib
        self.tpm("tpm2_pcrextend", f"{pcr}:sha256={hashlib.sha256(event).hexdigest()}", flush=False)

    def quote(self, nonce_hex: str, pcrs: str = "sha256:0,7") -> dict:
        self.tpm("tpm2_quote", "-c", self.p("ak.ctx"), "-l", pcrs, "-q", nonce_hex, "-m", self.p("q.msg"),
                 "-s", self.p("q.sig"), "-o", self.p("q.pcrs"), "-g", "sha256")
        return {k: open(self.p(f), "rb").read().hex() for k, f in (("msg", "q.msg"), ("sig", "q.sig"), ("pcrs", "q.pcrs"))}

    def certify_device_key(self) -> dict:
        self.tpm("tpm2_certify", "-c", self.p("key.ctx"), "-C", self.p("ak.ctx"), "-g", "sha256",
                 "-o", self.p("attest.out"), "-s", self.p("certify.sig"), "-f", "plain")
        return {"attest": open(self.p("attest.out"), "rb").read().hex(), "sig": open(self.p("certify.sig"), "rb").read().hex()}

    def csr(self) -> bytes:
        """CSR signed inside the TPM through the tpm2-openssl provider; the private key never leaves the TPM."""
        r = subprocess.run(["openssl", "req", "-provider", "tpm2", "-provider", "default", "-new", "-key",
                            f"handle:{DEVICE_KEY_HANDLE}", "-subj", f"/CN={self.serial}", "-out", self.p("device.csr")],
                           env=self.env, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("CSR creation failed: " + r.stderr[-300:])
        return open(self.p("device.csr"), "rb").read()

    def sign_with_device_key(self, data: bytes) -> bytes:
        with open(self.p("tbs.bin"), "wb") as f:
            f.write(data)
        r = subprocess.run(["openssl", "pkeyutl", "-provider", "tpm2", "-provider", "default", "-sign", "-inkey",
                            f"handle:{DEVICE_KEY_HANDLE}", "-digest", "sha256", "-rawin", "-in", self.p("tbs.bin")],
                           env=self.env, capture_output=True)
        if r.returncode != 0:
            raise RuntimeError("TPM signing failed: " + r.stderr.decode()[-300:])
        return r.stdout

    def close(self):
        try:
            os.kill(int(open(self.p("swtpm.pid")).read()), 15)
        except (OSError, ValueError):
            pass
        shutil.rmtree(self.dir, ignore_errors=True)
