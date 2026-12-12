#!/usr/bin/env bash
# Unit 10 별책 미션 · 백업 (해설용 완성본)
# 사용:  bash scripts/backup.sh [이름]        → backups/<이름>.dump  (이름을 안 주면 시각으로 만듭니다)
# DB 컨테이너 안의 pg_dump로 뜹니다. 내 컴퓨터에 PostgreSQL 도구를 설치할 필요가 없습니다.
set -euo pipefail

cd "$(dirname "$0")/.."
ENV_FILE="${ENV_FILE:-.env}"
set -a
# shellcheck source=/dev/null
source "$ENV_FILE"
set +a

name="${1:-$(date +%Y%m%d-%H%M%S)}"
mkdir -p backups
target="backups/${name}.dump"

# -Fc: pg_restore로 골라 복구할 수 있는 압축 형식.  -T: 터미널 없이(파이프로) 실행
docker compose --env-file "$ENV_FILE" exec -T db pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc > "$target"

# 빈 파일이면 실패로 봅니다(백업이 '만들어졌다'와 '쓸 수 있다'는 다릅니다).
if [ ! -s "$target" ]; then
  echo "BACKUP_FAILED 빈 파일: $target" >&2
  rm -f "$target"
  exit 1
fi
tables=$(docker compose --env-file "$ENV_FILE" exec -T db pg_restore --list < "$target" | grep -c "TABLE DATA" || true)
echo "BACKUP_OK $target $(wc -c < "$target" | tr -d ' ')bytes tables=${tables}"
