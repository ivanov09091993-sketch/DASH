#!/usr/bin/env bash
# Регресс-наборы: 68 проверок дашборда (предыдущий эталон 3.24.35) + 26 конвертера (1.3)
# + 53 проверки 3.24.46 + 37 проверок презентации эталона 3.24.47.
# Запускать из корня репозитория: bash work/run_tests.sh (или bash run_tests.sh — делегирует сюда).
set -e
cd "$(dirname "$0")/.."
if [ ! -d node_modules/jsdom ]; then npm install jsdom@24 --no-audit --no-fund; fi
for t in work/test_v3268.js work/test_v3268a.js work/test_v3268b.js work/test_v3268plu.js work/test_v32446.js work/test_v32447.js work/test_conv13.js; do
  echo "===== $t"
  node "$t" | grep -E "RESULT|FAIL" || true
done
