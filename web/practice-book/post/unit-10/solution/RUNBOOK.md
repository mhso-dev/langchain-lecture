# 편성 변경 승인 API 운영 런북

> 이 문서의 **로컬 재현** 절은 이 별책에서 실제로 실행해 확인한 명령입니다.
> **실제 배포(AWS)** 절은 설계와 순서만 적은 것으로, 이 별책에서는 실행하지 않았습니다(계정·비용이 듭니다).

## 1. 구성

| 서비스 | 하는 일 | 바깥에 여는 포트 |
|---|---|---|
| proxy (nginx) | 바깥 요청을 받아 API로 넘김. SSE 버퍼링 끔 | 로컬 18080 / 서버 80·443 |
| api (FastAPI) | 편성 변경 심사·승인. 심사는 실제 OpenAI 모델이 진행(바깥으로 나가는 요청은 이것뿐) | 열지 않음(프록시만 접근) |
| db (PostgreSQL+pgvector) | 편성표·승인 대기(체크포인트) 저장. 볼륨 `pgdata` | 로컬 127.0.0.1:25439 / 서버에서는 열지 않음 |

## 2. 처음 띄우기 (로컬 재현)

```bash
cp .env.example .env            # 비밀번호를 바꿉니다
export OPENAI_API_KEY=...       # 셸에 이미 있으면 생략. 또는 .env의 OPENAI_API_KEY 줄 주석을 풀고 적습니다
uv run python ops_tools.py preflight     # 키·비밀번호·포트 확인. 키가 없으면 ENV_MISSING:OPENAI_API_KEY
docker compose up -d --build --wait
curl http://127.0.0.1:18080/health       # "model"에 연결한 모델 이름이 보입니다
```

**API 키 다루기**

- 키는 셸 환경변수나 `.env`에만 둡니다. `compose.yaml`은 `${OPENAI_API_KEY}`로 받아 **api 컨테이너에만** 넘깁니다.
- 이미지에는 넣지 않습니다(`.dockerignore`가 `.env`를 빼고, Dockerfile에 키를 받는 `ARG`·`ENV`가 없습니다).
- 키가 없으면 api가 켜지지 않습니다. `docker compose logs api`에 `OPENAI_API_KEY가 없습니다`가 보입니다.
- `docker compose config`는 값을 풀어서 보여 주므로 화면 공유·로그 수집 중에는 실행하지 않습니다.
- 사용량 확인: `curl -s -H "X-User-Id: u_mgr_bora" http://127.0.0.1:18080/api/usage` — 컨테이너가 켜진 뒤 실제로 쓴 토큰 수와
  모델 응답 대기 시간. 금액은 계산하지 않습니다(단가는 OpenAI 가격표에서 그날 값을 확인).

## 3. 배포 (로컬 재현 · 서버에서도 같은 스크립트)

```bash
bash scripts/deploy.sh v2
```

순서: 지금 버전 기억 → `backup.sh pre-v2` → 새 이미지로 api 교체 → `ops_tools.py gate --live`
→ `DEPLOY_BLOCK`이면 이전 버전으로 되돌리고 종료 코드 1.

`--live`는 읽기 전용 테스트만 돌립니다. 전체 스모크 테스트(`pytest tests`)는 시작할 때 데이터를 처음 상태로 되돌리므로
**방금 띄운 빈 스택(CI·훈련용)에서만** 돌립니다. 운영 중인 스택에 전체 테스트를 돌리면 승인 대기와 변경 기록이 사라집니다.

`--live` 게이트는 모델을 부르지 않습니다. 전체 스모크 테스트는 심사 5건을 실제 모델로 돌리므로 실행할 때마다 토큰을 씁니다.

확인: `curl -s http://127.0.0.1:18080/health` 의 `version`.

## 4. 복구

증상: `/health`의 `slots`가 0이거나, 편성표가 비어 보인다.

```bash
ls -lt backups/                         # 가장 최근 백업 확인
bash scripts/restore.sh backups/<이름>.dump
curl -s http://127.0.0.1:18080/health    # slots 24, change_requests 8
```

복구는 API를 멈추고 진행합니다. 백업 시점 이후의 변경은 사라지므로, 복구 뒤 변경 기록(`audit_log`)을 보고 다시 처리할 요청을 확인합니다.
승인 대기 중이던 심사(체크포인트)도 백업에 들어 있어 함께 돌아옵니다.

## 5. 재시작

```bash
docker compose restart api      # API만. 승인 대기는 DB에 있으므로 남습니다
docker compose down             # 전부 내림. 볼륨은 남음
docker compose up -d --wait     # 다시 올림 → 데이터 그대로
```

`docker compose down -v`는 볼륨까지 지웁니다. 훈련용 스택 말고는 쓰지 않습니다.

## 6. 롤백

`deploy.sh`가 게이트에서 막히면 자동으로 되돌립니다. 수동으로 할 때:

```bash
APP_VERSION=<이전 버전> docker compose up -d --wait api
```

데이터까지 되돌려야 하면 4번 복구 절차로 `backups/pre-<버전>.dump`를 씁니다.

## 7. 실제 배포 (AWS · 이 별책에서는 미실행)

1. 예산 알람을 먼저 만든다 — `aws/billing-alarm.json` (월 10달러, 알림 받을 주소).
2. 배포 전용 IAM 사용자/역할을 만든다. 루트 계정 키는 만들지 않는다.
3. 보안 그룹을 만든다 — `aws/security-group.json`. 443·80만 전체 공개, 22는 운영자 IP 하나(/32), 5432·8000은 열지 않는다.
4. EC2를 만들 때 사용자 데이터에 `aws/user-data.sh`를 넣는다(Docker 설치).
5. 서버에서 `/srv/schedule`에 저장소를 받고 `.env`를 만든 뒤 2번 절차로 띄운다. 서버의 `.env`에는 운영용 `OPENAI_API_KEY`를 적고
   파일 권한을 `600`으로 둔다(개발용 키와 따로 발급해, 새면 그 키만 폐기할 수 있게 한다).
6. 이후 배포는 GitHub Actions의 deploy 작업이 `scripts/deploy.sh`를 부른다 — `.github/workflows/ci.yml`.
   test 작업은 저장소 Secrets의 `OPENAI_API_KEY`·`CI_POSTGRES_PASSWORD`를 쓴다.
7. 훈련이 끝나면 인스턴스·볼륨·탄력적 IP를 지운다(요금).
