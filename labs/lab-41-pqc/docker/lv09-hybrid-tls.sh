#!/usr/bin/env bash
# LV-09 — a real TLS 1.3 handshake with the X25519MLKEM768 hybrid group (Chapter 60A), using OpenSSL >= 3.5 inside a
# throwaway container (Ubuntu 24.04 ships an older OpenSSL). Server and client both run in the container; the test
# key and certificate are created in the container's /tmp and never leave it.
#   A  server and client restricted to X25519MLKEM768      -> handshake completes, group reported
#   B  hybrid-only server, client offering only x25519      -> handshake fails (the group is really enforced)
#   C  hybrid-only server, client with OpenSSL's defaults   -> informational: what an unconfigured client negotiates
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
. ../_engines/kind-lib.sh
need docker
IMG="${OPENSSL_IMAGE:-alpine:3.24}"     # Alpine 3.22+ packages OpenSSL 3.5.x

say "Running the handshakes in $IMG"
echo "  (pulls the image on first use; extra docker run flags via DOCKER_RUN_ARGS, e.g. --dns 1.1.1.1)"
# Progress lines go to stderr and appear live; the transcript on stdout is parsed afterwards. Every network and TLS
# step inside the container has a timeout (BusyBox `timeout SECS PROG`), so a stuck step is named, not silent.
# The container runs on its own user-defined network. On the author's WSL Docker (2026-11-24) that was not enough:
# apk could not resolve the Alpine mirror until a resolver was named explicitly - DOCKER_RUN_ARGS='--dns 1.1.1.1'.
NET=ie-lab41-net
docker network inspect "$NET" >/dev/null 2>&1 || docker network create "$NET" >/dev/null || die "could not create network $NET"
trap 'docker network rm "$NET" >/dev/null 2>&1 || true' EXIT
# shellcheck disable=SC2086
OUT="$(docker run --rm -i --network "$NET" ${DOCKER_RUN_ARGS:-} "$IMG" sh -s <<'EOF'
step() { echo "  .. $*" >&2; }
step "installing the openssl CLI (apk, 90 s timeout)"
if ! timeout 90 apk add --no-cache openssl >/dev/null 2>&1; then
  echo "=== ERR"; echo "apk add openssl failed or timed out: the container could not reach the Alpine package mirror (DNS or proxy); try DOCKER_RUN_ARGS='--dns 1.1.1.1'"; exit 0
fi
echo "=== V"; openssl version
cd /tmp
step "creating a throwaway P-256 key and certificate"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 1 -subj /CN=localhost \
  -keyout key.pem -out cert.pem >/dev/null 2>&1
step "starting s_server (X25519MLKEM768 only) on 127.0.0.1:8443"
openssl s_server -accept 127.0.0.1:8443 -tls1_3 -groups X25519MLKEM768 -cert cert.pem -key key.pem -www >server.log 2>&1 &
sleep 1
step "handshake A: hybrid client"
echo "=== A"; timeout 15 openssl s_client -connect 127.0.0.1:8443 -servername localhost -tls1_3 -groups X25519MLKEM768 </dev/null 2>&1; echo "exit=$?"
step "handshake B: classical-only client"
echo "=== B"; timeout 15 openssl s_client -connect 127.0.0.1:8443 -servername localhost -tls1_3 -groups x25519 </dev/null 2>&1; echo "exit=$?"
step "handshake C: client with default groups"
echo "=== C"; timeout 15 openssl s_client -connect 127.0.0.1:8443 -servername localhost -tls1_3 </dev/null 2>&1; echo "exit=$?"
echo "=== END"
EOF
)"
section() { awk -v s="=== $1" '$0==s{f=1;next} /^=== /{f=0} f' <<<"$OUT"; }
section ERR | grep -q . && die "$(section ERR)"

ver="$(section V | head -1)"; echo "  $ver"
case "$ver" in
  "OpenSSL 3."[5-9]*|"OpenSSL 3.1"[0-9]*|"OpenSSL "[4-9]*) ok "OpenSSL >= 3.5 ($ver)" ;;
  *) bad "OpenSSL < 3.5 in $IMG ($ver); rerun with OPENSSL_IMAGE=<image with OpenSSL 3.5+>" ;;
esac

established() { grep -q 'Cipher is ' <<<"$1" && ! grep -q 'Cipher is (NONE)' <<<"$1"; }
timed_out()   { grep -qE '^exit=(124|143)$' <<<"$1"; }
A="$(section A)"; B="$(section B)"; C="$(section C)"
echo "  A:"; grep -iE 'X25519MLKEM768|Protocol|Cipher is' <<<"$A" | sed 's/^/      /' | sort -u
if established "$A" && grep -qi 'X25519MLKEM768' <<<"$A"; then ok "A: TLS 1.3 handshake completed with X25519MLKEM768"
elif timed_out "$A"; then bad "A: s_client timed out after 15 s"
else bad "A: hybrid handshake did not complete or group not reported"; fi
if established "$B"; then bad "B: client offering only x25519 was accepted by a hybrid-only server"
else ok "B: client offering only x25519 refused ($(grep -m1 -iE 'alert|error|handshake' <<<"$B" | cut -c1-90))"; fi
echo "  C (informational, OpenSSL default groups):"
grep -iE 'group|Cipher is' <<<"$C" | sed 's/^/      /' | sort -u
summary "LV-09 hybrid TLS 1.3 handshake (Chapter 60A)"
