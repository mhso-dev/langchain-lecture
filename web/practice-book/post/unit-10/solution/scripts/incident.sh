#!/usr/bin/env bash
# Unit 10 별책 미션 · 사고 내기 (제공 파일 — 복구 훈련용)
# 운영자가 실수로 편성표를 지운 상황을 만듭니다. 진짜 데이터에는 절대 쓰지 않습니다.
set -euo pipefail

cd "$(dirname "$0")/.."
ENV_FILE="${ENV_FILE:-.env}"
set -a
# shellcheck source=/dev/null
source "$ENV_FILE"
set +a

docker compose --env-file "$ENV_FILE" exec -T db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 -q \
  -c "TRUNCATE sched.audit_log, sched.review_threads, sched.change_requests, sched.slots CASCADE"
echo "INCIDENT_DONE 편성표·변경 요청·변경 기록을 비웠습니다"
