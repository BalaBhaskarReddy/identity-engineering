#!/usr/bin/env bash
# LV-06 — Listing 36.1 (manifests/good/peer-authentication.yaml, applied verbatim) on Istio in kind.
# Shows the effect of mesh-wide STRICT mTLS: before it, a plaintext client outside the mesh can call a meshed pod
# (Istio's default is PERMISSIVE); after it, the same call fails while mesh-to-mesh calls keep working over mTLS.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
. ../_engines/kind-lib.sh
need kind kubectl docker python3 curl tar
ISTIO_VERSION="${ISTIO_VERSION:-1.32.0}"     # Istio 1.32 supports Kubernetes 1.33-1.37 (istio.io supported releases)

BIN="$PWD/.generated/bin"; mkdir -p "$BIN"
if command -v istioctl >/dev/null 2>&1 && istioctl version --remote=false 2>/dev/null | grep -q "^${ISTIO_VERSION}"; then
  ISTIOCTL=istioctl
else
  if [ ! -x "$BIN/istioctl-$ISTIO_VERSION" ]; then
    say "Downloading istioctl $ISTIO_VERSION from GitHub releases"
    url="https://github.com/istio/istio/releases/download/${ISTIO_VERSION}/istioctl-${ISTIO_VERSION}-linux-amd64.tar.gz"
    curl -fsSL "$url" | tar -xz -C "$BIN" istioctl || die "download failed: $url"
    mv "$BIN/istioctl" "$BIN/istioctl-$ISTIO_VERSION"
  fi
  ISTIOCTL="$BIN/istioctl-$ISTIO_VERSION"
fi
echo "istioctl: $($ISTIOCTL version --remote=false 2>/dev/null | head -1)"

kind_up ie-lab24-mesh
trap kind_down EXIT
m="$(server_minor)"; echo "API server: Kubernetes 1.$m"
{ [ "$m" -ge 33 ] && [ "$m" -le 37 ]; } || echo "WARNING: Istio 1.32 supports Kubernetes 1.33-1.37; results outside that range are not conclusive"

say "Install Istio $ISTIO_VERSION (minimal profile: istiod only)"
$ISTIOCTL install --context "kind-$CLUSTER" --set profile=minimal -y >/dev/null || die "istioctl install failed"
$KUBECTL -n istio-system rollout status deploy/istiod --timeout=180s >/dev/null || die "istiod not ready"
ok "istiod running"

say "Deploy test workloads"
$KUBECTL apply -f kind/workloads.yaml >/dev/null
for d in mesh/web mesh/client plain/client; do
  $KUBECTL -n "${d%/*}" rollout status "deploy/${d#*/}" --timeout=240s >/dev/null || die "deployment $d not ready"
done
# Since Istio 1.27 the proxy is injected as a Kubernetes native sidecar by default: an init container with
# restartPolicy Always. Older behaviour (and ENABLE_NATIVE_SIDECARS=false) puts it among the regular containers.
init="$($KUBECTL -n mesh get pod -l app=web -o jsonpath='{.items[0].spec.initContainers[*].name}')"
ctr="$($KUBECTL -n mesh get pod -l app=web -o jsonpath='{.items[0].spec.containers[*].name}')"
if grep -qw istio-proxy <<<"$init"; then ok "sidecar injected into mesh/web as a native sidecar (initContainers: $init)"
elif grep -qw istio-proxy <<<"$ctr"; then ok "sidecar injected into mesh/web as a regular container (containers: $ctr)"
else bad "no istio-proxy in mesh/web (initContainers: ${init:-none}; containers: $ctr)"; fi

# call NS -> HTTP status from that namespace's client to the meshed web service ("000" when the connection fails)
call() {
  $KUBECTL -n "$1" exec deploy/client -c client -- \
    curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://web.mesh.svc.cluster.local/ 2>/dev/null || true
}

say "Before Listing 36.1 (default PERMISSIVE)"
for _ in $(seq 1 20); do [ "$(call mesh)" = 200 ] && break; sleep 3; done
s="$(call mesh)";  [ "$s" = 200 ] && ok "mesh -> mesh: $s" || bad "mesh -> mesh: $s"
s="$(call plain)"; [ "$s" = 200 ] && ok "plain -> mesh (plaintext accepted while PERMISSIVE): $s" || bad "plain -> mesh: $s"

say "Apply Listing 36.1 unchanged"
if $KUBECTL apply -f manifests/good/peer-authentication.yaml; then ok "PeerAuthentication accepted by the cluster"; else bad "apply refused"; fi
for _ in $(seq 1 30); do [ "$(call plain)" != 200 ] && break; sleep 2; done

say "After Listing 36.1 (mesh-wide STRICT)"
s="$(call mesh)";  [ "$s" = 200 ] && ok "mesh -> mesh still works over mTLS: $s" || bad "mesh -> mesh: $s"
s="$(call plain)"; [ "$s" != 200 ] && ok "plain -> mesh refused (plaintext rejected): ${s:-no response}" || bad "plain -> mesh still accepted: $s"

say "Versions for the record"
$KUBECTL version | sed -n 's/^Server Version: /kubernetes /p'
$ISTIOCTL version --context "kind-$CLUSTER" 2>/dev/null | sed -n 's/^control plane version: /istio control plane /p'
summary "LV-06 mesh-wide STRICT mTLS (Listing 36.1)"
