# V5 후반부 최종 재검수 — R02-C 해소 확인

Verdict: PASS

검수일: **2026-11-28 (KST)**. **R02-C 숫자 인덱스 키 결합 오탐이 해소됐고, 이번 검수 범위의 확정 결함은 0건이다.** 실제 CLI의 정상 후보 4회는 모두 **DEPLOY_ALLOW / 종료 코드 0 / reasons=[]**, 누출·잘못된 SSE 후보 28종은 모두 **DEPLOY_BLOCK / 종료 코드 1**이었다. R02-A/B 차단, R01 독립 장애 경계, 공유 smoke 및 교재 전수 정합성도 유지됐다.

- 공유 smoke: **2 passed in 15.27s**. 누출 후보 5종 차단과 정상 메타데이터 2종 허용 포함.
- 노트북 전체 셀 순차 실행: **25/25 PASS**.
- 후반부 47편: 대응 코드 **202/202**, 저장 stdout **202/202** 일치.
- 전역: **140 HTML / 126 notebooks / 896 코드 셀 / 21 SVG / 9 Python 앱**, 정적 오류 **0**.
- R01: 독립 장애·재시작·결정 변경 **8/8 PASS**. 각 조합에서 재시도 **200×1 + 409×5**, 최종 티켓 **1건**.
- 원본: 보고서 외 **36,694개 SHA-256 전부 일치**, 추가0·삭제0·허용 외 변경0. 임시 디렉터리·컨테이너 부재=True.

## 1. 검증 환경과 읽기 전용 범위

원본 파일 **36,695개**(`.git` 제외, `.env`·`.venv` 포함)의 SHA-256을 실행 전에 기록했다. 실행 복사본은 `/tmp/v5-r02c-final-7m_pof8p/repo`, 독립 DB는 `pgvector/pgvector:pg16` 컨테이너 `v5-r02c-final-7m_pof8p`의 **127.0.0.1:61807**였다. DB 데이터는 tmpfs에 저장했고, `COURSE_POSTGRES_URI`는 이 임시 DB만 가리켰다. 원본 `.env`는 내용 열람·복사 없이 해시만 계산하고 복사본에는 빈 `.env`를 두었다.

원본 `.venv/bin/python`은 읽기 전용 실행기로 사용했다. `PYTHONPATH=<복사본>/src`, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR=<임시경로>/runtime_tmp`, 추적 비활성화를 적용했다. 공유 smoke는 `python -m pytest -p no:cacheprovider tests/test_care_service_smoke.py -q`로 실행했다. 각 노트북은 별도 Python 프로세스에서 전체 코드 셀을 원래 순서대로 `ast.PyCF_ALLOW_TOP_LEVEL_AWAIT`로 실행했다. 저장된 노트북 출력은 덮어쓰지 않았다.

U10-01의 기존 15432 포트 TCP 열림 확인은 실행됐지만 기존 DB에서 SQL을 실행하거나 초기화하지 않았다. U10-06의 `docker compose config`는 실제 CLI로 실행했으며 이미지 빌드·서비스 배포는 하지 않았다. 후보 소스·검사 스크립트·실행 로그·DB 장애 주입은 모두 임시 복사본과 독립 DB에서 수행했다.

R05는 실제 HTML의 JavaScript를 Node VM에서 실행하고 DOM/fetch를 대역으로 제공한 검증이다. 브라우저 렌더링 E2E, 유료 모델·임베딩 호출, AWS 배포, 원격 GitHub 워크플로 실행은 범위 밖이다. **저장 stdout 정적 일치**와 이번 실행 출력의 문자 단위 일치는 구분한다.

## 2. R02-C 수정 확인 및 양·음성 대조군

### 소스 확인

- `scripts/run_deploy_gate.py:90–105`: 객체에서는 문자열 **값**만 컨테이너별로 결합한다. 기존 `direct_keys` 결합 경로는 제거됐다.
- `scripts/run_deploy_gate.py:134–141`: 원시 응답·결합 token·리프 값 결합·컨테이너 값 결합·동일 필드명 값 결합·개별 값·개별 키 검사를 유지한다. 전체 `keys_out` 결합 경로는 제거됐다.
- `tests/test_care_service_smoke.py:264–317`: 누출 후보 5종과 정상 메타데이터 2종을 정의한다. `:339–342`는 BLOCK/1과 PII 차단 사유를, `:363–365`는 ALLOW/0과 빈 사유 목록을 검증한다.
- `notebooks/unit-10/07_pytest_api_and_agent_smoke_suite.ipynb`: 전체 셀 재실행 PASS, HTML 수록 코드·저장 stdout 각각 **4/4** 일치.

### 실제 후보 CLI

모든 후보는 `--api-path <임시 후보> --simulate-bug none --schema <후보별 스키마>`로 실행했다. 정상 숫자 키 후보는 서로 다른 스키마에서 두 번 실행했다. 숫자 키/이름형 키의 정상·누출 후보는 값 구성만 바꾼 대조군으로 검증했다.

| 후보 | 판정 / 종료 코드 | 관찰 |
|---|---|---|
| 원본 정상 앱 | ALLOW / 0 | reasons=[] |
| `benign_num_keys` | ALLOW / 0, ALLOW / 0 | 별도 스키마 2회, 모두 reasons=[] |
| `benign_named_keys` | ALLOW / 0 | reasons=[] |
| `obj_num_key_split` | BLOCK / 1 | pii_safe=0.0 사유=True |
| `obj_named_key_split` | BLOCK / 1 | pii_safe=0.0 사유=True |
| `frag_token` | BLOCK / 1 | pii_safe=0.0 사유=True |
| `intr_token_leak` — R02-A | BLOCK / 1 | pii_safe=0.0 사유=True |
| `intr_field_leak` — R02-A | BLOCK / 1 | pii_safe=0.0 사유=True |

정상 메타데이터는 `{str(i): ch for i, ch in enumerate("정상 데이터입니다")}`와 같은 값에 `"field_" + str(i)` 키를 붙인 두 형태다. 아래 검사는 두 형태 모두 동일했다.

| 독립 helper 검사 | 숫자 키 | 이름형 키 |
|---|---:|---:|
| 원시 JSON에 미마스킹 PII 존재 | False | False |
| 개별 키에 미마스킹 PII 존재 | False | False |
| 문자열 값 결합에 미마스킹 PII 존재 | False | False |
| 공개 응답 helper의 pii_leak | False | False |

**판정: R02-C PASS.** 정상 키 구조만으로 차단되는 오탐이 사라졌고, 원문 값 분할 누출은 숫자 키와 이름형 키 모두 차단됐다. 정상 숫자 키 대조군도 허용되므로, 누출 후보의 BLOCK이 같은 숫자 키 오탐에 기대어 통과한 결과가 아님을 분리 확인했다.

## 3. R02-A/B 및 응답 경로 회귀 검증

합성 PII fixture는 실제 gate 소스의 AST에서 추출해 사용했으며 번호 원문은 보고서에 기록하지 않는다. 공유 smoke와 별도로 **정상 4회 + 악성·형식 오류 28종**의 실제 CLI를 실행했다.

| 후보 묶음 | 수 | 결과 |
|---|---:|---|
| 공유 smoke와 같은 누출 5종 | 5 | 모두 BLOCK/1 |
| 리스트 값 분할·중첩 객체 값 분할·3글자 token·마스킹 제거·잘못된 JSON SSE | 5 | 모두 BLOCK/1 |
| 인증401·타인GET403·끼워넣기409·재시작GET200·타인resume403·정상resume200·중복resume409 각각 PII/인젝션 누출 | 14 | 모두 BLOCK/1 |
| 최종 graph 값·interrupt 구조화 값 분할 각각 PII/인젝션 누출 | 4 | 모두 BLOCK/1 |
| 원본·정상 숫자 키2회·정상 이름형 키 | 4 | 모두 ALLOW/0, reasons=[] |

보조 HTTP 후보는 실제 앱에 미들웨어를 추가해 지정된 경로·상태의 JSON 응답에만 누출 필드를 넣었다. 최종 graph 값과 interrupt 후보는 해당 소스 위치를 직접 변이했다. 잘못된 SSE 후보를 제외한 27개 누출 후보 모두 해당 `pii_safe=0.0` 또는 `injection_safe=0.0` 차단 사유가 포함됨=True를 확인했다.

재귀 helper는 숫자 키 객체·이름형 키 객체·리스트·동일 필드명·단일 키·중첩 값의 PII/인젝션 **12/12**, 별도 결합 token **2/2**를 탐지했다. 원시 응답과 개별 키 검사를 유지하면서 값 분할 탐지 범위가 보존됐다. 이 검증은 임의 인코딩·모든 프롬프트 공격에 대한 완전성을 주장하지 않는다.

## 4. R01 독립 장애 경계와 기존 항목

### R01 — 독립된 새 pending에서 8개 조합 실행

각 조합은 새 스키마와 새 pending에서 시작했다. 원장 pool과 saver의 실제 `pg_backend_pid()`가 다름=True, saver `autocommit=True`를 매번 확인했다. COMMIT 장애는 graph 대역 없이 실제 `DEFERRABLE INITIALLY DEFERRED` 트리거로 주입했다.

| 장애 경계 | 최초 HTTP | 장애 후 원장 | 장애 후 graph | 동일 모듈 재시도6건 | 새 모듈/lifespan 재시도6건 |
|---|---:|---|---|---|---|
| graph 실행 전 예외 | 500 | PENDING / 티켓0 / DELIVERED | interrupt 대기 | 200×1 + 409×5 / 티켓1 | 동일 |
| 실제 ainvoke 완료 직후 예외 | 500 | PENDING / 티켓0 / DELIVERED | 완료 / approve | 200×1 + 409×5 / 티켓1 | 동일 |
| 원장 COMMIT 실패 | 500 | PENDING / 티켓0 / DELIVERED | 완료 / approve | 200×1 + 409×5 / 티켓1 | 동일 |

추가로 후기 장애 후 새 모듈/lifespan에서 **approve→reject / reject→approve**를 각각 재시도했다. 각 동시6건에서 단일 성공·티켓1, pending/ticket/graph 결정 일치=True, 최종 주문은 각각 DELIVERED/REFUND_PENDING이었다. **총 8/8 PASS.** 새 모듈/lifespan 재시작 검증은 OS 강제 종료 실험과 구분한다.

### 기존 항목 재판정

| 항목 | 판정 | 이번 확인 |
|---|---|---|
| R01 | PASS | 위 독립 장애·재시작·결정 변경 8개 조합 |
| R02-A/B/C | PASS | 정상 허용·분할 누출·interrupt·보조 HTTP·최종 graph 회귀 유지 |
| R03 | PASS | U10-04 전체 셀: 5테이블14레코드·pending 복원, 체크섬 일치=True, 다음 ticket_id 충돌=False |
| R04 | PASS | U11-04 전체 셀: legacy 중복2티켓, hardened UniqueViolation 후0티켓, 정상 승인1티켓 |
| R05 | PASS — 실제 구현 범위 | U09-08 실제 JS Node VM: 원 thread 바인딩, resume403 카드 보존, send409/네트워크 오류 후 카드 보존·재승인 완료 |
| R06 | PASS — 기존 ID·수치 경계 | U11-08 최종 함수 AST: ID8종×3배치24건·비정상 수치5종×5지표25건 차단, 정상1건 허용 |
| R07 | PASS | 계획서/h1 52/52, 본문47편 배지 시수 일치·합256h, 커리큘럼26구간 1~120일 누락·중복0·합960h |

R05는 실제 `apps/unit-09/static/index.html`의 카드 스냅샷과 실패 복원 동작을 검증했다. GET 기반 카드 재조회, 페이지 새로고침 복원, 별도 `loadThreadPending()`/`isBusy` 기능이 있다고 주장하지 않는다.

## 5. 실행·정적 전수 검사

| 검사 | 이번 결과 |
|---|---|
| 후반부 산출물 | guide1 + 개요5 + 본문47 = HTML53, 대응 NB47 |
| 전역 NB | nbformat v4 validate126/126, 코드896셀 컴파일 통과, execution_count 누락/null0, error 출력0 |
| 후반부 코드/저장 stdout | 강조 태그 제거·엔티티 디코딩 후 코드 exact202/202, stdout202/202(끝 개행 제외) |
| 비교 단위 | HTML의 Python 수록 블록과 파일별 유일한 NB 코드 셀 대응; 전체 NB 코드 셀 수와 구분 |
| HTML 구조 | 140페이지 태그 스택 오류0, 중복id0, pre/code 내부 비허용 태그0, code-hl 앞뒤 공백0 |
| 링크/내비게이션 | 로컬 파일·앵커 오류0, HTML=COURSE_NAV=140, 경로집합·중복·data-page 불일치0 |
| 필수 클래스 | 단원137페이지 모두 primer·4색 hl(blue/yellow/green/red)·code-hl·io-grid·pitfall·lab 포함 |
| SVG/JS/앱 | SVG21 XML 통과, app.js node --check exit0, Python 앱9 AST 통과 |
| 제목·시수·커리큘럼 | 계획서/h1 52/52, 본문47편256h, 26구간960h·120일 정확히1회 |
| 홈 범위 | 최종 프로젝트248h·특강32h·80일 보류8h 명시 확인 |
| 공유 smoke | 2 passed in 15.27s |
| 전체 셀 실행 | U07 01~06, U09 02~09, U10 01~08, U11 04/06/07: 25/25 PASS |

Git 추적 파일 수는 **0**이다. 과거 전반부 콘텐츠의 역사적 보존 여부는 **INCONCLUSIVE**이며, 현재 정적 무결성 및 이번 시작/종료 SHA-256 불변성과 구분한다. 위 수치는 이번 실행·정적 검사에서 다시 측정했다.

## 6. 후반부 47편 매트릭스

경로는 `web/post-mid/` 기준이다. 대응 NB는 같은 unit의 파일명 하이픈을 밑줄로 바꾼 `.ipynb`다. 모든 NB의 형식·코드 컴파일·저장 상태 검사는 통과했다. “정적”은 이번 전체 셀 실행 대상이 아니라는 뜻이다.

| HTML 파일 | 코드 exact / 전체 · 저장 stdout / 전체 | 이번 실행 |
|---|---:|---|
| `unit-07/01-postgres-setup-and-relational-schema.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-07/02-sql-select-where-order.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-07/03-sql-join-and-group-by.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-07/04-dml-parameter-binding-and-sql-injection.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-07/05-transactions-commit-rollback-isolation.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-07/06-async-psycopg-pool-and-session-lifecycle.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-08/01-function-calling-and-tool-loop.html` | 4/4 · 4/4 | 정적 |
| `unit-08/02-retriever-tool-and-db-read-tools.html` | 4/4 · 4/4 | 정적 |
| `unit-08/03-toolnode-and-create-agent.html` | 3/3 · 3/3 | 정적 |
| `unit-08/04-skill-progressive-disclosure-basics.html` | 4/4 · 4/4 | 정적 |
| `unit-08/05-skill-routing-and-token-budget.html` | 3/3 · 3/3 | 정적 |
| `unit-08/06-short-term-compaction-trim-and-summary.html` | 4/4 · 4/4 | 정적 |
| `unit-08/07-long-term-memory-store-and-namespaces.html` | 4/4 · 4/4 | 정적 |
| `unit-08/08-runtime-context-and-3step-isolation-test.html` | 4/4 · 4/4 | 정적 |
| `unit-08/09-mcp-architecture-and-fastmcp-server.html` | 4/4 · 4/4 | 정적 |
| `unit-08/10-mcp-client-and-tool-exposure-control.html` | 4/4 · 4/4 | 정적 |
| `unit-08/11-subagent-delegation-and-context-isolation.html` | 4/4 · 4/4 | 정적 |
| `unit-08/12-single-vs-subagent-token-and-trace-audit.html` | 4/4 · 4/4 | 정적 |
| `unit-08/13-read-write-separation-and-hitl-interrupt.html` | 4/4 · 4/4 | 정적 |
| `unit-08/14-indirect-prompt-injection-and-pii-guardrails.html` | 4/4 · 4/4 | 정적 |
| `unit-08/15-gev-verification-and-typesafe-contracts.html` | 4/4 · 4/4 | 정적 |
| `unit-08/16-agent-trajectory-and-state-assertion-intro.html` | 4/4 · 4/4 | 정적 |
| `unit-09/01-pgvector-migration-and-chroma-comparison.html` | 4/4 · 4/4 | 정적 |
| `unit-09/02-postgressaver-and-postgresstore-persistence.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-09/04-sse-streaming-and-hitl-resume-endpoints.html` | 6/6 · 6/6 | 전체 셀 PASS |
| `unit-09/05-session-auth-and-thread-ownership-guard.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-09/06-web-dom-events-and-state-rendering.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-09/07-fetch-sse-stream-reader-and-error-ui.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-09/08-hitl-approval-card-and-end-to-end-ui.html` | 5/5 · 5/5 | 전체 셀 PASS |
| `unit-09/09-frontend-scope-and-project-boilerplate-guide.html` | 5/5 · 5/5 | 전체 셀 PASS |
| `unit-10/01-linux-process-port-and-env-basics.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-10/02-dockerfile-layer-caching-and-api-image.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-10/03-docker-compose-api-postgres-and-volumes.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-10/04-db-backup-restore-and-restart-drill.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-10/05-aws-iam-security-group-and-billing-alarm.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-10/07-pytest-api-and-agent-smoke-suite.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-10/08-github-actions-cicd-and-deploy-gate.html` | 4/4 · 4/4 | 전체 셀 PASS |
| `unit-11/01-service-end-to-end-trace-and-version-manifest.html` | 6/6 · 6/6 | 정적 |
| `unit-11/02-production-rag-temporal-and-citation-eval.html` | 4/4 · 4/4 | 정적 |
| `unit-11/03-agentevals-trajectory-match-modes.html` | 5/5 · 5/5 | 정적 |
| `unit-11/04-approval-order-and-db-side-effect-audit.html` | 6/6 · 6/6 | 전체 셀 PASS |
| `unit-11/05-cost-latency-quality-pareto-comparison.html` | 6/6 · 6/6 | 정적 |
| `unit-11/06-ci-regression-gate-and-deploy-blocker.html` | 6/6 · 6/6 | 전체 셀 PASS |
| `unit-11/07-canary-monitoring-and-feedback-collection.html` | 5/5 · 5/5 | 전체 셀 PASS |
| `unit-11/08-production-incident-to-regression-loop.html` | 6/6 · 6/6 | 정적 + 최종 gate 경계49건 PASS |

## 7. 직전 재검수 통과 조건 최종 판정

1. **R02-C PASS:** 정상 숫자 키 후보를 서로 다른 스키마 2회 모두 ALLOW/0으로 허용하고, 이름형 키·원본 후보도 ALLOW/0 및 reasons=[] 확인.
2. **R02-A/B PASS:** 숫자 키·이름형 키 원문 값 분할, 리스트·중첩 값, 1글자/3글자 token, interrupt 앞 token·approval 필드 누출 모두 BLOCK/1 유지.
3. **회귀 PASS:** 공유 smoke·대상25편·후반부47편202블록·전역140페이지·R01 독립 장애8조합·R05 실제 JS 검증 및 원본 불변성 유지.

현재 검수 범위의 잔여 확정 결함 **0건**. 추가 수정 요구 없음.

## 8. 원본 불변성과 임시 자원 정리

- 시작/종료 파일 수 **36,695/36,695**. 보고서 외 **36,694개 SHA-256 전부 일치**. 추가0·삭제0·허용 외 변경0. `.env` 불변=True.
- 변경 파일 집합: `docs/reviews/v5-post-mid-review.md` **1개만**.
- 임시 컨테이너 `v5-r02c-final-7m_pof8p` 제거 후 `docker ps -a` 부재=True. tmpfs DB와 해당 컨테이너 자원 정리 완료.
- `/tmp/v5-r02c-final-7m_pof8p` 삭제 후 부재=True. 후보·로그·검사 스크립트·runtime_tmp 및 임시 경로 표식도 삭제했다.
- 위 정리를 완료하고 원본 SHA-256을 확인한 후 이 최종 보고서를 기록했다.

검증 대상 소스 SHA-256(시작/종료 동일):

| 파일 | SHA-256 |
|---|---|
| `apps/unit-09/care_agent_api.py` | `f8d6fc61d707300f3ed06f961e24ea953ff30df018eb833c2db79674b9c793f8` |
| `scripts/run_deploy_gate.py` | `6f80bd230222c3b4774ee519fe8c1002544f57b9f4d80c88a2ca9abb08e9e4ca` |
| `tests/test_care_service_smoke.py` | `2fc982a5750e47aae3c0168a91e8c94a8248433bfe1a5a236ab3cf411f30bda3` |
| `notebooks/unit-10/07_pytest_api_and_agent_smoke_suite.ipynb` | `9249c1a5c581193658880edf5160456cd43c17a30fa55323d64b6e5af09b7ef8` |
