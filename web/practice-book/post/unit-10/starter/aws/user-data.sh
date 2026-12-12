#!/usr/bin/env bash
# Unit 10 별책 미션 · EC2 첫 부팅 스크립트 (제공 파일 · 실제 배포용 — 이 별책에서는 실행하지 않았습니다)
# EC2 인스턴스를 만들 때 '사용자 데이터' 칸에 넣으면 첫 부팅 때 한 번 실행됩니다. (Ubuntu 24.04 기준)
set -euo pipefail

apt-get update -y
apt-get install -y ca-certificates curl git python3 python3-pip
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
# shellcheck source=/dev/null
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update -y
apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
usermod -aG docker ubuntu

install -d -o ubuntu -g ubuntu /srv/schedule
# 이후 순서는 RUNBOOK.md '처음 배포'를 따릅니다: 저장소 받기 → .env 만들기 → docker compose up -d --build --wait
