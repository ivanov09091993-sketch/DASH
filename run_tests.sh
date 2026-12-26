#!/usr/bin/env bash
# Регресс-наборы: 68 проверок дашборда (3.24.35) + 26 конвертера (1.3).
# Запускать из корня репозитория: bash work/run_tests.sh
set -e
cd "$(dirname "$0")/.."
if [ ! -d node_modules/jsdom ]; then npm install jsdom@24 --no-audit --no-fund; fi
for t in work/test_v3268.js work/test_v3268a.js work/test_v3268b.js work/test_v3268plu.js work/test_conv13.js; do
  echo "===== $t"
  node "$t" | grep -E "RESULT|FAIL" || true
done
