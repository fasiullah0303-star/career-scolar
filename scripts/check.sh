#!/usr/bin/env bash
# One command that runs everything before a deploy:  bash scripts/check.sh
#   1. the data validation script (fails on contradictions, lists missing information)
#   2. every automated test, including the browser journey (skipped automatically when Node/Playwright are missing)
# Add --skip-tests to run only the data validation. Nothing here changes data or deploys anything.
set -u
cd "$(dirname "$0")/.."
PY="${PYTHON:-python}"
status=0
echo "== Data validation"
"$PY" -m flask --app app data-audit || status=1
if [ "${1:-}" != "--skip-tests" ]; then
  echo; echo "== Tests"
  "$PY" -m pytest tests -q -p no:cacheprovider || status=1
fi
echo; [ "$status" -eq 0 ] && echo "ALL CHECKS PASSED" || echo "CHECKS FAILED (see above)"
exit "$status"
