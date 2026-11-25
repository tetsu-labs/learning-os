#!/usr/bin/env bash
set -euo pipefail
# CI-only isolated project; never target an existing environment.
[[ "${GITHUB_ACTIONS:-}" == true ]] || { echo "CI only"; exit 2; }
export COMPOSE_PROJECT_NAME="taskfault${GITHUB_RUN_ID}${GITHUB_RUN_ATTEMPT}"
cd "$(dirname "$0")/.."
base=http://127.0.0.1:8080
cleanup(){ docker compose down; }
trap cleanup EXIT
wait_up(){ for i in $(seq 1 90); do if curl -fsS --max-time 5 "$base/actuator/health" >/dev/null; then return 0; fi; sleep 3; done; return 1; }
docker compose up -d --build
wait_up
curl -fsS -H 'Content-Type: application/json' -d '{"title":"fault sentinel"}' "$base/tasks" >/tmp/fault-sentinel.json
check_data(){ curl -fsS "$base/tasks" | python3 -c 'import json,sys; assert json.load(open("/tmp/fault-sentinel.json")) in json.load(sys.stdin)'; }
docker compose stop app
if curl -fsS --max-time 5 "$base/tasks"; then exit 1; fi
docker compose start app
wait_up
check_data
test "$(curl -s -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' -d '{"title":" "}' "$base/tasks")" = 400
test "$(curl -s -o /dev/null -w '%{http_code}' "$base/tasks/999999999")" = 404
for fault in password host; do
  if [[ "$fault" == password ]]; then override='DB_PASSWORD=deliberately-invalid'; else override='DB_HOST=invalid.invalid'; fi
  # One-off container has no published port and cannot alter the healthy app.
  set +e
  timeout 120 docker compose run --rm --no-deps -e "$override" app >"/tmp/fault-$fault.log" 2>&1
  rc=$?
  set -e
  if [[ "$rc" != 1 ]]; then cat "/tmp/fault-$fault.log"; exit 1; fi
  grep -Ei 'flyway|jdbc|communications link|access denied|unknownhost' "/tmp/fault-$fault.log"
  wait_up
  check_data
done
