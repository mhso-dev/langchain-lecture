#!/usr/bin/env bash
# Unit 10 별책 미션 · 복구 (학생용 뼈대)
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

# TODO(S4): ① 파일이 없거나 비어 있으면 아무것도 건드리지 않고 "RESTORE_FAILED …"와 함께 exit 1  ([ -s "$dump" ])
#           ② docker compose --env-file "$ENV_FILE" stop api      — 복구 중에 API가 쓰지 못하게
#           ③ … exec -T db pg_restore -U … -d … --clean --if-exists --no-owner --single-transaction < "$dump"
#           ④ … start api  →  http://127.0.0.1:${PROXY_PORT:-18080}/health 가 응답할 때까지 최대 40초 기다림(curl -fsS)
#           ⑤ 응답하면 "RESTORE_OK <경로>" 출력 후 exit 0, 끝내 응답이 없으면 "RESTORE_FAILED …"와 exit 1
echo "TODO(S4): restore.sh를 완성하세요" >&2
exit 1
