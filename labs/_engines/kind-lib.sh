# Shared helpers for the kind-based local checks (LOCAL_VALIDATION LV-04, LV-05, LV-06). Sourced, not executed.
# Each script creates its own throwaway cluster and deletes it on exit (set KEEP=1 to keep it for inspection).
# Override the node image with KIND_NODE_IMAGE=kindest/node:vX.Y.Z if the kind default is too old.

PASS=0; FAIL=0

say()  { printf '\n== %s\n' "$*"; }
ok()   { PASS=$((PASS + 1)); printf '  PASS  %s\n' "$*"; }
bad()  { FAIL=$((FAIL + 1)); printf '  FAIL  %s\n' "$*"; }
die()  { printf 'ERROR: %s\n' "$*" >&2; exit 2; }

need() {
  for t in "$@"; do command -v "$t" >/dev/null 2>&1 || die "'$t' not found on PATH"; done
  docker info >/dev/null 2>&1 || die "Docker is not reachable (is the daemon / Docker Desktop running?)"
}

# kind_up NAME — create the cluster (idempotent) and point kubectl at it via KUBECTL.
kind_up() {
  CLUSTER="$1"
  if ! kind get clusters 2>/dev/null | grep -qx "$CLUSTER"; then
    say "Creating kind cluster $CLUSTER"
    if [ -n "${KIND_NODE_IMAGE:-}" ]; then
      kind create cluster --name "$CLUSTER" --image "$KIND_NODE_IMAGE" --wait 120s
    else
      kind create cluster --name "$CLUSTER" --wait 120s
    fi
  fi
  KUBECTL="kubectl --context kind-$CLUSTER"
  NODE="$CLUSTER-control-plane"   # used by the sourcing scripts (shellcheck disable=SC2034)
  export NODE
}

kind_down() {
  if [ "${KEEP:-0}" = "1" ]; then
    echo "KEEP=1: leaving cluster $CLUSTER running (delete with: kind delete cluster --name $CLUSTER)"
  else
    kind delete cluster --name "$CLUSTER" >/dev/null 2>&1 || true
  fi
}

# server_minor — Kubernetes minor version of the API server, e.g. 35.
server_minor() {
  $KUBECTL version -o json 2>/dev/null | python3 -c 'import json,re,sys; print(re.sub(r"\D","",json.load(sys.stdin)["serverVersion"]["minor"]))'
}

require_minor() {
  m="$(server_minor)"
  echo "API server: Kubernetes 1.$m"
  [ "$m" -ge "$1" ] || die "this check needs Kubernetes >= 1.$1; rerun with KIND_NODE_IMAGE=kindest/node:v1.$1.x (or newer)"
}

summary() {
  printf '\n----\n%s: %d passed, %d failed\n' "$1" "$PASS" "$FAIL"
  [ "$FAIL" -eq 0 ]
}
