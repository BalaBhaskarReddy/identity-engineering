#!/usr/bin/env sh
# Runs `make tools` (where a lab has it) and `make test` in every lab, keeps a full log per lab and prints one
# summary line per lab plus totals. Intended to be called from labs/Makefile, which puts the labs' virtual
# environment first on PATH so that `python3` in every lab Makefile is the venv interpreter.
set -u
cd "$(dirname "$0")/.."
LOGDIR="${IE_LOGDIR:-$HOME/ie-labs-logs/$(date +%Y-%m-%d)}"
mkdir -p "$LOGDIR"
total=0; passed=0; failed=0; skipped=0; failed_labs=""
echo "python3: $(command -v python3) ($(python3 --version 2>&1))"
echo "full logs: $LOGDIR"
for d in lab-*/; do
  lab="${d%/}"
  log="$LOGDIR/$lab.log"
  {
    if grep -q '^tools:' "$lab/Makefile"; then make -C "$lab" tools; fi && make -C "$lab" test
  } >"$log" 2>&1
  rc=$?
  ran=$(grep -E '^Ran [0-9]+ test' "$log" | tail -1 | awk '{print $2}')
  ran=${ran:-0}
  skips=$(grep -oE 'skipped=[0-9]+' "$log" | tail -1 | cut -d= -f2)
  skips=${skips:-0}
  total=$((total + ran)); skipped=$((skipped + skips))
  if [ $rc -eq 0 ]; then
    passed=$((passed + 1)); status="OK"
    [ "$skips" -gt 0 ] && status="OK (skipped=$skips)"
  else
    failed=$((failed + 1)); failed_labs="$failed_labs $lab"; status="FAILED (see $log)"
  fi
  printf '%-36s %4s tests  %s\n' "$lab" "$ran" "$status"
done
echo "----"
echo "labs passed: $passed, labs failed: $failed, Python tests run: $total, skipped: $skipped"
[ -n "$failed_labs" ] && echo "failed:$failed_labs"
[ $failed -eq 0 ]
