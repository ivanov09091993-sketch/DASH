#!/usr/bin/env bash
# Короткая обёртка: делегирует в work/run_tests.sh (тот сам переходит в корень репозитория).
# Запуск из корня репозитория: bash run_tests.sh
exec bash "$(dirname "$0")/work/run_tests.sh" "$@"
