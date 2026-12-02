#!/usr/bin/env sh
# Lab 01 validation wrapper (exits non-zero on failure).
set -e
cd "$(dirname "$0")/.."
python3 tests/validate.py "${1:-http://localhost:8080}"
