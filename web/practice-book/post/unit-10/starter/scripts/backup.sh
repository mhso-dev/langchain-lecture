#!/usr/bin/env bash
# Unit 10 별책 미션 · 백업 (학생용 뼈대)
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

# TODO(S4): ① docker compose --env-file "$ENV_FILE" exec -T db pg_dump … -Fc 의 출력을 "$target"에 저장합니다.
#              (-U "$POSTGRES_USER" -d "$POSTGRES_DB" · -Fc는 pg_restore용 압축 형식 · -T는 터미널 없이 실행)
#           ② 파일이 비어 있으면([ ! -s "$target" ]) 지우고 "BACKUP_FAILED …"를 stderr로 내고 exit 1
#           ③ 성공하면 "BACKUP_OK <경로> <크기>bytes" 한 줄을 출력합니다.
echo "TODO(S4): backup.sh를 완성하세요" >&2
exit 1
