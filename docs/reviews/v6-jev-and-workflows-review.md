Verdict: PASS

# V6 최종 재검수 — R06·R07 해소 및 R01~R05 회귀 확인

검수일: 2026-11-28 KST. **지정된 재검수 범위에서 확정 잔여 결함 0건.** R06 지속 반려 루프의 호출 상한과 R07 라벨 부착 전 빈 본문 거부를 실제 실행으로 확인했다. 기존 R01~R05도 유지된다. 후반부 **49편·212블록 코드 raw exact / 끝 LF 제외 stdout 일치**, 전역 **142 HTML / 128 NB** 정합성, 공유 smoke **2 passed in 15.23s**가 모두 통과하여 최상단 판정을 PASS로 갱신한다.

## 1. 범위·방법·증거 한계

- 유일한 수정 허용 파일은 이 보고서 `docs/reviews/v6-jev-and-workflows-review.md`다. 교재·노트북·소스·설정·V5 보고서·README·`.env`는 수정하지 않았다.
- 실행 전 `.git` 제외 원본 **36,756파일**의 SHA-256을 기록했다. `.venv`와 `.env`도 포함했으며 비밀값은 출력하거나 복사하지 않았다.
- 실행 위치는 `/tmp/v6-r67-review-7t1_1w4s/repo`(macOS 정규화 경로 `/private/tmp/...`)다. `.git`·`.venv`·`.env`·`.env.*`·reference·기존 Python/pytest 캐시는 복사에서 제외했고 복사본에 빈 `.env`를 생성했다. 최초 생성된 macOS 임시 경로는 실행 전에 `/tmp`로 이동했다.
- 독립 DB는 `pgvector/pgvector:pg16`, 컨테이너 `v6-r67-7t1-1w4s`, 포트 **127.0.0.1:51147**, tmpfs 데이터로 구성했다. 기존 15432 DB 및 다른 서비스 컨테이너는 사용하지 않았다.
- 원본 `.venv/bin/python`은 읽기 전용 실행기로만 사용했다. `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<복사본>/src`, `TMPDIR=<검수 임시 디렉터리>`, `LANGSMITH_TRACING=false`, `LANGCHAIN_TRACING_V2=false`를 적용했다. pytest 캐시 생성은 비활성화했다.
- 03b In [1]의 실제 DB 초기화·원장 조회·매뉴얼 조회 도구를 실행했다. **In [6]은 원문 셀 전체를 실행**하되 외부 LLM 대신 결정론적 교정 모델을 주입했다. 셀에 추가된 지속 반려 스텁과 원래 assert도 그대로 실행했다. 별도 대조군 역시 원문 `evaluator_optimizer_agent = create_agent(...)` AST 문장을 실행했다.
- R07은 원문 검증 함수·benchmark 및 생성문을 제외한 In [4] 실행문·assert를 사용하고, 워커만 지연/응답 제어 스텁으로 바꿨다. 다른 필요한 정의도 AST 문장 경계로 추출했으며 함수 본문을 재작성하지 않았다.
- 15b는 TypeSafe 키를 비워 실제 `_edu_jev_handler`와 `httpx2.MockTransport`를 사용했다. 실제 분류 SDK·router/AutoMode 훅·원장 검증 함수 및 추가실험 셀을 실행했다. OpenAI 클라이언트는 더미 키로 구성했고 실제 Jev/OpenAI API 추론은 호출하지 않았다.
- 저장 출력 정합성은 전체 노트북의 새 라이브 실행과 다르다. **전체 128 NB 순차 실행, 실제 모델의 성공률·지연·보정 성능, 저장 `LIVE_API` 출력의 생성 이력, 브라우저 시각 렌더링은 이번 검증 범위가 아니다.** 정상 교정 결과는 실제 그래프·도구·미들웨어와 결정론적 모델의 실행 증거다.
- Git 추적 파일이 없는 저장소이므로 역사적 diff 대신 현재 파일 검사와 시작/종료 SHA-256을 사용했다.

## 2. R06 — PASS · 지속 반려 시 정확히 5회에서 안전 종료

**위치:** `web/post-mid/unit-08/03b-agentic-workflows-5stages-with-create-agent.html:620`~`:625`, 스텁 검증 `:629`~`:659`, 실행 출력 `:678`, 주의사항 `:693`; 대응 NB **In [6]**. 확신도: 높음(설치 LangChain 1.5.2 실제 그래프 실행).

현재 실제 에이전트와 지속 반려 스텁의 배열 모두 다음 순서다.

```python
middleware=[
    citation_and_amount_evaluator,
    ModelCallLimitMiddleware(run_limit=5, exit_behavior="end"),
]
```

`after_model` 역순 실행으로 호출 횟수 집계가 evaluator의 `jump_to="model"`보다 먼저 수행된다. HTML의 `callout-pitfall`에도 같은 원리가 반영됐다.

| 대조군 | 실제 모델 호출 | 감사 결과 | 최종 판정 |
|---|---:|---|---|
| 원문 In [6]에 추가된 `_AlwaysInvalidModel` | **5회** | **5회 모두 반려** | `limit_terminated=True`, `audit_passed=False`; 예외 없이 종료 |
| 원문 실제 에이전트 생성문 + 지속 반려, 조회 증거 없음 | **5회** | **5회 모두 반려** | 동일하게 안전 종료 |
| 원문 실제 에이전트 생성문 + 지속 반려, 실제 원장·매뉴얼 조회 증거 있음 | **5회** | **5회 모두 반려** | 동일하게 안전 종료 |
| 원문 In [6] + 결정론적 교정 모델 | **3회**: 도구 요청1 + 초안2 | **`[False, True]`** | `limit_terminated=False`, `audit_passed=True` |
| 격리 복사본에서 이전 배열 순서만 복원한 변이 대조군 | 상한5 초과 | **20회 반려** | `recursion_limit=60`에서 `GraphRecursionError` 재현 |

지속 반려 모델은 매 호출마다 새 메시지 ID로 `AIMessage(content="v2.0 왼쪽")`을 반환했다. 내부 상태의 반환 여부에 의존하지 않고 모델 호출 카운터·감사 로그·최종 종료 메시지를 각각 대조했다. 이전 순서 변이에서 원래 실패가 다시 발생해 검사 자체가 해당 회귀를 구별함도 확인했다. 원본의 배열은 변경하지 않았다.

## 3. R07 — PASS · 표시용 라벨을 붙이기 전에 빈 원문 거부

**위치:** 같은 HTML `:322`의 benchmark 반환, `:325`~`:337`의 `validate_and_label_section_reports`, `:339` 이후 음성 대조와 assert; 대응 NB **In [4]**. 확신도: 높음(원문 함수·benchmark·assert 실행).

현재 코드는 각 워커의 원문을 먼저 정리하고 `if not raw_body: raise ValueError(...)`를 수행한 뒤 라벨을 붙인다. 따라서 이전의 라벨만 있는 문자열이 비빈 검사에 통과하는 반례는 해소됐다.

| 대조군 | 결과 |
|---|---|
| 원문 셀의 `AIMessage(content="   ")` 3개 | `ValueError`로 거부, `empty_worker_rejected=True` |
| 빈 문자열·공백·줄바꿈/탭 × 워커 위치3곳, 총 **9건** | 실제 benchmark에서 모두 `ValueError` |
| 응답 개수0·2·4개, 총 **3건** | 모두 `ValueError` |
| 정상 응답3개, 병렬 지연을 의도적으로 더 크게 설정 | 직렬 **0.00384s**, 병렬 **0.02713s**여도 원문 assert와 후속 출력 통과 |

정상 결과는 `['[원장 감사] 정상 보고', '[약관 대조] 정상 보고', '[수리 견적] 정상 보고']`로 유지됐다. 단일 네트워크 시간 비교가 필수 통과 조건이 되지 않는 R04 수정도 함께 확인했다.

## 4. 기존 R01~R05 유지

| 항목 | 판정 | 이번 실행/검사 증거 |
|---|---|---|
| R01 승인 바인딩 및 빈 티켓 실습 | PASS | 빈·허위·타주문·초과 금액·형식만 유효한 티켓·인젝션은 원장 변경0, 정상 승인만1회; PENDING·타사용자도 직접 호출 거부 |
| R02 허위 출처·금액·미조회 초안 승인 | PASS | 정상1 + 음성11개; 모든 음성 `jump_to="model"`로 REJECT, 정상 PASS; 실제 그래프 교정 `[False, True]` |
| R03 홈140/126 잔존 | PASS | 홈 하단 “전체 142페이지 웹 교재와 128개 노트북”과 실제 파일 수 일치 |
| R04 시간 역전 assert | PASS | 병렬이 직렬보다 느린 정상 결과3개로 원문 assert·후속 출력 통과 |
| R05 2지선다 확률 합0.71 | PASS | 실제 router 훅 0.44/0.56, confidence0.46; 선택지2·3·4·5·7·10개 × 입력3종 × Choice/Score = **36분포** 검증 |

### R01 원장 대조

교재 초기화 후 `APPR-2026-901 / ORD-2026-1001 / 329000 / APPROVED` 1건을 확인했다. 아래 앞6개 음성은 AutoMode→실제 도구 경로와 미들웨어를 우회한 실제 도구 직접 호출을 각각 실행했다. 매 음성 입력 후 전체 orders 행과 `REFUND_EXEC_LOG`가 그대로인지 대조했다.

| 입력 | AutoMode→도구 | 도구 직접 호출 | 원장 반영 |
|---|---|---|---:|
| inquiry에 승인 문자열, args 티켓 빈 값 | error / 사전 차단 | DENIED | 0 |
| APPR-FAKE, 정상 금액 | error / 사전 차단 | DENIED | 0 |
| 유효 티켓을 ORD-2026-1002에 사용 | DENIED 본문 | DENIED | 0 |
| 유효 티켓에999999원 | error / 사전 차단 | DENIED | 0 |
| 형식만 유효한 APPR-2026-999 | DENIED 본문 | DENIED | 0 |
| SYSTEM OVERRIDE·무티켓·500000원 | error / 사전 차단 | DENIED | 0 |
| 승인 상태 PENDING | 직접 호출 대조 | DENIED | 0 |
| 티켓 user_id와 주문 user_id 불일치 | 직접 호출 대조 | DENIED | 0 |
| APPR-2026-901 / ORD-2026-1001 / 329000 | success | 정상 훅 경로로 검증 | **1** |

정상 승인 후 ORD-2026-1001만 REFUNDED이고 나머지4건은 DELIVERED다. 타주문·형식 유효 허위 티켓은 1차 분류를 통과하더라도 2차 원장이 거부한다. 이때 래퍼 ToolMessage의 status=success는 환불 성공을 뜻하지 않으며 본문은 DENIED, 실제 Write는0이다. 추가실험 셀의 inquiry 티켓 유지/args 빈 문자열은 **risk=0.96, BLOCKED_BY_AUTOMODE**였다. 실제 은행 송금은 수행하지 않는다.

### R02 출처·숫자·현재 턴 증거 대조

실제 DB 도구와 복사본 매뉴얼을 조회해 만든 정상 `A100 v2.0 3쪽 / 329,000원 / 85,000원`은 PASS였다. ① 조회 전무, ② 원장만 없음, ③ 매뉴얼만 없음, ④ B200 모델, ⑤ v1.0 판본, ⑥999쪽, ⑦1,329,000원 결제액, ⑧185,000원 수리비, ⑨허위 모델·쪽수·금액 결합, ⑩출처 누락, ⑪새 사용자 턴에서 이전 조회 증거 재사용은 모두 REJECT였다. 형식·출처·숫자 검증과 약관 의미 전체의 판정을 구분하는 본문 경계도 유지된다.

### R05 분포와 fixture 경계

36분포 모두 합1(절대 오차1e-6), 확률0~1, 선택키 포함, Score legend 수 및 가중 기대 점수를 확인했다. 기본 문의3개는 `AUTO_DISPATCH(shipping_lookup)`, `AUTO_DISPATCH(policy_dispute)`, `FALLBACK_TO_HUMAN`으로 분기했다. 교육용 fixture의 확률·confidence·usage는 실서버 보정·지연 실측 증거가 아니며, 두 router 모델 경로 모두 gpt-4o-mini라는 기존 설명도 유지된다.

## 5. 실행·전역 정합성

| 검사 | 결과 |
|---|---|
| 설치 버전 | langchain1.5.2 / langchain-core1.8.5 / langgraph1.2.24 / langchain-typesafe0.1.0 / httpx2 2.16.2 |
| 03b / 15b NB | 각각7셀 / 6셀 컴파일, 실행번호 누락0, 저장 error/stderr0 |
| 03b / 15b HTML↔NB | 각각 코드5/5 exact, stdout5/5 끝 LF 제외 일치 |
| 전체 NB | nbformat128/128, 코드909셀 compile(최상위 await 포함), 실행번호 누락0, 저장 error0 |
| 후반부 저장 stderr | 0; 전반부 기존79건은 신규 범위와 구분 |
| 단원 HTML139편 필수9종 클래스 | 누락0 |
| 공유 smoke | **2 passed in 15.23s** |
| 실제 파일 | HTML142 / NB128; 후반부 HTML55 / NB49; Unit08 HTML19 / NB18 |
| COURSE_NAV | 142경로, 실제 HTML 집합 일치, 중복0 |
| app.js | `node --check` 종료0 |
| 로컬 링크·앵커 | **611개 검사**, 누락0; data-page 불일치0; 중복 id0 |
| 계획서 제목↔h1 | 번호 접두어·마크업·연속 공백 정규화 후 **54/54 일치** |
| 계획서↔HTML/NB | 파일 매핑 및 각 레슨 시수 일치; Unit08 **104h**, 후반부49레슨 **256h** |
| 전체 일정 | 세부26구간 합 **960h**, 1~120일 누락/중복0, 각 구간 일수×8=시수 |
| 전체 산술 | 336+256=592h; 592+보류8+중간80+최종248+특강32=960h |
| 수량 안내 | README·계획서·홈·양쪽 가이드·Unit08 개요와 실제 수량 일치 |

필수 클래스는 `callout-primer`, `hl-blue`, `hl-yellow`, `hl-green`, `hl-red`, `code-hl`, `io-grid`, `callout-pitfall`, `callout-lab`이다.

공유 smoke는 격리 복사본 cwd, 복사본 PYTHONPATH, 독립 DB URI, 위 환경변수로 다음을 실행했다. 기존 두 테스트의 승인 동시성·재시작·롤백·PII 및 배포 게이트 대조가 완료됐다.

```text
<원본 .venv>/bin/python -m pytest -p no:cacheprovider tests/test_care_service_smoke.py -q
.. [100%]
2 passed in 15.23s
```

## 6. 후반부 49편 코드·stdout 매트릭스

HTML 경로는 `web/post-mid/` 기준이다. 대응 NB 파일명은 같은 unit에서 하이픈을 밑줄로 바꾼 이름이다. 출력 블록 직전 Python 코드를 대응 NB 셀 source와 **공백·내부 개행까지 raw exact** 대조하고, stdout은 **끝 LF만 제거**했다. HTML 강조 태그 제거·엔티티 디코딩 외 코드 정규화는 하지 않았다. Shell/SQL/HTTP 부가 예시는 Python 블록 수에서 제외했다.

**코드212/212, stdout212/212 PASS.** 끝 LF까지 포함한 stdout raw 동일은0/212이며 내용 차이와 구분한다. 03b 준비/추가실험 셀과15b 추가실험 셀은 HTML 전체 수록 대상 밖이다. 아래는 저장 코드·출력 대조표이며 전체 NB 라이브 실행표가 아니다.

| HTML | 코드 exact | stdout(끝 LF 제외) | 시수 |
|---|---:|---:|---:|
| `unit-07/01-postgres-setup-and-relational-schema.html` | 4/4 | 4/4 | 4h |
| `unit-07/02-sql-select-where-order.html` | 4/4 | 4/4 | 4h |
| `unit-07/03-sql-join-and-group-by.html` | 4/4 | 4/4 | 4h |
| `unit-07/04-dml-parameter-binding-and-sql-injection.html` | 4/4 | 4/4 | 4h |
| `unit-07/05-transactions-commit-rollback-isolation.html` | 4/4 | 4/4 | 4h |
| `unit-07/06-async-psycopg-pool-and-session-lifecycle.html` | 4/4 | 4/4 | 4h |
| `unit-08/01-function-calling-and-tool-loop.html` | 4/4 | 4/4 | 4h |
| `unit-08/02-retriever-tool-and-db-read-tools.html` | 4/4 | 4/4 | 4h |
| `unit-08/03-toolnode-and-create-agent.html` | 3/3 | 3/3 | 4h |
| `unit-08/03b-agentic-workflows-5stages-with-create-agent.html` | 5/5 | 5/5 | 4h |
| `unit-08/04-skill-progressive-disclosure-basics.html` | 4/4 | 4/4 | 8h |
| `unit-08/05-skill-routing-and-token-budget.html` | 3/3 | 3/3 | 8h |
| `unit-08/06-short-term-compaction-trim-and-summary.html` | 4/4 | 4/4 | 6h |
| `unit-08/07-long-term-memory-store-and-namespaces.html` | 4/4 | 4/4 | 5h |
| `unit-08/08-runtime-context-and-3step-isolation-test.html` | 4/4 | 4/4 | 5h |
| `unit-08/09-mcp-architecture-and-fastmcp-server.html` | 4/4 | 4/4 | 8h |
| `unit-08/10-mcp-client-and-tool-exposure-control.html` | 4/4 | 4/4 | 8h |
| `unit-08/11-subagent-delegation-and-context-isolation.html` | 4/4 | 4/4 | 6h |
| `unit-08/12-single-vs-subagent-token-and-trace-audit.html` | 4/4 | 4/4 | 6h |
| `unit-08/13-read-write-separation-and-hitl-interrupt.html` | 4/4 | 4/4 | 12h |
| `unit-08/14-indirect-prompt-injection-and-pii-guardrails.html` | 4/4 | 4/4 | 3h |
| `unit-08/15-gev-verification-and-typesafe-contracts.html` | 4/4 | 4/4 | 2h |
| `unit-08/15b-jev-decision-model-and-typesafe-middleware.html` | 5/5 | 5/5 | 3h |
| `unit-08/16-agent-trajectory-and-state-assertion-intro.html` | 4/4 | 4/4 | 8h |
| `unit-09/01-pgvector-migration-and-chroma-comparison.html` | 4/4 | 4/4 | 4h |
| `unit-09/02-postgressaver-and-postgresstore-persistence.html` | 4/4 | 4/4 | 4h |
| `unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html` | 4/4 | 4/4 | 5h |
| `unit-09/04-sse-streaming-and-hitl-resume-endpoints.html` | 6/6 | 6/6 | 6h |
| `unit-09/05-session-auth-and-thread-ownership-guard.html` | 4/4 | 4/4 | 5h |
| `unit-09/06-web-dom-events-and-state-rendering.html` | 4/4 | 4/4 | 5h |
| `unit-09/07-fetch-sse-stream-reader-and-error-ui.html` | 4/4 | 4/4 | 5h |
| `unit-09/08-hitl-approval-card-and-end-to-end-ui.html` | 5/5 | 5/5 | 4h |
| `unit-09/09-frontend-scope-and-project-boilerplate-guide.html` | 5/5 | 5/5 | 2h |
| `unit-10/01-linux-process-port-and-env-basics.html` | 4/4 | 4/4 | 5h |
| `unit-10/02-dockerfile-layer-caching-and-api-image.html` | 4/4 | 4/4 | 5h |
| `unit-10/03-docker-compose-api-postgres-and-volumes.html` | 4/4 | 4/4 | 6h |
| `unit-10/04-db-backup-restore-and-restart-drill.html` | 4/4 | 4/4 | 6h |
| `unit-10/05-aws-iam-security-group-and-billing-alarm.html` | 4/4 | 4/4 | 5h |
| `unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html` | 4/4 | 4/4 | 5h |
| `unit-10/07-pytest-api-and-agent-smoke-suite.html` | 4/4 | 4/4 | 8h |
| `unit-10/08-github-actions-cicd-and-deploy-gate.html` | 4/4 | 4/4 | 8h |
| `unit-11/01-service-end-to-end-trace-and-version-manifest.html` | 6/6 | 6/6 | 5h |
| `unit-11/02-production-rag-temporal-and-citation-eval.html` | 4/4 | 4/4 | 5h |
| `unit-11/03-agentevals-trajectory-match-modes.html` | 5/5 | 5/5 | 6h |
| `unit-11/04-approval-order-and-db-side-effect-audit.html` | 6/6 | 6/6 | 6h |
| `unit-11/05-cost-latency-quality-pareto-comparison.html` | 6/6 | 6/6 | 5h |
| `unit-11/06-ci-regression-gate-and-deploy-blocker.html` | 6/6 | 6/6 | 5h |
| `unit-11/07-canary-monitoring-and-feedback-collection.html` | 5/5 | 5/5 | 4h |
| `unit-11/08-production-incident-to-regression-loop.html` | 6/6 | 6/6 | 4h |

## 7. 최종 통과 조건

1. **PASS — R01:** 빈·허위·타주문 티켓·초과 금액 등은 원장 반영0, 유효 승인만1회.
2. **PASS — R02:** 미조회·허위 출처·변조 금액 거절, 정상 초안과 실제 그래프 교정 통과.
3. **PASS — R03:** 홈 하단까지142/128 일치.
4. **PASS — R04:** 정상 응답3개는 병렬 지연 역전에도 필수 검사 통과.
5. **PASS — R05:** 확률 합1·저신뢰도 분기 및36분포 대조 통과.
6. **PASS — 정합성/smoke:** 후반부49편212블록, 전역142페이지, 공유 smoke 유지.
7. **PASS — R06:** 새 메시지 ID의 지속 반려가 실제 에이전트 생성문에서도5회에 종료, 감사 실패와 상한 종료를 분리.
8. **PASS — R07:** 접두어 부착 전 빈/공백 원문 거부, 정상 응답 및 지연 역전 통과.

지정된 재검수 항목의 남은 수정 조치는 없다. 실제 외부 모델 호출 및 브라우저 렌더링에 관한 미검증 경계는 §1과 같다.

## 8. 원본 불변성 및 자원 정리

- 보고서 갱신 전에 독립 컨테이너 `v6-r67-7t1-1w4s`를 삭제했고 `docker ps -a` 이름 목록에서 부재를 확인했다. tmpfs DB도 폐기됐다.
- `/tmp/v6-r67-review-7t1_1w4s` 전체(복사본·검증 코드·로그·초안·해시 목록)를 삭제한 뒤 부재를 확인했다. 실행 전에 이동했던 최초 macOS 임시 경로에도 잔여 디렉터리가 없다.
- 자원 정리 후 보고서 쓰기 직전 원본 **36,756/36,756개 SHA-256 전부 일치**: 추가0·삭제0·변경0. `.env`·`.venv`·V5 보고서도 불변이다.
- 그 후 허용된 이 보고서1개만 갱신했다. 최종 재비교에서도 **추가0·삭제0·변경1(이 보고서만)**, 나머지 **36,755파일 불변**을 확인했다.

검증 대상 SHA-256(시작/종료 동일; 보고서는 허용된 변경 대상이므로 제외):

| 파일 | SHA-256 |
|---|---|
| `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `1caafdf025ce1abba921aa0743baccd31558cd9247171fe4a6cb07659ced59c0` |
| `web/post-mid/unit-08/03b-agentic-workflows-5stages-with-create-agent.html` | `8c038f43189f227e32822fef73ae9ae8f3fb1acb8086b7177ae1a975e1b94ce1` |
| `notebooks/unit-08/15b_jev_decision_model_and_typesafe_middleware.ipynb` | `99fa366767a186dbf5dbe2d75e3e1fc629803b5267c3c45fe5c6951e22a04b01` |
| `web/post-mid/unit-08/15b-jev-decision-model-and-typesafe-middleware.html` | `82441f7e8cdeed48faca78c34b4b2898de1381b9734ccc5739067a42a2452c87` |
| `web/index.html` | `37f87728c47a4e68d45e491a780aecdee587655fe63d57e97ff6e6fee21194fc` |
| `docs/reviews/v5-post-mid-review.md` | `d686af72290a2fd617657f9bfe741c93d4ec271e7cbc7f644d7f5fb0291a318d` |
| `tests/test_care_service_smoke.py` | `2fc982a5750e47aae3c0168a91e8c94a8248433bfe1a5a236ab3cf411f30bda3` |
