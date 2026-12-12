#!/usr/bin/env bash
# Unit 10 별책 미션 · 배포 (제공 파일)
# 사용:  bash scripts/deploy.sh <새 버전>
# 순서: 지금 버전 기억 → 백업 → 새 버전으로 교체 → 배포 게이트(ops_tools.py gate --live) → 막히면 이전 버전으로 되돌림
# 게이트는 읽기 전용 테스트만 돌립니다. 운영 중인 데이터와 승인 대기를 건드리지 않습니다.
# 같은 스크립트를 내 컴퓨터에서도, 서버에서도 씁니다. 서버에서 돌리는 것은 이 별책에서 실행하지 않았습니다.
set -euo pipefail

cd "$(dirname "$0")/.."
ENV_FILE="${ENV_FILE:-.env}"
set -a
# shellcheck source=/dev/null
source "$ENV_FILE"
set +a

new="${1:?새 버전 이름을 지정하세요: bash scripts/deploy.sh v2}"
PYTHON="${PYTHON:-uv run python}"
compose=(docker compose --env-file "$ENV_FILE")
health="http://127.0.0.1:${PROXY_PORT:-18080}/health"

prev=$(curl -fsS "$health" 2>/dev/null | sed -n 's/.*"version":"\([^"]*\)".*/\1/p' || true)
echo "[1/4] 지금 버전: ${prev:-없음} → 새 버전: ${new}"

echo "[2/4] 배포 전 백업"
bash scripts/backup.sh "pre-${new}"

echo "[3/4] 새 버전으로 교체"
APP_VERSION="$new" "${compose[@]}" up -d --build --wait api >/dev/null 2>&1

echo "[4/4] 배포 게이트 (읽기 전용 테스트)"
# shellcheck disable=SC2086
if $PYTHON ops_tools.py gate --live | tail -1; then
  echo "DEPLOY_DONE ${new}  (.env의 APP_VERSION도 ${new}로 바꿔 두세요)"
  exit 0
fi

[ -n "$prev" ] || { echo "ROLLBACK_IMPOSSIBLE 이전 버전을 알 수 없음" >&2; exit 1; }
echo "게이트가 막았습니다 → 이전 버전 ${prev}(으)로 되돌립니다"
PB_FAULT="" APP_VERSION="$prev" "${compose[@]}" up -d --wait api >/dev/null 2>&1
echo "ROLLBACK_OK ${prev}"
exit 1
