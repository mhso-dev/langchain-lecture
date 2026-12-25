# findings-F — Unit 13·14·15 학습자 체감 난이도 워크스루

관점: 파이썬 기초만 아는 LLM 초심자가 순서대로 따라간다고 가정. 읽기 전용 감사이며 저장소 파일은 수정하지 않았다.

표기 규칙
- `HTML L숫자` = 저장소 원본 HTML의 줄 번호(grep -n으로 확인).
- `덤프 L숫자` = `/tmp/textbook-audit/scratch/txt/` 텍스트 덤프의 줄 번호(원본 HTML 줄 번호와 다름).
- `셀 [n]` = 노트북의 0부터 세는 셀 인덱스. 본문 안의 "셀 7" 같은 표기는 교재가 붙인 번호라서 따로 구분해 적었다.
- 웹 경로는 모두 `/Users/mhso/working/lecture/langchain-lecture/web/post-mid/` 아래, 노트북은 `/Users/mhso/working/lecture/langchain-lecture/notebooks-student/`(학생본)·`notebooks/`(완성본) 아래.

---

## 0. 읽은 범위와 미확인 범위

### Unit 13
| 구분 | 읽은 것 | 방식 |
|---|---|---|
| 웹 | `unit-13/index.html`, `01-pgvector-migration-and-chroma-comparison.html`, `03-fastapi-async-lifespan-and-pydantic-contracts.html`, `05-session-auth-and-thread-ownership-guard.html`, `07-api-contract-handoff.html`, `mp13-sales-text2sql-and-fastapi-sse-console.html` | 전문 정독 |
| 웹 | `04-sse-streaming-and-hitl-resume-endpoints.html` | 앞 140줄(덤프)만 |
| 학생본 | `unit-13/01_pgvector_migration_and_chroma_comparison.ipynb`, `mp13_sales_text2sql_and_fastapi_sse_console.ipynb` | 전문 정독 |
| 학생본 대 완성본 | 03, 05, 07, mp13 | 덤프 diff로 TODO 구간 전부 대조 |

미확인: 웹 02, 03a, 04 후반, 04b, 06 / 학생본 02, 03a, 04, 04b, 06.

### Unit 14
| 구분 | 읽은 것 | 방식 |
|---|---|---|
| 웹 | `unit-14/index.html`, `01-linux-process-port-and-env-basics.html`, `02-dockerfile-layer-caching-and-api-image.html`, `07-pytest-api-and-agent-smoke-suite.html`, `11-github-actions-cicd-and-deploy-gate.html` | 전문 정독 |
| 학생본 대 완성본 | 01, 02, 07, 11 | 덤프 diff로 TODO 구간 전부 대조 |
| 부분 확인 | 웹 03~06의 docker 명령 등장 위치, 학생본 04·09·10의 TODO 문구 | grep만 (판정 근거로는 보조로만 사용) |

미확인: 웹 03, 04, 05, 06, 08, 09, 10 본문. 미니 프로젝트 절은 unit-14 폴더에 없다(파일 목록 확인).

### Unit 15
| 구분 | 읽은 것 | 방식 |
|---|---|---|
| 웹 | `unit-15/index.html`, `01-vibe-coding-overview-and-paradigm.html`, `12-daypilot-react-frontend-and-browser-e2e.html`, `ui-06-web-dom-events-and-state-rendering.html` | 전문 정독 |
| 웹 | `03-agents-md-and-context-hygiene.html`(덤프 L56~125), `06-agentic-tdd-and-anti-tampering.html`(덤프 L1~230), `11-daypilot-fullstack-backend-and-agent.html`(덤프 L1~150, 목차, L451~517), `ui-08-hitl-approval-card-and-end-to-end-ui.html`(덤프 L1~60, L172~200, L780~800 + 전체 목차), `ui-09-frontend-scope-and-project-boilerplate-guide.html`(앞 약 230줄 + 나머지 목차·끝부분) | 부분 정독 |
| 웹 | 02~10의 실습(lab) 콜아웃 | grep으로 콜아웃만 |
| 학생본 대 완성본 | `ui_06`, `ui_08`, `ui_09` | 덤프 diff로 TODO 구간 전부 대조 |

미확인: 웹 02, 04, 05, 07, 08, 09, 10 본문, `ui-07` 웹과 학생본. 웹 슬라이드(`web/slides/`)와 `web/post-mid/reading-guide.html`, `web/roadmap.html`은 열지 않았다.

---

## 1. Unit 13 — 영속화와 FastAPI

### 체감 난이도
| 항목 | 점수 | 근거 요약 |
|---|---|---|
| 개념·코드 읽기 부담 | 6~7 | pgvector, FastAPI, ASGI, lifespan, Pydantic, 세션 인증, SSE가 한 단원에 연달아 처음 나온다 |
| TODO 수행 부담 | 3 | 힌트가 정답 표현 그 자체인 빈칸 채우기 |
| MP-13 | 2 | 헤더 딕셔너리 한 줄, 인자 두 개, 비교식 하나 |

읽어야 할 코드는 어려운데 손으로 치는 것은 쉬워서, 셀은 다 통과하지만 혼자서는 서버를 못 만드는 상태로 단원이 끝날 위험이 크다.

### A. 설명과 과제의 간격 / TODO 부담
- 학생본 01(4개): TODO 1 `chroma_col.query`(셀 [18], 힌트가 인자까지 제시), TODO 2 SQL `WHERE`+`ASC`(셀 [20], 힌트가 넣을 줄 그대로), TODO 3 `AND o.user_id = %s`(셀 [26]), TODO 4 같은 조회 반복(셀 [32]). 사실상 옮겨 적기다.
- 학생본 03(4개): TODO 2(셀 [8])만 예외적으로 `client.get("/health")` 자리 3곳을 POST 호출로 바꿔야 해서 정확한 코드 없이 세 번 호출을 구성해야 한다. 이 단원에서 유일하게 생각이 필요한 TODO다.
- 학생본 05(4개): 힌트가 정답식이다. 예: "False 자리에 `record["owner"] != requester_id`".
- 학생본 07(4개, 8시간 배정): 전부 한 줄. 예: 힌트 `spec = client.get("/openapi.json").json()`.
- 본문과 백지 훈련의 간격이 크다. `05-session-auth-and-thread-ownership-guard.html` HTML L484는 "`require_user` 의존성을 작성하세요"라고 요구하지만, `Depends`는 Unit 13 본문 절 어디에도 없고 `index.html` HTML L115의 미리보기 코드(`Depends(require_user_session)`)에만 나온다. 05 본문은 완성된 서버에 요청을 보내 401·403을 관찰하기만 하고 가드 구현은 보여 주지 않는다.

### B. 비계 수준
- `data-tip`은 읽은 절 01·03·05·07에서 모두 0개(stats.tsv), index만 3개.
- 01: 셀마다 설명이 한 문장이고 `.output-note`가 0개다. 실수 경고는 콜아웃이 아니라 본문 안 인라인 문장이다(HTML L65, L116 "자주 하는 실수").
- 03: `.output-note` 0개. 셀 6(`async with traced_lifespan`, `ASGITransport`, `asyncio.gather`) 뒤에 해설이 없다.
- 05: `.output-note`는 11개지만 대부분 출력 한 줄을 다시 말하는 수준이다.
- 판정(추가 확인 2): "적절한 철거"가 아니라 "빠진 것"에 가깝다. 철거라면 과제가 어려워지면서 설명이 줄어야 하는데, 여기서는 제공 코드가 더 어려워지는 시점에 줄 단위 해설이 사라지고 과제는 오히려 쉬워졌다. 01의 primer(책상 서랍 카드 색인함)와 HNSW/IVFFlat 설명처럼 도입부 비유는 여전히 좋다.

### C. 인지 부하 / 환경 의존성
- 좋은 안내: `index.html` HTML L248 "폴더 번호는 강의 번호와 다르니 적힌 경로를 그대로 쓰세요. Docker 사용법은 Unit 14에서 정식으로 배웁니다. 지금은 `docker compose -f deploy/unit-10/docker-compose.yml up -d db` …". Docker 첫 요구 지점에 "지금은 한 줄만"이라고 선을 그어 준다.
- FastAPI 첫 등장(03)은 워밍업(hello 앱, 200/422)과 연결 콜아웃(HTML L122 "방금 워밍업에서 본 것 → …")이 있어 진입은 부드럽다.
- 그러나 학생은 Unit 13에서 실제 uvicorn 서버를 한 번도 띄우지 않는다(읽은 절 기준). 03 HTML L30 "ASGITransport로 포트 없이 요청하고…"처럼 전부 프로세스 안 호출이다. 서버라는 것을 만졌다는 감각이 생기지 않는다.
- 03은 `X-User-Id` 헤더를 05에서 설명하기 전에 먼저 쓴다(HTML L310). `load_course_app("unit-09", "model_api.py")`(HTML L132, L139)는 내부를 열어 보지 않는 블랙박스다.
- 05 웹 출력에 날것의 오류 추적이 그대로 실려 있다. HTML L265, L295 "Task exception was never retrieved … RuntimeError: Event loop is closed". 약 60줄이고 해설이 없으며, HTML L266·268·270에 집필자 로컬 경로(`/Users/…/.venv/lib/python3.12/`)가 노출된다. 초심자는 자기 실행이 실패했다고 오해하기 쉽다. 이 파일은 CLAUDE.md가 "백엔드·운영 표준" 모범으로 지정한 절이다.
- 05는 PostgreSQL이 필요한데 절 안에 준비 안내 블록이 없다(읽은 범위 기준).
- 과거 번호가 섞여 있다: 폴더 `apps/unit-09`, `deploy/unit-10`. index가 한 번 경고하지만 절마다 다시 만난다.

### D. 단원 경계 (추가 확인 5)
- Unit 12 → 13: `unit-12/index.html` HTML L211 "72일차 MP-14 뒤에는 Unit 13 영속화와 FastAPI로 이동합니다" 한 줄이 전부다. Unit 13 index는 Unit 07/08의 HITL과 Unit 11의 PostgreSQL로 이어 붙이고 Unit 12(평가·최적화)에서 무엇을 가져오는지는 말하지 않는다.
- 미니 프로젝트 번호가 순서와 어긋난다. Unit 12의 미니 프로젝트가 MP-14(72일차)이고 Unit 13이 MP-13(78일차)이다.

### E. 미니 프로젝트 MP-13
- `mp13-sales-text2sql-and-fastapi-sse-console.html` HTML L19 배지 "정규 8시간". TODO 3개: `headers = {"X-User-Id": "student-1"}`(HTML L79 지시문이 키와 값을 그대로 말하고 L83에 정답 코드가 보인다), `headers=headers, json=body`, `event["type"] == "token"`.
- 파일 이름은 "sales text2sql and fastapi sse console"인데 학생이 하는 일은 헤더 한 줄과 인자 전달이다. 이름이 주는 기대와 실제 과제의 차이가 크다.
- 구조(해 볼 일 / 확인 / 힌트 접기)와 미완성 가드(학생본 셀 [6]이 상태 200 확인)는 잘 되어 있다.

### 본문 정합성 문제(난이도에 직접 영향)
- `07-api-contract-handoff.html`: 코드 헤더 HTML L235 "기준 서버 vs 깨진 문서 비교 (셀 7)", 해설 HTML L253 "…`security`를 지운 깨진 변경을 즉시 찾아냅니다"인데, 코드 주석 HTML L236은 "OpenAPI 문서 변이(deepcopy) 없이 … 직접 읽습니다"이고 실제 출력은 "문제 없음"뿐이다. 해설이 코드가 하지 않은 일을 설명한다.
- `index.html` HTML L197은 07강에서 "받는 쪽 호출 코드와 제한된 재시도"를 다룬다고 약속하지만 07 본문(셀 9개)에는 httpx 호출 코드도 재시도 코드도 없다.
- 03의 연결 문구는 검증 셀이 모두 ASGITransport 방식이라고 하나 실제 셀 다수는 `TestClient`를 쓴다.

### F. 잘 된 점
- index의 pitfall, 치트시트, 단골 에러 Top 3.
- 03의 워밍업 2셀 → 본론 확장 구성, WSGI/ASGI primer(HTML L60~63).
- 모든 학생본에 미완성 실행 가드가 있다.

---

## 2. Unit 14 — 배포·테스트·CI

### 체감 난이도
| 항목 | 점수 | 근거 요약 |
|---|---|---|
| 개념 부담 | 6 | 리눅스 권한, Docker 레이어, Compose, AWS, pytest, GitHub Actions |
| TODO 수행 부담 | 3~4 | 01만 4 정도, 나머지는 정답이 주석에 있다 |
| 07(pytest) 읽기 부담 | 7 | 비동기 6건 동시 `/resume`, lifespan, fixture가 설명 한 줄로 제공된다 |

### A. TODO 부담
- 01(5개): 마스킹 함수 본문, `os.chmod` 한 줄, `socket.create_connection` with 블록, `check_tcp_port` 호출 2번, 백지 훈련(chmod + `S_IMODE`). 이 단원에서 가장 "직접 만드는" 과제다.
- 02(5개): 리스트 컴프리헨션, if/else, 함수 호출 등 전부 파이썬 문법 과제다. Docker 기술을 묻지 않는다.
- 07(4개, HTML L19 배지 "8시간"): `run_pytest("test_smoke_basics.py")` 호출(힌트에 정답), 기대값 `010-0000-5432` → `010-****-5432` 수정, `await cli.get(TH_ALICE, headers=BOB/ALICE)` 2줄(힌트에 정답), `run_pytest` 재호출. 학생은 테스트 함수를 하나도 직접 쓰지 않는다. pytest를 가르치는 절인데 `def test_…`를 써 보는 경험이 없다.
- 11(4개, HTML L19 배지 "8시간"): 정답이 바로 옆 주석에 있다. HTML L86 `workflow_doc.get("on") or workflow_doc.get(True) or {}`, "여기에 ("push", "refs/heads/main", 0, 1) 튜플을 추가하세요" 등.
- grep으로만 본 04·09·10도 같은 형태다(예: 10 "여기에 `bad_dup[1]["hitl_atomic"] = 0.0` 한 줄을 작성하세요"). 본문 미확인.

### B. 비계 수준 (추가 확인 2)
- `data-tip`: 01~11 전 절 0개, index 3개(stats.tsv). pitfall 콜아웃: 01~06은 0개, 07~11은 각 1개.
- 01은 예외적으로 비계가 탄탄하다. HTML L45 "비전공자를 위한 30초 진입 5줄 미니 사전 (파이썬 비유 ↔ 오늘 배울 리눅스·컨테이너 핵심 어휘 5개)", 절마다 비유와 실수 문장, 단계 애니메이션.
- 07은 반대다. 테스트 파일을 `textwrap.dedent` 문자열로 써서(HTML L104, L142) subprocess로 돌린다. 문자열 안의 코드라 편집기 도움도 없고 줄 단위 툴팁도 없다. fixture, `monkeypatch.setenv`(HTML L37), `@pytest.mark.asyncio`는 한 줄 설명뿐이고, `asyncio.gather` 6건 동시 `/resume`, `mod.lifespan`, `store._task`를 만지는 정리 코드는 설명 없이 주어진다.
- 웹 07에는 노트북에 있는 일부 마크다운(학생본 셀 [5] 설명)이 빠져 있다.
- 판정: 01은 비계가 유지됐고 02~11은 줄 단위 비계가 실제로 없다. 과제가 쉬워진 것으로 상쇄했을 뿐 "스스로 읽을 수 있게 됐으니 뗐다"고 볼 근거가 본문에 없다.

### C. 환경 의존성 (추가 확인 1)
- 읽은 절(01, 02, 07, 11)에서 학생이 노트북 밖 도구를 실제로 실행하는 지점이 없다.
  - 01: 셸 명령 대신 파이썬 `os.chmod`, `subprocess`, `socket`으로 대체.
  - 02: `docker build`를 실행하지 않는다. `deploy/unit-10/Dockerfile`을 파이썬으로 읽고 해시로 캐시를 흉내 낸다. HTML L140이 "파이썬 실험의 시간(초)은 … 가정값이며, 실제 빌드 속도는 터미널의 `docker build`에서 직접 확인할 수 있습니다"라고 정직하게 밝힌 점은 좋다.
  - 11: `.github/workflows/care-agent-ci.yml`을 PyYAML로 읽는다. 푸시해서 Actions가 도는 화면을 보는 단계가 없다.
  - `unit-14/index.html` HTML L100이 "과금 걱정 없이 설정 파일을 코드로 검사하고 시뮬레이션하는 방식"이라고 설계 의도를 밝힌다.
- 03~06은 grep 기준으로 docker 명령이 문자열·표로만 나온다(예: `06-aws-ec2-deploy-reverse-proxy-and-runbook.html` HTML L342 `"docker exec care-pgvector-db pg_dump …"`). 본문은 미확인이라 실제 실행 실습이 있는지는 단정하지 않는다.
- 결과: 과금·환경 사고 위험은 낮지만, 배포 단원을 마치고도 이미지를 한 번도 빌드하지 않았을 수 있다. 최종 프로젝트에서 처음으로 진짜 Docker·CI 오류를 만난다.

### D. 단원 경계 (추가 확인 5)
- `11-github-actions-cicd-and-deploy-gate.html`은 셀 8 뒤에 HTML L262 "다음 수업 · Unit 15 Part 2 …" 링크 한 줄로 끝난다. 링크 대상은 `../unit-15/05-…`다. 단원 정리도, Unit 15로 넘어가는 이유 설명도 없다. 학습 목표 블록도 없다(읽은 범위 기준).
- Unit 15 Part 1(01~04)은 43일차에 이미 배웠고 14 → 15 연결은 Part 2의 05로 간다. 이 구조는 index를 읽어야 알 수 있다.

### E. 미니 프로젝트
- unit-14 폴더에 mp 절이 없다(파일 목록). 단원을 통합하는 과제가 없다.

### F. 잘 된 점
- index의 primer(밀키트), 3대 사고 pitfall, 치트시트, 폴더 번호 경고.
- 01의 미니 사전과 절별 비유.
- 02의 "가정값" 명시.
- 07의 결과(`[200, 409×5]`, `6 passed`)가 실제 출력과 맞게 제시된다.

---

## 3. Unit 15 — 바이브 코딩과 DayPilot

### 체감 난이도
| 항목 | 점수 | 근거 요약 |
|---|---|---|
| 01~04(Part 1, 43일차) | 6 | 읽기 중심, 전문 용어 밀도 높음 |
| 05~12(Part 2, 86~87일차) | 8 | 16시간에 약 20만 자, 노트북 없음, 완성된 저장소를 상대로 무엇을 하는지 모호 |
| ui-06 | 4 | 파이썬 비유 중심, TODO 전부 파이썬 |
| ui-08 | 7 | 셀 60개, 비동기 클라이언트 + DB + 상태 모형. 다만 TODO는 2~5 수준 |
| ui-09 | 5 | TODO 1·4는 조건 분기를 직접 써야 한다 |

### A·(추가 확인 3) 01~12절에서 학생이 하는 일
- `index.html` HTML L20 "(노트북 없음)". 01~12는 12개 절 합계 약 278,000자(stats.tsv: Part 1 01~04 약 78,000자/8시간, Part 2 05~12 약 200,000자/16시간)다. Part 2는 시간당 약 12,500자를 읽으면서 실습까지 해야 한다.
- 절마다 실습(lab) 콜아웃은 있다. 내용은 대체로 가볍다: 01 완료 조건 한 줄 추가 후 비교, 02 사례 하나 고르기, 03 AGENTS.md 커밋과 `check_rag_spec.py`, 04 팀 자가 점검, 05 의존성 위반 설명, 07 필드 이름 바꾸고 `check_api_types.py`, 08 긴 `python -c` 한 줄 MCP 도구, 09 JSON을 `pre_tool_guard.py`에 흘려 넣기, 10 서브에이전트로 변이 테스트. (02~10은 콜아웃만 grep으로 확인, 본문 미확인.)
- 06: HTML L264 "배포본은 구현이 끝나 도메인 테스트 10건이 통과합니다. 아래 RED 실패는 별도 연습 사본에서 스텁으로 시연한 결과입니다." 학생은 RED를 재현할 수 없고, 실습은 HTML L770 "…어떤 테스트 케이스가 즉시 실패하는지 머릿속으로 시뮬레이션해 보세요"다. TDD 절인데 빨간불을 직접 못 본다.
- 11: `apps/daypilot/`은 완성본으로 배포된다(AGENTS.md, backend, frontend, specs, tools 존재 확인). 그런데 본문은 HTML L35 "…`planner_agent.py`를 단계별로 구현하고 자동 검증해 봅시다"라고 쓴다. 시작 상태(스타터)가 없어서 학생이 구현하는 것인지 읽는 것인지 불분명하다. 실제 실습은 uvicorn 실행 + HTML L804 `curl -N -X POST …/api/agent/briefing/stream`이다.
- 11의 "정본 발췌" 코드는 psycopg `sql.SQL().format(sql.Identifier)`, `conn.transaction()`, `Jsonb` 등 앞 단원에서 본 적 없는 수준이다(덤프 기준).
- 결론: 01~12는 "유료 코딩 에이전트를 옆에 켜 놓고 지시문을 넣어 보며 읽는" 설계다. 에이전트가 없는 학생에게는 읽기만 하는 분량이 거의 전부다.

### C. 환경 의존성 (추가 확인 1)
- 코딩 에이전트: `index.html` HTML L78 "1. 이미 사용 중인 에이전트 1개 선택 & 구독 로그인 …", L102, L309. 이미 구독 중이라고 전제하고 버전·로그인 확인 명령만 준다. 설치와 구독이 없는 학생을 위한 경로가 index에 없다(읽은 범위 기준). 과금 경계 pitfall은 좋다.
- Node: `12-daypilot-react-frontend-and-browser-e2e.html` HTML L30 "Node.js와 npm을 먼저 준비하세요." 한 문장이 Node 첫 등장 안내의 전부다. 대신 두 가지 경로와 단골 막힘(CORS, vite not found, `scripts/doctor.py --stage unit12`) 안내가 있어 설치 이후는 잘 받쳐 준다.
- DB 컨테이너 이름이 다르다. 11 HTML L57~58은 `hk-toss-pgvector`, Unit 14-06 HTML L342는 `care-pgvector-db`. `docker ps`로 찾는 학생이 헷갈린다.
- 용어: `index.html` HTML L163 "백엔드·통신·표준 용어 (Unit 11~13 학습 예정)", L164 "(Unit 14 후반 학습 예정)". Part 1을 43일차에 배우므로 401/403/409, RLS 같은 말을 용어집 한 줄로만 알고 읽어야 한다. 01은 HTML L518 TOCTOU 등 보안 용어가 많다. 용어집을 미리 둔 것 자체는 좋은 장치다.

### ui-06~09의 가파르기 (추가 확인 3)
- 위치: `index.html` HTML L374 "…킥오프 시수에 포함되지 않습니다. LLM반의 정규 제출물은 API와 호출 검증 기록입니다." ui-08·09 머리말도 같은 문장을 반복한다(ui-09 HTML L25). 안 해도 되는 실습임이 분명하다.
- ui-06: 예상보다 완만하다. JS ↔ 파이썬 미니 사전과 대조표, JS를 파이썬 정규식으로 읽기, 진짜 브라우저 단계는 `apps/unit-09/static/lab06.html` 열기(HTML L26)와 F12 콘솔 10분. TODO 5개 전부 파이썬이고 학생은 JS를 쓰지 않는다. 흠: TODO 1이 "위 4절 설명 참고", TODO 4가 "7절 본문 참고"라고 하는데 웹 절 번호와 맞지 않는다.
- ui-08: 가장 가파르다.
  - 좋은 점: 2절 "먼저 진짜로 해 보기"가 이 범위에서 처음으로 실제 uvicorn + 브라우저 + Streamlit을 띄우게 한다. HTML L99 `uv run uvicorn care_agent_api_lite:app --app-dir apps/unit-09 --port 8000` "(DB 없이도 같은 규약으로 동작)". DB 없는 경량 서버를 준 것이 좋다. 4절의 JS 함수 ↔ 파이썬 함수 1:1 대응표(JS 줄 번호 포함)도 좋다.
  - 부담: 학생본 60개 셀. TODO 1은 `page_path = "/"`(가드 문구가 정답을 말한다), TODO 2·3은 힌트가 정답, TODO 4는 if 블록 3줄을 직접 구성(힌트는 한 줄만), TODO 5는 메서드 3개 + 409 분기를 백지로 작성. TODO 2~4가 안 되면 뒤 시나리오 셀이 전부 "[안내] 앞선 TODO…"만 출력하도록 가드가 잘 짜여 있다.
  - 포트 불일치: 2절은 8000번(HTML L99), 끝의 실습 미션은 8009번(HTML L949).
  - 머리말 "실습 범위 안내" 한 문단에 403 유지, 409 재조회, `Object.freeze` 얕은 동결, 엄격 모드 TypeError가 한꺼번에 나온다(덤프 L7). 첫 화면부터 부하가 크다.
- ui-09: 화면 코딩이 아니라 프로젝트 시간 배분과 재사용 안내다. TODO 1(비율 계산과 PASS/WARN 판정)은 식이 주석에 있고, TODO 4(세 갈래 분기)와 TODO 5(감사 함수 2개 백지)는 직접 써야 한다. TODO 3은 "UI-06 셀 8의 html.escape 패턴 참고"로 앞 실습을 가리킨다(선택 실습끼리 의존).
- ui-07: 미확인.

### 과정 마지막 단원으로서의 마무리 (추가 확인 4)
- 번호상 마지막 절인 12는 pitfall "DayPilot을 함께 수정할 때 지킬 세 가지 약속"(HTML L248)과 백지 훈련으로 끝난다. HTML L219 "최종 프로젝트에서 화면과 사용자용 백엔드는 풀스택반이 담당합니다. LLM반은 모델 API를 배포하고 OpenAPI 명세…"로 역할은 분명히 한다.
- 과정 전체를 돌아보는 정리(무엇을 배웠고 프로젝트에서 어느 단원을 다시 펼치면 되는지)는 12, ui-09, 14-11 어디에도 없다. ui-09의 끝은 코드 출력이다(덤프 끝).
- ui-09 4절 "3대 시그니처 도메인 트랙 설계 가이드"와 248시간 배분 진단이 프로젝트 안내 역할을 일부 하지만, 정규 시수 밖 선택 자료다.
- `web/` 본문에서 "수료/과정을 마치며/전체 과정 정리" 류 문구를 grep했을 때 post-mid 본문 절에서는 걸리지 않았다. `web/roadmap.html`, `web/post-mid/reading-guide.html`은 열지 않았으므로 과정 수준 마무리 페이지가 거기 있는지는 미확인.

### F. 잘 된 점
- 01~12는 비계가 다시 풍부하다(절당 data-tip 4~23개, primer 1~8개, stats.tsv). 13·14와 대비된다.
- 12의 TSX ↔ 파이썬/Streamlit 대조표.
- index의 과금 경계 pitfall, 용어집.
- ui-06의 파이썬 비유 접근, ui-08의 "먼저 진짜로 해 보기"와 경량 서버, ui-08·09 학생본의 연쇄 가드.
- ui-09의 출력 해설이 수치를 정확히 짚는다(예: "248시간의 15%는 37.2시간이므로 37시간(14.9%)은 PASS").

### 난이도 범위 밖이지만 발견한 것(참고)
- `03-agents-md-and-context-hygiene.html` HTML L157~158, L172가 `soft_check`, `soft_check_report`(및 `assert`)를 쓴다. 저장소 지침의 "Unit 02~15 assert/soft_check 0건"과 충돌해 보인다.
- 11 HTML L835 "`ScriptedChatModel` 기반 $0 결정론적 테스트", L91·L407 `DAYPILOT_AGENT_MODE=deterministic`. 지침의 모의 모델 금지와 충돌해 보인다.
- 06의 한 `data-tip` 값에 백틱과 `>` 문자가 들어 있다(덤프에서 확인). 실제 화면에서 깨지는지는 미확인.
- 12의 그림 번호가 "12-0A", "12-6", "15-11", "15-12a"로 섞여 있다.

---

## 4. 포기 위험 상위 5곳

| 순위 | 위치 | 왜 막히나 | 근거 |
|---|---|---|---|
| 1 | Unit 15 Part 2(05~12), 86~87일차 | 16시간에 약 20만 자, 노트북 없음, 유료 코딩 에이전트와 Node 전제, 완성된 저장소에 "구현하라"는 지시 | `unit-15/index.html` L20, L78 / `11-…` L35 / `12-…` L30 / `06-…` L264, L770 |
| 2 | `unit-13/05-session-auth-and-thread-ownership-guard.html` | 웹 출력에 해설 없는 오류 추적 약 60줄, 가드 구현은 안 보여 주고 백지 훈련은 `require_user` 의존성 작성을 요구 | HTML L265, L295, L266, L484 |
| 3 | `unit-14/07-pytest-api-and-agent-smoke-suite.html` | 문자열 안에 든 테스트 코드, 비동기·fixture 설명 한 줄, 학생은 테스트를 한 번도 쓰지 않음 | HTML L104, L142, L37 / 학생본 TODO 4개 |
| 4 | Unit 13·14 전반 | 제공 코드는 어려운데 줄 단위 해설이 없고 TODO는 옮겨 적기. 통과는 하지만 못 만드는 상태 | data-tip 0개(stats.tsv), 13-07·14-11 TODO 문구, MP-13 L79·L83 |
| 5 | Unit 14 → 최종 프로젝트 | Docker 빌드, Actions 실행, 실제 서버 기동을 읽은 범위에서 한 번도 하지 않음 | `unit-14/02-…` L140, `index.html` L100, 11 본문 |

1번은 "양과 전제 조건" 때문에, 2·3번은 "갑자기 어려운 화면" 때문에, 4·5번은 그 순간에는 안 막히지만 프로젝트에서 뒤늦게 막히는 유형이다.

---

## 5. 개선 방향 (수정안은 제안일 뿐, 이번 감사에서 고친 것은 없음)

1. 13-05 웹 출력의 오류 추적을 걷어내거나, 남긴다면 "정리 단계에서 나는 무해한 경고"라는 해설을 붙이고 로컬 경로를 지운다. 완성본 노트북 출력에도 같은 내용이 있는지 함께 확인이 필요하다(노트북 쪽은 미확인).
2. 13-05에 가드 구현을 15줄 안팎으로 한 번 보여 준다(`Depends`, `HTTPException(401/403)`). 그래야 백지 훈련이 본문 범위 안으로 들어온다.
3. 13-07의 셀 7 해설과 코드를 맞춘다(깨진 문서를 실제로 만들어 비교하거나, 해설을 "문제 없음 확인"으로 고친다). index가 약속한 호출 코드와 제한된 재시도를 07에 넣거나 약속 문구를 뺀다.
4. 13·14의 TODO를 한 단계씩 올린다. 절마다 TODO 하나는 정답 표현 없이 "무엇을 만족해야 하는지"만 주고, 14-07에는 학생이 `def test_…`를 하나 직접 쓰는 TODO를 넣는다. MP-13은 질문을 하나 더 직접 보내거나 실패 응답(401)을 스스로 만들어 보게 한다.
5. 13·14의 핵심 셀(13-03 셀 6, 14-07 비동기 셀)에 줄 단위 `data-tip`과 출력 해설을 복원한다. 14-01의 미니 사전 형식을 07·11에도 쓴다.
6. Unit 14에 "진짜로 한 번" 실습을 절마다 선택 콜아웃으로 넣는다(`docker build` 두 번 돌려 캐시 확인, 개인 저장소에 푸시해 Actions 한 번 보기). ui-08 2절의 형식을 그대로 쓰면 된다. Unit 13에도 uvicorn을 실제로 띄워 브라우저로 `/docs`를 여는 5분 실습을 넣는다.
7. Unit 15 index에 코딩 에이전트가 없는 학생의 경로(설치·구독 안내 또는 강사 화면을 보며 따라가는 읽기 경로)를 넣고, 절마다 "꼭 읽을 부분/훑을 부분" 표시를 둔다. 12의 Node 준비에 버전 확인 명령과 설치 링크를 넣는다.
8. DayPilot에 스타터 상태(브랜치나 연습 사본 만드는 명령)를 제공해 06의 RED와 11의 구현을 학생이 직접 재현하게 한다. 아니면 11의 문구를 "구현을 읽고 검증한다"로 바꾼다.
9. 14-11 끝에 단원 정리와 Unit 15 Part 2로 가는 이유를 두세 문단 넣고, 15-12 끝(또는 별도 쪽)에 과정 전체 회고와 "프로젝트에서 막히면 다시 펼칠 단원" 표를 둔다.
10. 이름·번호 정리: 컨테이너 이름(`hk-toss-pgvector` 대 `care-pgvector-db`), ui-08 포트(8000 대 8009), ui-06 TODO의 절 번호, MP-13/MP-14 순서.
