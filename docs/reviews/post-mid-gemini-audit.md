# 후반부 개편 독립 교차 감사 보고서 (Gemini)

> 작성일: 2026-12-21 · 기준 문서: `docs/post-mid-reorganization.md`
> 감사 목적: 타 담당자가 반영한 FastAPI 모델 서비스(`model_api.py`) → Docker Compose → AWS/Nginx → GitHub Actions 및 Unit 08·11·10·별책 연결에서 **초보자 실행을 막는 결함·보안·오류 진단·UI 의무 잔존 여부**를 독립 검증

---

## 1. 감사 범위 · 근거 · 한계

- **검토 대상**
  - 코드·테스트·배포·CI: `apps/unit-09/model_api.py`, `tests/test_model_api.py`, `deploy/unit-10/compose.model.yml`, `deploy/unit-10/Dockerfile`, `deploy/unit-10/.env.example`, `deploy/unit-10/ci-cd-workflow.yml`, `.github/workflows/care-agent-ci.yml`, `.env.example`, `scripts/doctor.py`
  - 교재·노트북·슬라이드 원본·별책: `web/post-mid/unit-{08,10,11}/*.html`, `notebooks/unit-{08,10,11}/*.ipynb`, `notebooks-student/unit-{08,10,11}/*.ipynb`, `docs/slides-spec/post-mid/unit-{08,10,11}/*.json`, `web/practice-book/post/{index.html,unit-09,unit-10,unit-11}`
- **감사 제외**: 작업 중인 Unit 09 강의(`web/post-mid/unit-09/*`, `notebooks*/unit-09/*`), 본인 담당 Unit 07·10B, 전역 생성 산출물(`web/slides/*`, ZIP, manifest, PDF)
- **실행 검증**: `uv run pytest tests/test_model_api.py -v` 오프라인 실행 → **16 passed (0.33s)** (`FakeAnswerEngine` 기반)
- **감사 한계**
  - 실제 OpenAI API 호출, Docker 데몬 빌드/기동, PostgreSQL 컨테이너 연동(`test_care_service_smoke.py`), AWS EC2 및 GitHub Actions 원격 실행은 규칙상 수행하지 않고 정적 분석·오프라인 테스트로 검증함.
  - 따라서 실제 `gpt-6-luna` 호환성 결함(P0-1)과 Compose `.env` 탐색 동작(P0-2)은 저장소 내 타 검증 코드(`workflow_lab.py`, `care_agent_api.py`, `practice-book`) 및 Docker Compose v2 공식 동작 규칙에 근거함.

---

## 2. 발견사항 (중요도순)

### [P0] 실제 모델 호출 시 `gpt-6-luna` 초기화 크래시 + 무로그 `502`
- **위치**
  - `apps/unit-09/model_api.py:32,95,224-226`
  - `tests/test_model_api.py:1-130` (실제 `OpenAIAnswerEngine` 생성 경로 미검증)
  - 비교 근거: `src/langchain_lecture/workflow_lab.py:55`, `apps/unit-02/03_first_chatbot.py:51-53`, `apps/unit-09/care_agent_api.py:969`, `web/practice-book/post/index.html:64`
- **문제**
  - `DEFAULT_MODEL = "gpt-6-luna"`(`L32`)에 대해 `OpenAIAnswerEngine`가 `ChatOpenAI(model=model_name, temperature=0, timeout=timeout_seconds, max_retries=0)`(`L95`)만 전달함.
  - 저장소 전반에 명시되어 있듯 `gpt-6-luna`는 기본 `reasoning_effort="medium"` 상태에서 `temperature`를 보내면 HTTP `400`을 반환하므로 `reasoning_effort="none"`(및 `use_responses_api=False`)이 필수임.
  - `tests/test_model_api.py`는 `FakeAnswerEngine`만 써서 CI에서 통과하지만, `10-06` EC2 실호출 인수(`POST /api/ask`, `r.raise_for_status()`)는 전원 `502 model_error`로 실패함.
  - 설상가상으로 `model_api.py:224-226`이 `except Exception:`에서 **서버 로그를 한 줄도 남기지 않고** `502`를 반환해 초보자가 `docker compose logs model`로 원인을 찾을 수 없음.
- **최소 수정안**
  1. `model_api.py:95`에서 `model_name == "gpt-6-luna"`일 때 `reasoning_effort="none", use_responses_api=False`를 kwargs에 추가.
  2. `model_api.py:224`에서 `logger.exception("model_api ask failed request_id=%s", request_id)`로 서버 측 로그 기록(HTTP 응답 본문에는 상세 노출 금지 유지).
  3. `tests/test_model_api.py`에 `ChatOpenAI`를 monkeypatch해 `OpenAIAnswerEngine("gpt-6-luna", 30.0)`의 초기화 인자를 검증하는 오프라인 테스트 1건 추가.

### [P0] Docker Compose `-f deploy/unit-10/compose.model.yml`의 `.env` 경로 불일치로 기동 즉시 실패
- **위치**
  - `deploy/unit-10/compose.model.yml:1,11-12`
  - `deploy/unit-10/.env.example:1-8` (`MODEL_API_TOKEN` 누락)
  - `.env.example:32-35` (루트 `.env`에 `MODEL_API_TOKEN` 설정 안내)
  - `web/post-mid/unit-10/03-docker-compose-api-postgres-and-volumes.html:40-45`, `notebooks/unit-10/03` Cell 0, `notebooks-student/unit-10/03` Cell 0
  - `web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html:41-43`, `notebooks/unit-10/06` Cell 0, `notebooks-student/unit-10/06` Cell 0
- **문제**
  - 루트 `.env.example`은 저장소 루트 `.env`에 `MODEL_API_TOKEN`과 `OPENAI_API_KEY`를 적도록 안내하지만, Docker Compose v2에서 `-f deploy/unit-10/compose.model.yml`을 실행하면 기본 project directory가 `deploy/unit-10/`이 되어 **`deploy/unit-10/.env`만 자동 로드하고 루트 `.env`는 읽지 않음**.
  - `deploy/unit-10/.env.example`에도 `MODEL_API_TOKEN` 키가 빠져 있어, 학생이 루트 `.env`만 설정하거나 `deploy/unit-10/.env.example`을 복사한 뒤 교재 명령을 그대로 실행하면 `required variable MODEL_API_TOKEN is missing a value` 오류로 첫 단계부터 막힘.
  - 또한 `compose.model.yml`에 `MODEL_API_MODEL`·`MODEL_API_TIMEOUT_SECONDS` 전달과 `restart: unless-stopped`가 없어 EC2 재부팅·타임아웃 튜닝 시 추가 수정이 필요함.
- **최소 수정안**
  1. `compose.model.yml:1`, `10-03:42-45`, `10-06:41-43` 및 대응 노트북 명령을 `docker compose --env-file .env -f deploy/unit-10/compose.model.yml ...`로 통일(또는 서버 배포 시 `export` 주입 절차 2줄 명시).
  2. `deploy/unit-10/.env.example`에 `MODEL_API_TOKEN=` 항목 추가.
  3. `compose.model.yml`에 `restart: unless-stopped`와 선택 환경 변수(`MODEL_API_MODEL: ${MODEL_API_MODEL:-gpt-6-luna}`, `MODEL_API_TIMEOUT_SECONDS: ${MODEL_API_TIMEOUT_SECONDS:-30}`) 추가 검토.

### [P1] Unit 10-07 본문 명령과 실행 코드·`assert "6 passed"` 충돌
- **위치**
  - `web/post-mid/unit-10/07-pytest-api-and-agent-smoke-suite.html:628-649`
  - `notebooks/unit-10/07_pytest_api_and_agent_smoke_suite.ipynb` Cell 33~34 (및 `notebooks-student/unit-10/07` 동일 셀)
  - 관련 도식: `web/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html:456` (`pytest -v` → `6 passed`)
- **문제**
  - 설명문(`HTML L628,631`, 노트북 Cell 33)은 `pytest tests/test_care_service_smoke.py tests/test_model_api.py -v` 실행과 `6 passed`를 함께 서술하지만, 실제 코드(`HTML L634`, Cell 34)는 `tests/test_care_service_smoke.py`만 실행하고 `passed_ok = "6 passed" in pytest_proc.stdout`를 단언함.
  - 두 파일을 함께 실행하면 **22 passed**(Care 6 + Model 16)가 출력되므로, 학생이 본문 명령대로 `tests/test_model_api.py`를 추가하면 `assert passed_ok`가 즉시 `AssertionError`로 실패함.
- **최소 수정안**
  - Cell 34와 HTML `L634-649`에서 `tests/test_model_api.py`를 실제로 함께 실행하고 `"22 passed"`(또는 Care 6건 / Model 16건 개별 실행)로 문구·단언을 일치시키며, `10-08:456`의 `6 passed`도 갱신.

### [P1] `model_api.py` 로컬 기동 명령 누락 및 운영 입력·헬스체크 방어 부족
- **위치**
  - `apps/unit-09/model_api.py:4` (로컬 실행 예시)
  - `apps/unit-09/model_api.py:141,156-158,196-204` (타임아웃 파싱·요청 ID·헬스체크)
  - `deploy/unit-10/Dockerfile:23-24` (`HEALTHCHECK`가 `/health` HTTP 200만 확인)
- **문제**
  1. **로컬 기동 누락(`L4`)**: `model_api.py`는 `.env`를 직접 로드하지 않는데, docstring 명령(`uv run uvicorn model_api:app --app-dir apps/unit-09 --port 8010`)에 `--env-file .env`가 빠져 있어 루트 `.env`만 작성한 초보자가 `503 auth_not_configured`를 만남(`.env.example:33`에는 포함됨).
  2. **타임아웃 환경 변수 크래시(`L141`)**: `float(os.getenv("MODEL_API_TIMEOUT_SECONDS", ...))`가 빈 문자열 `""`이나 오타 시 `ValueError`(HTTP `500`), `0` 이하/`nan` 시 비정상 타임아웃을 유발함.
  3. **공백 키 오판 & 헬스체크(`L198-203`)**: `bool(os.getenv("OPENAI_API_KEY", ""))`에 `.strip()`이 없어 공백 문자열도 `true`로 표시됨. 또한 `auth_configured=False` 또는 `model_key_configured=False`여도 `/health`가 HTTP `200` + `"status": "ok"`를 돌려주어 Docker `HEALTHCHECK`가 `healthy`로 오판함.
  4. **`X-Request-Id` 미검증 반사(`L156-158`)**: 호출자가 보낸 임의 길이/문자(제어문자 포함) `X-Request-Id`를 그대로 응답 헤더와 JSON에 반사함.
- **최소 수정안**
  - `L4`에 `--env-file .env` 추가, `L141` 양수 유한 `float` 파서 + 기본값 폴백, `L157` ASCII 64자 이내 화이트리스트 검증(불일치 시 새 UUID 발급), `L198` `os.getenv("OPENAI_API_KEY", "").strip()` 적용.

### [P1] Unit 10-05 보안 그룹 감사기 `8010` 누락 및 `0.0.0.0/0` vs 사설 서버 간 호출 지침 충돌
- **위치**
  - `web/post-mid/unit-10/05-aws-iam-security-group-and-billing-alarm.html:27,235,268,294`
  - `notebooks/unit-10/05_aws_iam_security_group_and_billing_alarm.ipynb` Cell 10 (`FORBIDDEN_PUBLIC_PORTS = {5432, 15432, 6379, 8000}`)
  - `web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html:47-56`
  - `docs/slides-spec/post-mid/unit-10/05-aws-iam-security-group-and-billing-alarm.json` slide 5
- **문제**
  1. `10-05:27`에서 `"8010은 호스트 내부에서만 쓰고"`라고 안내하지만, `audit_security_group`의 `FORBIDDEN_PUBLIC_PORTS`에 `8010`이 빠져 있어 `8010`을 `/16`·`/24` 등으로 인바운드 허용해도 `CRITICAL`로 잡히지 않음.
  2. `10-05:235,268`은 `80/443 ← 0.0.0.0/0`을 정상 공개 기준으로 교육하는 반면, `10-06:47`은 상대 백엔드 호출용 `"사설 DNS와 443 경로"`를 안내함. 풀스택반 협업용 모델 API EC2에 `10-05` 표대로 `0.0.0.0/0`을 열면 불필요하게 전 세계에 노출됨.
  3. `10-06:49-56` Nginx 설정은 `/health`와 `/api/ask`만 중계해 `/docs`·`/openapi.json`을 외부에서 차단(적절한 보안 강화)하나, 이 의도가 본문에 없어 초보자가 EC2에서 `/docs` 404를 설정 오류로 오해할 수 있음.
- **최소 수정안**
  - `FORBIDDEN_PUBLIC_PORTS`에 `8010` 추가(`10-05` HTML·양쪽 노트북).
  - `10-05` 표 아래에 "공개 웹 앱(443: `0.0.0.0/0`) vs 백엔드 전용 모델 API(443: 호출 서버 SG/고정 CIDR만 허용)" 구분 1문장 추가.
  - `10-06:49` Nginx 주석에 `/docs` 비공개 의도와 `proxy_set_header X-Request-Id $http_x_request_id;` 명시.

### [P1] CI에서 `compose.model.yml` 및 빌드 이미지 내 `model_api:app` 부팅 경로 미검증
- **위치**
  - `.github/workflows/care-agent-ci.yml:40-53,85-91`
  - `deploy/unit-10/ci-cd-workflow.yml:40-53`
  - `deploy/unit-10/Dockerfile:26` (기본 `CMD`가 `care_agent_api:app`)
- **문제**
  - CI는 호스트 `uv` 환경에서 `pytest tests/test_model_api.py`를 돌린 뒤 `Dockerfile`만 빌드하고 종료함.
  - 정작 `deploy/unit-10/compose.model.yml` 문법·변수 검증이나, 빌드된 이미지에서 `model_api:app`이 실제로 임포트·기동(`CMD` 오버라이드 경로)되는지 확인하는 단계가 없음.
  - 또한 `deploy-production` 잡은 `10-08:41,145`에서 플레이스홀더(`echo`)임을 명시했으나 `10-08:132` 인라인 주석(`# ⑩ 잡 2: 배포`)과 잡 이름이 초보자에게 실제 자동 배포로 오인될 여지가 남아 있음.
- **최소 수정안**
  - 두 워크플로에 `MODEL_API_TOKEN=ci-dummy OPENAI_API_KEY=ci-dummy docker compose -f deploy/unit-10/compose.model.yml config --quiet` 및 `docker run --rm --entrypoint uv care-agent-api:${{ github.sha }} run --no-sync python -c "import sys; sys.path.insert(0, 'apps/unit-09'); import model_api"` 수준의 경량 검증 1스텝 추가.
  - `10-08:132` 주석을 `# ⑩ 잡 2: 배포 후보 승인(현재 echo 확인)`으로 보완.

### [P2] 보조 도구(`doctor.py`) 및 교재·노트북 소규모 구문 불일치
- **위치 및 내용**
  1. `scripts/doctor.py:62`: 포트 `8010` 설명이 `"Appendix Hardened Care API"`로 남아 있음(`README.md:214`, `web/post-mid/reading-guide.html:134`는 모델 API 겸용으로 갱신 완료).
  2. `web/post-mid/unit-08/index.html:85`: 본문에 `"웹 서비스(Unit 09~11)"` 구표기 잔존(같은 파일 상단 표는 `69~72일 Unit 11 → 73~78일 Unit 09`로 정상 갱신됨).
  3. `web/post-mid/unit-08/04-dml-parameter-binding-and-sql-injection.html:462`: `"로그인 쿠키에서 직접 확인한 user_id"` 표기가 Unit 09의 헤더/Bearer 토큰 인증 설명과 어긋남.
  4. `notebooks/unit-10/08_github_actions_cicd_and_deploy_gate.ipynb` Cell 32 (`notebooks-student` 동일): `unit10_assets` 8종 최종 점검 목록에 `deploy/unit-10/compose.model.yml`과 `tests/test_model_api.py` 누락.
  5. `web/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html:52,274,510` 및 `docs/slides-spec/post-mid/unit-10/04`: Care HITL 설명에 `"승인 카드"` 용어 잔존(UI 구현 의무는 아니나 `"승인 대기 상태/요청"`으로 순화 시 혼선 방지).
- **최소 수정안**: 각 위치 문구·리스트 1~2줄 동기화.

---

## 3. 영역별 종합 점검 요약

| 점검 영역 | 판정 | 핵심 확인 결과 |
|---|---|---|
| FastAPI 모델 API (`model_api.py` · `test_model_api.py`) | **수정 필요 (P0)** | 계약(401/422/502/503/504, 요청 크기·토큰 검증, OpenAPI) 설계는 간결하고 오프라인 테스트 16건 통과. 단 `gpt-6-luna`에 `reasoning_effort="none"` 누락·무로그 502·`--env-file` 미표기·타임아웃/헤더 입력 방어 보강 필요 |
| Docker · Compose (`Dockerfile` · `compose.model.yml`) | **수정 필요 (P0)** | 비루트·`127.0.0.1:8010:8000` 바인딩·키 미내장 설계 양호. 단 `-f deploy/unit-10/compose.model.yml` 실행 시 루트 `.env` 미탐색과 `deploy/unit-10/.env.example`의 `MODEL_API_TOKEN` 누락으로 초보자 즉시 실패 |
| AWS · Nginx · 보안 (`10-05` · `10-06`) | **보완 필요 (P1)** | `10-05` 감사기에 `8010` 누락, 공개 웹(`0.0.0.0/0`) vs 백엔드 전용 모델 API SG 기준 구분 필요, `10-06` Nginx `/docs` 비공개 의도 명시 권장 |
| pytest · GitHub Actions (`10-07` · `10-08` · CI YAML) | **보완 필요 (P1)** | `10-07` 본문(`test_model_api.py` 포함) vs 실행 셀(`6 passed` 단언) 불일치, CI에서 `compose.model.yml`·이미지 내 `model_api:app` 검증 누락 |
| Unit 08 · 11 · 10 일정·시수·HTML↔슬라이드 정합성 | **양호 (P2 3건)** | `docs/post-mid-reorganization.md` 기준 Unit 08(24h), Unit 11(로컬 32h + 운영 10h, 11-05b 부록 D 0h), Unit 10(46h + 11-06~08 10h = 56h) HTML↔슬라이드 원본 시수·수업일 100% 일치 |
| 정규 UI 의무 잔존 및 별책(`practice-book`) 연결 | **양호** | 정규 Unit 08·10·11 및 별책 Unit 09 S11(`check_acceptance.py:422-465`)에서 UI 구현 의무 제거 확인(`console.js/html`은 제공 도구 명시). 단, 별책 Unit 10은 3컨테이너(`db`+`api`+`proxy`) 시나리오이므로 본책 단독 모델 API(`compose.model.yml`)와 범위 차이 한 줄 안내 권장 |
