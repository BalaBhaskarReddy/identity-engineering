#!/usr/bin/env sh
# Fetch the pinned engines and libraries used by the labs into a cache outside the repository.
# Part IV (Labs 11-15): OPA, OpenFGA CLI, cedarpy — pinned 2026-11-23.
# Part V (Labs 17-25, 36): py-spiffe, python-hcl2, PyYAML (pip); swtpm, tpm2-tools, tpm2-openssl, FreeRADIUS and
# eapol_test (Debian/Ubuntu packages, Lab 36 only) — pinned 2026-11-23. Prints SHA-256 digests of downloaded binaries.
# Parts X-XI (Labs 35, 41-45): opentelemetry-sdk 1.45.2 (Lab 44 transport), cel-python 0.5.0 (Lab 42 CEL rules);
# ML-KEM/ML-DSA come from pyca/cryptography 50.0.1 (bundled OpenSSL 4.0.2) for Lab 41 — pinned 2026-11-24.
set -eu
BIN="${IE_ENGINES:-$HOME/.cache/identity-engineering/bin}"
OPA_VERSION="v1.22.4"
FGA_VERSION="0.9.0"
CEDARPY_VERSION="4.12.2"
SPIFFE_VERSION="0.4.0"          # py-spiffe (SPIFFE project's Python library): Labs 21, 23
HCL2_VERSION="8.2.0"            # python-hcl2: Lab 22 (terraform binary not obtainable in the authoring environment)
mkdir -p "$BIN"
if [ ! -x "$BIN/opa" ]; then
  curl -fsSL -o "$BIN/opa" "https://github.com/open-policy-agent/opa/releases/download/${OPA_VERSION}/opa_linux_amd64_static" || echo "opa download failed (Part IV labs only)"
  [ -f "$BIN/opa" ] && chmod +x "$BIN/opa"
fi
if [ ! -x "$BIN/fga" ]; then
  tmp="$(mktemp -d)"
  if curl -fsSL -o "$tmp/fga.tgz" "https://github.com/openfga/cli/releases/download/v${FGA_VERSION}/fga_${FGA_VERSION}_linux_amd64.tar.gz"; then
    tar -xzf "$tmp/fga.tgz" -C "$tmp" fga && mv "$tmp/fga" "$BIN/fga"
  else
    echo "fga download failed (Part IV labs only)"
  fi
  rm -rf "$tmp"
fi
python3 -c "import cedarpy" 2>/dev/null || python3 -m pip install "cedarpy==${CEDARPY_VERSION}"
python3 -c "import spiffe" 2>/dev/null || python3 -m pip install "spiffe==${SPIFFE_VERSION}"
python3 -c "import hcl2" 2>/dev/null || python3 -m pip install "python-hcl2==${HCL2_VERSION}"
python3 -c "import yaml" 2>/dev/null || python3 -m pip install "PyYAML"
# Part IX (Labs 32, 33/34, 40): sd-jwt reference implementation (pulls jwcrypto) and the official MCP Python SDK.
python3 -c "import sd_jwt" 2>/dev/null || python3 -m pip install "sd-jwt==0.10.4"
python3 -c "import mcp" 2>/dev/null || python3 -m pip install "mcp==2.3.0"
python3 -c "import opentelemetry.sdk" 2>/dev/null || python3 -m pip install "opentelemetry-sdk==1.45.2"
python3 -c "import celpy" 2>/dev/null || python3 -m pip install "cel-python==0.5.0"
python3 -c "from cryptography.hazmat.primitives.asymmetric import mldsa" 2>/dev/null || python3 -m pip install "cryptography==50.0.1"
if [ "${IE_LAB36:-0}" = "1" ] && ! command -v swtpm >/dev/null 2>&1; then
  # Lab 36 only; needs root. Versions observed 2026-11-23 on Ubuntu 24.04: swtpm 0.7.3, tpm2-tools 5.6,
  # tpm2-openssl 1.2.0, FreeRADIUS 3.2.5, eapoltest 2.10.
  apt-get update -qq && apt-get install -y -qq swtpm swtpm-tools tpm2-tools tpm2-openssl freeradius eapoltest
fi
[ -x "$BIN/opa" ] && "$BIN/opa" version | head -1
[ -x "$BIN/fga" ] && "$BIN/fga" version
[ -x "$BIN/opa" ] && sha256sum "$BIN/opa" "$BIN/fga" || true
