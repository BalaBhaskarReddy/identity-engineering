"""Lab 36 — EAP-TLS network access with the real FreeRADIUS server and eapol_test supplicant (Chapter 31A).

Builds a private FreeRADIUS configuration from the distribution's defaults in a temporary directory: EAP-TLS as the
default EAP type, the server certificate and device CA from Lab 20's PKI, a CRL directory, and `check_cert_cn` so the
EAP identity must equal the certificate's common name. Lab-only: loopback ports, a random secret, and FreeRADIUS runs
as the invoking user (the user/group switch is removed). Copying the distribution configuration needs read access to
/etc/freeradius/3.0: root, or membership of the freerad group (Ubuntu installs it 0750/0640 freerad:freerad).
"""
import os
import re
import secrets
import shutil
import subprocess
import time

DIST = "/etc/freeradius/3.0"


def configure(conf: str, server_cert: str, server_key: str, ca_file: str, ca_dir: str,
              check_crl: bool = False, base_port: int = 18121) -> str:
    shutil.copytree(DIST, conf, symlinks=True)
    secret = secrets.token_hex(12)
    with open(f"{conf}/clients.conf", "w") as f:
        f.write("client lab {\n  ipaddr = 127.0.0.1\n  secret = %s\n}\n" % secret)
    rc = open(f"{conf}/radiusd.conf").read()
    rc = re.sub(r"^\s*(user|group) = .*$", "", rc, flags=re.M)              # stay root in the lab (file permissions)
    open(f"{conf}/radiusd.conf", "w").write(rc)
    site = os.path.realpath(f"{conf}/sites-enabled/default")
    s = open(site).read()
    ports = iter(range(base_port, base_port + 10))
    s = re.sub(r"^(\s*)port = 0$", lambda m: f"{m.group(1)}port = {next(ports)}", s, flags=re.M)
    s = s.replace("ipv6addr = ::", "ipaddr = 127.0.0.1")                      # no IPv6 in the lab sandbox
    open(site, "w").write(s)
    inner = os.path.realpath(f"{conf}/sites-enabled/inner-tunnel")
    t = open(inner).read()
    t = re.sub(r"port = 18120", f"port = {base_port + 20}", t)
    open(inner, "w").write(t)
    eap = os.path.realpath(f"{conf}/mods-enabled/eap")
    e = open(eap).read()
    e = e.replace("default_eap_type = md5", "default_eap_type = tls")
    e = re.sub(r"private_key_file = \S+", f"private_key_file = {server_key}", e)
    e = re.sub(r"certificate_file = \S+", f"certificate_file = {server_cert}", e)
    e = re.sub(r"(\n\s*)ca_file = \S+", rf"\1ca_file = {ca_file}", e)
    e = re.sub(r"ca_path = \$\{cadir\}", f"ca_path = {ca_dir}", e)
    extra = "\n\t\tcheck_cert_cn = %{User-Name}\n" + ("\t\tcheck_crl = yes\n" if check_crl else "")
    e = e.replace("tls-config tls-common {", "tls-config tls-common {" + extra, 1)
    open(eap, "w").write(e)
    return secret


class Radius:
    def __init__(self, conf: str, port: int = 18121):
        self.port, self.log = port, f"{conf}/radius.log"
        self.proc = subprocess.Popen(["freeradius", "-X", "-d", conf], stdout=open(self.log, "w"), stderr=subprocess.STDOUT)
        for _ in range(100):
            if "Ready to process requests" in open(self.log).read():
                return
            if self.proc.poll() is not None:
                raise RuntimeError("FreeRADIUS failed to start:\n" + open(self.log).read()[-2000:])
            time.sleep(0.1)
        raise RuntimeError("FreeRADIUS did not become ready")

    def stop(self):
        self.proc.terminate()
        self.proc.wait(timeout=10)


def eapol(workdir: str, identity: str, ca_cert: str, client_cert: str, private_key: str, secret: str, port: int,
          env: dict | None = None) -> tuple[bool, str]:
    """Run the wpa_supplicant test client: EAP-TLS over RADIUS to the authenticator-less server (802.1X stand-in)."""
    cfg = f"{workdir}/eapol-{identity}.conf"
    with open(cfg, "w") as f:
        f.write('network={\n key_mgmt=IEEE8021X\n eap=TLS\n identity="%s"\n ca_cert="%s"\n client_cert="%s"\n'
                ' private_key="%s"\n eapol_flags=0\n}\n' % (identity, ca_cert, client_cert, private_key))
    r = subprocess.run(["eapol_test", "-c", cfg, "-a", "127.0.0.1", "-p", str(port), "-s", secret, "-r0", "-t", "10"],
                       capture_output=True, text=True, env={**os.environ, **(env or {})}, timeout=30)
    return r.returncode == 0 and "SUCCESS" in r.stdout, r.stdout[-4000:]
