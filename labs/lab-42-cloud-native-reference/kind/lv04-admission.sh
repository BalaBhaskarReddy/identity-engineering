#!/usr/bin/env bash
# LV-04 — Listing 59.2 (k8s/admission-policy.yaml, applied verbatim) on a real kube-apiserver in kind.
# Every pod is submitted with --dry-run=server: admission policies still run, but nothing is scheduled or pulled,
# so the illustrative image digest below never has to exist.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
. ../_engines/kind-lib.sh
need kind kubectl docker python3
kind_up ie-lab42-vap
trap kind_down EXIT
require_minor 30                        # admissionregistration.k8s.io/v1 ValidatingAdmissionPolicy is GA in 1.30

DIGEST="registry.k8s.io/pause@sha256:0000000000000000000000000000000000000000000000000000000000000000"  # illustrative
M1="every pod runs as a named service account"
M2="no automounted API token"
M3="images are pinned by digest"
M4="init container images are pinned by digest"

say "Apply Listing 59.2 unchanged"
if $KUBECTL apply -f k8s/admission-policy.yaml; then ok "policy and binding accepted by the API server"; else bad "apply refused"; fi

for ns in vap-prod vap-dev; do $KUBECTL create namespace "$ns" >/dev/null 2>&1 || true; done
$KUBECTL label namespace vap-prod enterprise-one.example/tier=prod --overwrite >/dev/null
for ns in vap-prod vap-dev; do $KUBECTL -n "$ns" create serviceaccount reporting-export >/dev/null 2>&1 || true; done

# pod NS NAME SA AUTOMOUNT IMAGE -> prints the API server's answer to a server-side dry-run create
pod() {
  local sa_line="" am_line=""
  [ -n "$3" ] && sa_line="  serviceAccountName: $3"
  [ -n "$4" ] && am_line="  automountServiceAccountToken: $4"
  $KUBECTL -n "$1" apply --dry-run=server -f - 2>&1 <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: $2
spec:
$sa_line
$am_line
  containers:
  - name: app
    image: $5
EOF
}

# pod_init NS NAME INIT_IMAGE -> a compliant pod whose init container uses INIT_IMAGE
pod_init() {
  $KUBECTL -n "$1" apply --dry-run=server -f - 2>&1 <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: $2
spec:
  serviceAccountName: reporting-export
  automountServiceAccountToken: false
  initContainers:
  - name: init
    image: $3
  containers:
  - name: app
    image: $DIGEST
EOF
}

# The binding takes a few seconds to become effective after creation: wait until a violating pod is refused.
say "Wait for the binding to take effect"
for _ in $(seq 1 30); do pod vap-prod probe "" "" busybox | grep -q "denied request" && break; sleep 2; done

# expect_denied LABEL MESSAGE OUTPUT / expect_allowed LABEL OUTPUT
expect_denied() {
  if grep -q "ValidatingAdmissionPolicy 'workload-identity-baseline' with binding 'workload-identity-baseline-prod' denied request" <<<"$3" && grep -qF "$2" <<<"$3"
  then ok "$1"; else bad "$1 — got: $3"; fi
}
expect_allowed() { if grep -q "created (server dry run)" <<<"$2"; then ok "$1"; else bad "$1 — got: $2"; fi; }

say "Cases (namespace vap-prod is bound; vap-dev is not)"
expect_denied  "default service account refused (rule 1)"            "$M1" "$(pod vap-prod p1 ""               ""    busybox)"
expect_denied  "token automount not disabled refused (rule 2)"       "$M2" "$(pod vap-prod p2 reporting-export ""    "$DIGEST")"
expect_denied  "image by tag refused (rule 3)"                       "$M3" "$(pod vap-prod p3 reporting-export false busybox:1.36)"
expect_denied  "init container image by tag refused (rule 4)"        "$M4" "$(pod_init vap-prod p6 busybox:1.36)"
expect_allowed "compliant pod admitted"                                     "$(pod vap-prod p4 reporting-export false "$DIGEST")"
expect_allowed "binding scope: same violating pod admitted in vap-dev"      "$(pod vap-dev  p5 ""               ""    busybox)"

say "Kubernetes version for the record"
$KUBECTL version | sed -n 's/^Server Version: /server /p'
summary "LV-04 admission policy (Listing 59.2)"
