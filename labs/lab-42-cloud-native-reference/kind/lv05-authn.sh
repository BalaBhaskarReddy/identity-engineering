#!/usr/bin/env bash
# LV-05 — Listing 59.1 (structured authentication configuration) loaded by a real kube-apiserver in kind.
# A local test issuer (container 'ie-issuer' on the kind network) serves discovery and JWKS for both issuers in the
# listing; the API server gets the listing plus discoveryURL/certificateAuthority via --authentication-config.
# Tokens are minted per case and presented to `kubectl auth whoami` without any client certificate.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
LAB="$(pwd -P)"
. ../_engines/kind-lib.sh
need kind kubectl docker python3
python3 -c "import jwt, yaml, cryptography" 2>/dev/null || die "activate the labs venv first: source ~/.venvs/identity-engineering/bin/activate"

# Work files (lab CA, issuer TLS key, signing keys) live on the Linux filesystem, not in the book folder: under WSL
# the book may sit on a Windows drive (/mnt/d), and bind-mounting such a path into a container proved unreliable
# (the run then lost its working directory). Override with IE_KIND_WORK.
W="${IE_KIND_WORK:-$HOME/.cache/identity-engineering/kind-authn}"
case "$W" in */kind-authn) rm -rf "$W" ;; *) die "IE_KIND_WORK must end in /kind-authn" ;; esac
mkdir -p "$W"
fx() { (cd "$LAB" && python3 "$LAB/kind/authn_fixture.py" "$@"); }   # absolute path; independent of the caller's cwd
fx prepare "$W" || die "fixture preparation failed"
cp "$LAB/kind/issuer.py" "$W/issuer.py"
chmod -R a+rX "$W"

kind_up ie-lab42-authn
cleanup() { docker rm -f ie-issuer >/dev/null 2>&1 || true; kind_down; }
trap cleanup EXIT
require_minor 34                        # apiserver.config.k8s.io/v1 AuthenticationConfiguration: stable in 1.34

say "Start the test issuer on the kind network"
docker rm -f ie-issuer >/dev/null 2>&1 || true
docker run -d --name ie-issuer --network kind -v "$W:/work:ro" python:3.12-slim python /work/issuer.py >/dev/null \
  || die "could not start the issuer container"
docker exec "$NODE" mkdir -p /etc/kubernetes/ie-auth
docker cp "$W/ca.pem" "$NODE:/etc/kubernetes/ie-auth/issuer-ca.pem" >/dev/null
probe() { docker exec "$NODE" curl -fsS --cacert /etc/kubernetes/ie-auth/issuer-ca.pem \
            "https://ie-issuer:8443/workforce/.well-known/openid-configuration" >/dev/null 2>&1; }
if docker exec "$NODE" sh -c 'command -v curl' >/dev/null 2>&1; then
  for _ in $(seq 1 30); do probe && break; sleep 1; done
  if probe; then ok "issuer reachable from the control-plane node over TLS"; else bad "issuer not reachable from the node (DNS or TLS)"; fi
else
  echo "  (no curl in the node image: skipping the reachability probe; the whoami cases below still test it)"
  sleep 3
fi

say "Give the API server Listing 59.1 via --authentication-config"
docker cp "$W/authentication-config.yaml" "$NODE:/etc/kubernetes/ie-auth/authentication-config.yaml" >/dev/null
docker cp "$NODE:/etc/kubernetes/manifests/kube-apiserver.yaml" "$W/kube-apiserver.orig.yaml" >/dev/null
fx patch-manifest "$W/kube-apiserver.orig.yaml" "$W/kube-apiserver.yaml" || die "could not patch the API server manifest"
docker cp "$W/kube-apiserver.yaml" "$NODE:/etc/kubernetes/manifests/kube-apiserver.yaml" >/dev/null

apiserver_logs() {
  docker exec "$NODE" sh -c 'id=$(crictl ps -a --name kube-apiserver -q | head -1); [ -n "$id" ] && crictl logs --tail 40 "$id"' 2>&1 | tail -40
}
state() {   # running / exited kube-apiserver containers on the node (exited > 0 while not ready = crash loop)
  docker exec "$NODE" sh -c 'echo "running=$(crictl ps --name kube-apiserver -q | wc -l) exited=$(crictl ps -a --state exited --name kube-apiserver -q | wc -l)"' 2>/dev/null
}
# Wait (up to WAIT_SECONDS, default 240) until the restarted API server - the one carrying the flag - is ready.
# Every probe has a 5 s request timeout so a half-started API server cannot hang the script.
started=0; t0=$(date +%s); limit="${WAIT_SECONDS:-240}"
while [ $(( $(date +%s) - t0 )) -lt "$limit" ]; do
  if $KUBECTL --request-timeout=5s -n kube-system get pod "kube-apiserver-$NODE" -o jsonpath='{.spec.containers[0].command}' 2>/dev/null \
       | grep -q -- '--authentication-config=' && $KUBECTL --request-timeout=5s get --raw=/readyz >/dev/null 2>&1; then started=1; break; fi
  el=$(( $(date +%s) - t0 ))
  [ $(( el % 10 )) -lt 3 ] && printf '  ... %3ss  kube-apiserver container: %s\n' "$el" "$(state)"
  sleep 3
done
if [ "$started" = 1 ]; then
  ok "API server restarted and ready with the authentication configuration (schema and CEL accepted) after $(( $(date +%s) - t0 ))s"
else
  bad "API server not ready with the configuration after ${limit}s; last log lines:"; apiserver_logs
  echo "Keeping the cluster for inspection (delete with: kind delete cluster --name $CLUSTER)"; KEEP=1
  summary "LV-05"; exit 1
fi

SERVER="$($KUBECTL config view --minify -o jsonpath='{.clusters[0].cluster.server}')"
$KUBECTL config view --raw --minify -o jsonpath='{.clusters[0].cluster.certificate-authority-data}' | base64 -d >"$W/cluster-ca.pem"
printf 'apiVersion: v1\nkind: Config\n' >"$W/empty.kubeconfig"
# whoami CASE -> JSON SelfSubjectReview on success; "Unauthorized" text on refusal. No client certificate is sent.
whoami() {
  kubectl --request-timeout=10s --kubeconfig="$W/empty.kubeconfig" --server="$SERVER" --certificate-authority="$W/cluster-ca.pem" \
    --token="$(fx mint "$W" "$1")" auth whoami -o json 2>&1
}

say "Wait for the API server to fetch the issuers' keys"
for _ in $(seq 1 45); do whoami ok | grep -q '"username"' && break; sleep 2; done

expect_user() {      # CASE USERNAME GROUP
  local out; out="$(whoami "$1")"
  if grep -q "\"username\": \"$2\"" <<<"$out" && grep -q "\"$3\"" <<<"$out"; then ok "$1 -> $2 (group $3)"
  else bad "$1 expected user $2 / group $3 — got: $out"; fi
}
expect_refused() {   # CASE WHY
  local out; out="$(whoami "$1")"
  if grep -qi "unauthorized" <<<"$out"; then ok "$1 refused ($2)"; else bad "$1 should be refused ($2) — got: $out"; fi
}

say "Cases"
expect_user    ok          "oidc:ana@enterprise-one.example" "oidc:k8s-readers"
expect_refused unverified  "email_verified=false cannot become a username"
expect_refused aal2        "claimValidationRule: acr must be aal3"
expect_refused long-lived  "claimValidationRule: exp - iat <= 3600"
expect_refused wrong-aud   "audience not in issuer.audiences"
expect_user    ci-ok       "ci:repo:enterprise-one/platform-deploy:environment:production" "ci:deployers"
expect_refused ci-other    "claimValidationRule: only the production environment"

say "Kubernetes version for the record"
$KUBECTL version | sed -n 's/^Server Version: /server /p'
[ "$FAIL" -gt 0 ] && { echo "API server log tail for diagnosis:"; apiserver_logs; }
summary "LV-05 structured authentication (Listing 59.1)"
