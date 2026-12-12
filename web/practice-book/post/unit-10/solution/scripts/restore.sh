#!/usr/bin/env bash
# Unit 10 별책 미션 · 복구 (해설용 완성본)
# 사용:  bash scripts/restore.sh backups/<이름>.dump
# 순서: API를 멈춤 → 백업 내용으로 되돌림 → API를 다시 켬 → /health 확인
set -euo pipefail

cd "$(dirname "$0")/.."
ENV_FILE="${ENV_FILE:-.env}"
set -a
# shellcheck source=/dev/null
source "$ENV_FILE"
set +a

dump="${1:?복구할 백업 파일을 지정하세요: bash scripts/restore.sh backups/<이름>.dump}"
[ -s "$dump" ] || { echo "RESTORE_FAILED 파일이 없거나 비어 있음: $dump" >&2; exit 1; }
compose=(docker compose --env-file "$ENV_FILE")

# 복구 중에 API가 쓰면 안 되므로 먼저 멈춥니다.
"${compose[@]}" stop api >/dev/null 2>&1

# --clean --if-exists: 지금 있는 표를 지우고 백업의 표로 바꿉니다.  --single-transaction: 중간에 실패하면 전부 취소
"${compose[@]}" exec -T db pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  --clean --if-exists --no-owner --single-transaction < "$dump"

"${compose[@]}" start api >/dev/null 2>&1
for _ in $(seq 1 40); do
  if curl -fsS "http://127.0.0.1:${PROXY_PORT:-18080}/health" >/dev/null 2>&1; then
    echo "RESTORE_OK $dump"
    exit 0
  fi
  sleep 1
done
echo "RESTORE_FAILED 복구 뒤 /health가 응답하지 않음" >&2
exit 1
