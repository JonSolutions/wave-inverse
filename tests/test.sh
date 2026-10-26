#!/bin/bash
set -u

mkdir -p /logs/verifier
printf '0\n' > /logs/verifier/reward.txt

if [ -d /app/waveinv ]; then
  chmod -R a+rX /app/waveinv
fi

set +e
PYTHONPATH=/app:/tests python -m pytest -q /tests/test_hidden.py --ctrf /logs/verifier/ctrf.json
status=$?
set -e

if [ ! -f /logs/verifier/ctrf.json ]; then
  cat > /logs/verifier/ctrf.json <<'EOF'
{"results":{"tool":{"name":"pytest"},"summary":{"tests":1,"passed":0,"failed":1,"skipped":0,"pending":0,"other":0,"start":0,"stop":0},"tests":[{"name":"verifier-startup","status":"failed","duration":0,"message":"pytest did not produce CTRF output"}]}}
EOF
fi

if [ "$status" -eq 0 ]; then
  printf '1\n' > /logs/verifier/reward.txt
fi

exit 0
