"""Lab 49, Chapter 44 extension - a real OpenLDAP directory (slapd 2.6) with tiered administration (teaching setup).

build() generates, under .generated/: a CA and a server certificate, a slapd.conf, an LDIF with an illustrative
Enterprise One tree, random passwords (hashed with slappasswd), loads the tree with slapadd and starts slapd on a
loopback port. The configuration demonstrates directory controls from Chapter 44:
  * no anonymous reads (anonymous may only authenticate);
  * simple binds require a TLS-protected connection (security simple_bind=128 -> confidentialityRequired otherwise);
  * userPassword is never readable; users may change their own;
  * tiering: the help desk may reset passwords of staff (tier 2) but not of tier-0 administrators, and cannot change
    the membership of the tier-0 administrators group;
  * the server certificate names localhost, this host's name and its canonical FQDN: libldap checks the certificate
    against the canonical FQDN when a client connects to "localhost" (differs from the short name under WSL);
  * unauthenticated binds (a DN with an empty password, RFC 4513) are refused by slapd's defaults.
Nothing here is Active Directory; the same controls exist there under other names (Section 44.4).
"""
import os
import secrets
import shutil
import signal
import socket
import subprocess
import time
from pathlib import Path

import pki

BASE = "dc=enterprise-one,dc=example"
SCHEMA = "/etc/ldap/schema"


def _hash(pw: str) -> str:
    return subprocess.run(["slappasswd", "-s", pw], capture_output=True, text=True, check=True).stdout.strip()


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class Directory:
    def __init__(self, gen: Path):
        self.gen, self.port, self.pw = gen, _free_port(), {}
        self.listen = f"ldap://127.0.0.1:{self.port}"
        self.url = f"ldap://localhost:{self.port}"          # clients use the name in the server certificate
        self.ca = gen / "ca.crt"

    def dn(self, uid):
        ou = "tier0" if uid.startswith("adm-") else ("service" if uid.startswith("svc-") else "staff")
        return f"uid={uid},ou={ou},ou=people,{BASE}"

    def start(self):
        g = self.gen
        shutil.rmtree(g, ignore_errors=True)
        (g / "db").mkdir(parents=True)
        ca = pki.make_ca("E1 directory CA")
        pki.write(g, "ca", None, ca[1])
        pki.write(g, "server", *pki.issue(ca, "localhost", False, sorted(local_names())))
        users = ["ana", "ben", "helpdesk1", "adm-tier0-1", "svc-reporting"]
        self.pw = {u: secrets.token_urlsafe(16) for u in users}
        self.pw["root"] = secrets.token_urlsafe(16)
        G = f"ou=groups,{BASE}"
        acl = f"""
access to dn.subtree="ou=tier0,ou=people,{BASE}" attrs=userPassword
  by self =xw
  by group.exact="cn=tier0-admins,{G}" =w
  by anonymous auth
  by * none
access to attrs=userPassword
  by self =xw
  by group.exact="cn=helpdesk,{G}" =w
  by group.exact="cn=tier0-admins,{G}" =w
  by anonymous auth
  by * none
access to dn.base="cn=tier0-admins,{G}"
  by group.exact="cn=tier0-admins,{G}" write
  by users read
  by * none
access to dn.subtree="{G}"
  by group.exact="cn=tier0-admins,{G}" write
  by users read
  by * none
access to *
  by group.exact="cn=tier0-admins,{G}" write
  by users read
  by * none
"""
        (g / "slapd.conf").write_text(f"""include {SCHEMA}/core.schema
include {SCHEMA}/cosine.schema
include {SCHEMA}/nis.schema
include {SCHEMA}/inetorgperson.schema
modulepath /usr/lib/ldap
moduleload back_mdb
pidfile {g}/slapd.pid
argsfile {g}/slapd.args
TLSCACertificateFile {g}/ca.crt
TLSCertificateFile {g}/server.crt
TLSCertificateKeyFile {g}/server.key
TLSProtocolMin 3.3
security simple_bind=128
database mdb
maxsize 10485760
suffix "{BASE}"
rootdn "cn=admin,{BASE}"
rootpw {_hash(self.pw['root'])}
directory {g}/db
{acl}
""")
        def person(uid, sn):
            return (f"dn: {self.dn(uid)}\nobjectClass: inetOrgPerson\nuid: {uid}\ncn: {uid}\nsn: {sn}\n"
                    f"userPassword: {_hash(self.pw[uid])}\n")
        ldif = [f"dn: {BASE}\nobjectClass: dcObject\nobjectClass: organization\ndc: enterprise-one\no: Enterprise One\n"]
        for ou in ("people", "groups"):
            ldif.append(f"dn: ou={ou},{BASE}\nobjectClass: organizationalUnit\nou: {ou}\n")
        for ou in ("staff", "tier0", "service"):
            ldif.append(f"dn: ou={ou},ou=people,{BASE}\nobjectClass: organizationalUnit\nou: {ou}\n")
        for u in users:
            ldif.append(person(u, u.title()))
        ldif.append(f"dn: cn=helpdesk,{G}\nobjectClass: groupOfNames\ncn: helpdesk\nmember: {self.dn('helpdesk1')}\n")
        ldif.append(f"dn: cn=tier0-admins,{G}\nobjectClass: groupOfNames\ncn: tier0-admins\nmember: {self.dn('adm-tier0-1')}\n")
        ldif.append(f"dn: cn=dept-treasury-ops,{G}\nobjectClass: groupOfNames\ncn: dept-treasury-ops\nmember: {self.dn('ana')}\n")
        (g / "data.ldif").write_text("\n".join(ldif))
        subprocess.run(["slapadd", "-f", str(g / "slapd.conf"), "-l", str(g / "data.ldif")], check=True,
                       capture_output=True)
        subprocess.run(["slapd", "-f", str(g / "slapd.conf"), "-h", self.listen], check=True, capture_output=True)
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", self.port), timeout=0.2).close()
                return self
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("slapd did not start")

    def stop(self):
        pid = self.gen / "slapd.pid"
        if pid.exists():
            os.kill(int(pid.read_text()), signal.SIGTERM)
            for _ in range(50):
                if not pid.exists():
                    break
                time.sleep(0.1)
        shutil.rmtree(self.gen, ignore_errors=True)


def local_names() -> set:
    """Names a client on this host may check the server certificate against. libldap replaces "localhost" with the
    host's canonical FQDN (getaddrinfo with AI_CANONNAME) before checking the certificate, so that name must be in it."""
    host = socket.gethostname()
    names = {"localhost", host, socket.getfqdn()}
    try:
        names.add(socket.getaddrinfo(host, None, flags=socket.AI_CANONNAME)[0][3])
    except (socket.gaierror, IndexError):
        pass
    return {n for n in names if n}


def tls_env(ca: Path) -> dict:
    return {**os.environ, "LDAPTLS_CACERT": str(ca), "LDAPTLS_REQCERT": "demand"}
