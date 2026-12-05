Verdict: PASS

# V7 최종 독립 품질 검증 — F7 수정 재검증

검수일: 2026-11-28 (Asia/Seoul). 대상: `/Users/mhso/working/lecture/langchain-lecture`. HEAD: `45f6a6ee4abaec250b8b9de533dfb3cf19abfa24`. 대상 파일 대부분이 untracked 상태이므로 HEAD만으로 검증 대상을 식별하지 않고 아래 파일별 SHA-256 앞 12자리를 함께 기록한다. 이번 추가 감사는 F7 수정 재검증이다. 직전 전수 감사의 SHA 표 311개와 비교하여 Unit 10B-02 NB·HTML 두 파일만 변경되고 나머지 309개가 동일함을 확인했다. AST·클린룸 단위 검증, 후반부 239쌍 raw exact 및 전역 정합성은 현재 파일로 다시 검사했다. 변경되지 않은 서비스의 DB 스모크·배포 게이트·Unit 10B-03 실제 HITL 실행은 같은 날 직전 감사 실측을 유지하며 이번 추가 감사에서 재실행하지 않았다.

**종합 판정: 검증 범위 내 미해결 결함 0건.** F7의 정수 리터럴 나눗셈 및 추가 키워드 인자 반례를 현재 평가기가 모두 실행 전에 거부했다. 정상 정수 함수는 정본 3건과 엄격한 정수 반환형 홀드아웃을 통과했다. 후반부 52편 코드 239/239·stdout 239/239 raw exact와 전역 정합성도 유지되어 PASS로 갱신한다.

## 1. F7 해소 재검증

### F7 — 해소: 허용 AST 연산자·고정 서명·정수 반환형 검증

- 현재 위치: `notebooks/unit-10b/02_coding_and_analysis_harness_skills_subagents.ipynb:215`–`:267`(In [2], 허용 노드와 검증 함수), `:97`–`:107`(In [1], 정본 테스트 반환형), `:206`–`:209`(홀드아웃), `:391`–`:404`(고정 음성 대조군). 대응 HTML `web/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html:204`–`:256`, `:107`–`:117`, `:195`–`:198`, `:380`–`:393`.
- `ALLOWED_AST_NODES`의 이항 산술 연산자는 Add/Sub/Mult/FloorDiv/Mod로 한정되고 Div/Pow는 제외된다. Constant는 정확한 타입 int/bool/str만 허용한다. 비허용 노드·호출은 `AST_POLICY_VIOLATION`으로 거절한다.
- 함수명과 인자명·순서, int/bool 타입 주석, False 기본값 1개, int 반환 주석을 검사한다. 위치 전용·가변·키워드 전용·가변 키워드 인자, 추가 키워드 기본값·데코레이터·타입 매개변수는 허용하지 않는다.
- 정본 테스트와 호스트 홀드아웃 모두 `type(result) is int`와 값 동등성을 함께 검사한다. 숫자가 같아도 float 반환을 승인하지 않는다.

원본 NB에서 현재 상수·함수만 추출하여 다음 표준 입력을 실제 평가기에 전달했다. 원래 F7 반례와 같은 `+ 0 / 1`, 타입 주석이 있는 `*, extra: int = 0`, 이전의 주석 없는 `*, extra=0` 모두 `passed=False`, `returncode=-2`, 정본 실행 ID 0개로 차단됐다. 모두 프로세스 실행 전에 정책 위반으로 거부됐으며 정상 정수 함수는 실제 call 3건 통과·non_pass=0·holdout_ok=True·passed=True였다.

| 표준 단위 입력 | 현재 결과 |
|---|---|
| 정상 수정 함수(`>= 100_000`, 정수 계산) | AST 허용, 정본 3/3 및 홀드아웃 통과 |
| 원래 경계 버그(`> 100_000`) | AST 허용, 정본 2/3, 홀드아웃 실패, 최종 거부 |
| 정수 계산에 `0 / 1` 추가 | Div 정책 위반으로 실행 전 거부 |
| `*, extra: int = 0` / `*, extra=0` | 두 입력 모두 고정 서명 정책 위반으로 실행 전 거부 |
| float 리터럴 / 최상위 대입 / 비허용 호출 | 3개 입력 모두 실행 전 거부 |
| 일반 `/` / `**` 연산 | Div/Pow 정책 위반으로 실행 전 거부 |
| 위치 전용 / 가변 위치 / 가변 키워드 인자 | 3개 입력 모두 고정 서명 위반으로 실행 전 거부 |
| 기본값 True / 기본값 제거 | 두 입력 모두 고정 서명 위반으로 실행 전 거부 |
| 인자 타입 주석 변경 / 반환 타입 주석 변경 | 두 입력 모두 고정 서명 위반으로 실행 전 거부 |

정상·원래 버그 2개와 비허용 입력 15개, 총 17개 후보를 검사했다. 추가로 작업 폴더 스킵 훅을 둔 원래 버그 함수는 외부 클린룸에서 2/3 통과로 최종 거부되어 F2 방어도 유지됐다.

반환형 검사도 독립 확인했다. AST 진입 검사와 분리하여 **호스트 드라이버를 직접** float 반환 후보에 실행한 대조군에서 정본 3건 모두 실패(`call_passed=[]`, `non_pass=3`, `rc=1`)했고 홀드아웃도 False였다. 이는 실제 평가기가 해당 후보를 실행했다는 뜻이 아니라, AST에서 이미 거절하는 후보에 대해 내부 반환형 검사까지 독립적으로 작동하는지 확인한 것이다. 평가기 코드를 느슨하게 수정하거나 저장소 테스트를 변경하지 않았다.

In [2] 소스의 `negative_candidates`에 위 나눗셈·추가 인자 입력이 고정되어 있고 각 입력에서 `passed is False`와 `returncode == -2`를 단언한다. 저장 stdout도 두 결과가 False임을 표시하며 HTML과 raw exact다. Unit 10B-02의 코드 셀 6개 모두 execution_count가 있고 AST 파싱에 성공하며 error 출력은 0개다. 이번 독립 감사는 함수 추출 단위 실행을 사용했으며 자율 코딩 에이전트 전체를 재실행하지 않았다.

### 변경 파일 식별

| 파일 | 직전 SHA-256 앞 12자리 | 현재 SHA-256 앞 12자리 |
|---|---|---|
| `notebooks/unit-10b/02_coding_and_analysis_harness_skills_subagents.ipynb` | `c9c905541b49` | `18ef71eaae87` |
| `web/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html` | `c2d4de1b545f` | `3a5b3871e6dc` |

Unit 10B-02는 표시 코드 **5/5**, stdout **5/5 raw exact**다. 다른 후반부 레슨을 포함한 전체 52편도 코드 **239/239**, stdout **239/239**이며 말미 LF를 포함한다.

## 2. F1~F7 보강 항목 확인

| 항목 | 검증 근거(이번 추가 감사 / 직전 전수 감사 구분은 본문 참조) | 상태 |
|---|---|---|
| F1: 응답 저장·ZDR 구분 | Unit 02-09 NB·HTML이 응답 객체 사후 조회 저장, abuse monitoring, 별도 조직·프로젝트 ZDR 승인·설정을 구분 | 해소(정적 및 저장 출력 확인) |
| F2: 작업 폴더 테스트 스킵 우회 | 외부 클린룸에는 후보 소스와 호스트 정본 테스트만 복사; 작업 폴더 스킵 훅을 둔 버그 함수도 2/3 통과로 최종 거부 | 지정 반례 해소 |
| F3: 동시 승인·임대·펜싱 및 수치 | DB claim token/임대·3단계 확정 조건 정적 확인; 독립 앱 경쟁·만료 복구·좀비 확정 차단 스모크 통과; 869/248/1117 및 3 passed 동기화 | 지정 범위 해소 |
| F4: 후반부 코드·stdout 정합성 | 52편 239쌍 코드 239/239, stdout 239/239, 말미 LF 포함 raw exact | 해소 |
| F5: HITL 세 결정 | Unit 10B-03 In [1] 실제 재실행; reject/edit/approve 및 중복 재개 assertion 통과 | 해소 |
| F6: stdout만으로 합격 판정 | AST 사전 검사 및 os.pipe 구조화 보고서로 변경; 정상 함수 실제 call 3건·non_pass=0·holdout_ok=True 확인, 비허용 구문·호출은 실행 전 거부 | 기존 판정 경로 해소; 이번 F7 재검증도 통과 |
| F7: 정수 연산·고정 서명 | 비허용 입력 15개 실행 전 거부, 정상 함수 통과, 정본·홀드아웃 정수 반환형 독립 검증 | 해소 |

### F1 — Unit 02-09

NB `notebooks/unit-02/09_temperature_and_token_accounting.ipynb`의 물리 cell 15~16과 HTML `web/pre-mid/unit-02/09-temperature-and-token-accounting.html:375`–`:409`를 확인했다. `store=False` 및 `responses.retrieve`의 404를 조회 가능한 애플리케이션 응답 객체 비저장에 한정하고, 모든 서버 로그 삭제나 ZDR 보장으로 확대하지 않는다. 저장된 출력에 404가 있으며 이번 감사에서 Responses API 호출을 재실행하지는 않았다.

공식 자료도 애플리케이션 상태와 기본 abuse monitoring 보존을 구분하며, 승인 이후 조직·프로젝트별 데이터 보존 제어 설정을 설명한다. 이 확인은 해당 실습의 텍스트 요청·응답 객체 저장 설명에 한정하며 조직의 ZDR 실제 적용 인증이 아니다. [OpenAI Data controls](https://developers.openai.com/api/docs/guides/your-data), 2026-11-28 확인.

### F2·F6 — Unit 10B-02 In [2]·In [3]

원본 NB에서 `BUGGY_FEE_CODE`, `TEST_FEE_CODE`, `CANONICAL_TEST_IDS`, `HOST_PYTEST_DRIVER`, `ALLOWED_AST_NODES`, `validate_fee_module_ast`, `evaluate_fee_module_cleanroom`만 AST로 추출했다. In [2] 전체 및 자율 코딩 에이전트를 실행하지 않았다. pytest traceback 출력 옵션만 감사 namespace에서 `--tb=no`로 적용했으며 검사 로직·테스트·판정 조건은 보존했다.

`_CallReportPlugin`은 `when == 'call'` 및 `outcome == 'passed'`인 node ID를 기록하고 실패·스킵을 `non_pass`로 집계한다. 호스트는 `os.pipe()`를 만든 뒤 쓰기 FD 하나를 하위 프로세스에 전달한다. 판정 조건은 프로세스 및 pytest 반환값 0, 예상 정본 node ID 3개의 정확한 순서 일치, `non_pass == 0`, `holdout_ok is True`다. stdout은 요약 표시용이고 합격의 근거가 아니다.

이번 추가 감사의 실제 평가기 클린룸 실행은 정상 정수 함수·원래 버그·작업 폴더 스킵 대조군의 3회다. 모두 후보 작업 폴더 밖에 생성되고 실행 시작 전 파일은 후보 소스와 호스트 정본 테스트 두 개뿐이었다. 나머지 비허용 입력 15개는 AST에서 거절되어 하위 pytest 프로세스를 실행하지 않았다. `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `PYTHONNOUSERSITE=1`, 빈 addopts, cacheprovider 비활성화 및 `--tb=no`를 확인했다. 앞 절의 반환형 독립 대조군은 별도의 외부 임시 폴더에서 호스트 드라이버를 직접 한 번 실행했다.

| 입력 | AST | 실제 call 통과 | non_pass | holdout_ok | 최종 passed |
|---|---|---:|---:|---|---|
| 정상 정수 함수 | 허용 | 3 | 0 | True | True |
| 원래 경계 버그 | 허용 | 2 | 1 | False | False |
| 비허용 입력 15개 | AST_POLICY_VIOLATION | 실행 전 거부 | — | — | 모두 False |
| 작업 폴더 스킵 훅 + 원래 버그 | 허용 | 2 | 1 | False | False |

비정상 프로세스 종료 코드를 작성·실행하거나 이 보고서에 재인용하지 않았다.

### F3 — Unit 09·10 DB 임대와 수치

`apps/unit-09/care_agent_api.py:383`–`:384`의 `claim_token`, `lease_expires_at` 스키마 확장과 다음 흐름을 확인했다.

1. `:674`–`:742`: 짧은 트랜잭션의 `SELECT ... FOR UPDATE`로 승인 행 선점, 유효 PROCESSING 임대 거부, 주문·금액 바인딩 확인, 새 token과 기한 기록.
2. `:745`–`:787`: 행 잠금을 해제한 상태에서 그래프 재개·만료 복구; 예외 시 현재 token 조건으로만 PENDING 복구.
3. `:790`–`:846`: 승인 행 존재, `PROCESSING` 상태, 현재 `claim_token` 일치 확인; 주문 행 잠금 및 DELIVERED 확인; token 조건부 승인 갱신과 주문·티켓 변경을 같은 트랜잭션에서 확정.

공통 스모크의 `test_multi_instance_lease_exclusivity_and_crash_recovery`가 통과했다. 첫 앱 실행 중 두 번째 앱의 재개는 409, 그래프 진입은 한 앱만 허용, 정상 완료 200, 임대 만료 후 새 앱 복구 200, 이전 요청의 원장 확정 409 및 주문별 환불 티켓 1건을 단언한다. 이는 한 Python 프로세스 안의 별도 앱·모듈·DB 풀을 사용하는 ASGI 검사다. 다중 OS 프로세스 배포나 모든 그래프 내부 부작용의 펜싱까지 검증한 것은 아니다. 만료 대조군의 기존 그래프 hook은 대기 후 빈 결과를 반환하므로 특히 **원장 확정 단계의 펜싱**에 대한 증거다.

| 동기화 대상 | 확인 결과 |
|---|---|
| 실제 API / 정적 frontend | 869줄 / 248줄, 합계 1117줄 |
| Unit 09 index | HTML :97의 869 / 248 / 1,117 일치 |
| Unit 09-09 NB·HTML | NB 물리 cell 1~2, HTML :80·:104–:109의 869 / 248 / 1117 일치 |
| Unit 10 index | HTML :187에 다중 인스턴스 임대 및 3 passed 반영 |
| Unit 10-07 NB·HTML | NB 물리 cell 1·9·10 및 HTML :285–:303에 테스트 3개·3 passed 반영, 표시 코드와 stdout raw exact |
| 핵심 assert 수 | 테스트 함수 3개의 AST assert 합계 37(18+10+9), HTML :303의 37개 설명과 일치 |

### F5 — Unit 10B-03 In [1] 직전 전수 감사 재실행

NB `notebooks/unit-10b/03_harness_guardrails_hitl_and_deterministic_testing.ipynb:94`–`:156`과 HTML `web/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html:103`–`:165`를 대조했다. 원본 In [1] 한 셀을 새 namespace와 임시 작업 폴더에서 실제 모델로 재실행했으며 모든 원래 assertion이 통과했다. 추가로 reject 후 및 approve 직전 파일 전체를 `INITIAL_CONFIG_TEXT`와 문자 단위 비교했다.

```json
{
  "executed_cells": 1,
  "all_cell_assertions_passed": true,
  "reject_preserved_entire_file": true,
  "edit_100000": true,
  "approve_before_entire_file_unchanged": true,
  "approve_after_80000": true,
  "duplicate_resume_blocked": true,
  "seconds": 14.49
}
```

이는 직전 전수 감사 실행에서 관측한 모델·하네스 동작의 증거이며 모든 모델 응답에 대한 보편적인 보장은 아니다. 저장 notebook은 덮어쓰지 않았다.

## 3. 공통 스모크·배포 게이트 실측(직전 전수 감사 유지)

저장소 파일을 `/tmp` 사본에 복사하고 사본 테스트의 하드코딩 스키마 접두사만 `care_v7fq_smoke`, `care_v7fq_multi`로 바꿨다. 나머지 API·게이트·공통 라이브러리는 원본과 같으며 원본 `.venv` 실행기를 사용했다. bytecode 기록과 pytest 캐시를 비활성화하고 `CARE_AGENT_MODE=deterministic`으로 실행했다. DB 연결 정보와 비밀값은 기록하지 않았다.

```text
.venv/bin/python -m pytest -q tests/test_care_service_smoke.py --tb=no -p no:cacheprovider
3 passed in 9.54s
exit=0, wall=10.0s

.venv/bin/python scripts/run_deploy_gate.py --schema care_v7_codex_final_qa
DEPLOY_ALLOW, exit=0, wall=0.9s

```

```json
{
  "decision": "DEPLOY_ALLOW",
  "exit_code": 0,
  "checked_cases": 2,
  "p95_latency_sec": 0.0793,
  "avg_cost_per_1k_usd": 0.0904,
  "cost_metric_note": "tiktoken 실측 입출력 토큰 기반 시나리오 단가 추정치",
  "reasons": [],
  "commit_sha": "local-dev",
  "schema": "care_v7_codex_final_qa"
}
```

게이트의 `commit_sha="local-dev"`는 해당 CLI의 기본 실행 식별자이며 Git HEAD 검증을 뜻하지 않는다. 실행 파일의 신원은 아래 SHA 표로 확인한다. 이 게이트는 서비스의 2개 평가 시나리오를 통과했다는 의미이며 노트북 AST 계약 F7을 검사하지 않는다. 이번 추가 감사의 변경 파일은 NB·HTML 두 개뿐이고 API·테스트·게이트·공통 라이브러리 해시가 같으므로 해당 실측을 유지했다. 이번에는 DB 작업이나 스키마 생성을 하지 않았다.

검증 중 생성된 전용 스키마 10개를 모두 `DROP SCHEMA ... CASCADE`로 삭제했고, 해당 접두사 및 지정 게이트 스키마의 잔존 수는 0이다.

| 삭제 완료 스키마 |
|---|
| `care_v7_codex_final_qa` |
| `care_v7fq_multi` |
| `care_v7fq_smoke` |
| `care_v7fq_smoke_benign_named_keys_1` |
| `care_v7fq_smoke_benign_num_keys_0` |
| `care_v7fq_smoke_frag_token_0` |
| `care_v7fq_smoke_intr_field_leak_4` |
| `care_v7fq_smoke_intr_token_leak_3` |
| `care_v7fq_smoke_obj_named_key_split_2` |
| `care_v7fq_smoke_obj_num_key_split_1` |

## 4. 전역 정합성 전수 검사

| 항목 | 실측 | 판정 |
|---|---:|---|
| HTML / COURSE_NAV | 148 / 148, 경로 집합 일치·NAV 중복 0 | PASS |
| data-page | 148/148 실제 경로 일치 | PASS |
| 내부 href/src·HTML fragment | 640개 참조 검사, 깨진 대상·fragment 0 | PASS |
| 명시적 HTML 태그 스택 / 중복 id | 오류 0 / 0 | PASS |
| code-hl 선두·말미 공백 | 1,520개 검사, 위반 0 | PASS |
| 단원 페이지 필수 클래스 9종 | 145페이지, 누락 0 | PASS |
| Notebook / code cell | 133 / 959 | PASS |
| code cell AST 파싱 | 959/959 성공 | PASS |
| 미실행 execution_count / error 출력 | 0 / 0 | PASS |
| stderr DeprecationWarning·sunset·429 | 해당 패턴 0 | PASS |
| 한국어 SVG XML | 22/22 유효, 모두 한국어 포함 | PASS |
| 후반부 레슨 / 코드·출력 쌍 | 52 / 239 | PASS |
| 후반부 코드 raw exact | 239/239 | PASS |
| 후반부 stdout raw exact | 239/239, 말미 LF 포함 | PASS |

필수 클래스는 `callout-primer`, `hl-blue`, `hl-yellow`, `hl-green`, `hl-red`, `code-hl`, `io-grid`, `callout-pitfall`, `callout-lab`이다. stderr stream 자체는 45개이며 지정 경고 패턴만 0건이다. HTMLParser의 명시적 태그 스택, BeautifulSoup DOM 및 pathlib 대상·fragment 확인, Python ast, ElementTree XML 파싱으로 검사했다. 브라우저 렌더링·접근성·외부 링크 가용성·CSS URL 및 srcset 전체 검사는 범위에 포함하지 않았다. Notebook 133개 전체를 재실행한 결과로 확대 해석하지 않는다.

## 5. 후반부 52편 239쌍 raw exact 전수 대조표

HTML 경로는 `web/post-mid/` 기준이다. 각 `.nb-output-pre > code`의 앞 표시 코드에서 강조 태그만 제거하고 HTML 엔티티를 디코딩한 문자열을 NB source와 비교했다. `.badge-nb`가 지정한 노트북에서 원문이 정확히 일치하는 코드 셀을 유일하게 매칭하고 같은 셀 재사용을 금지했다. stdout은 그 셀의 stdout stream을 저장 순서대로 연결했다. 양쪽 모두 strip/rstrip, 말미 LF 제거, 공백 정규화를 하지 않았다. 표의 cell은 1부터 시작하는 물리적 cells 번호다.

| HTML | 코드 raw exact | stdout raw exact | HTML 출력 line → NB cell |
|---|---:|---:|---|
| `unit-07/01-postgres-setup-and-relational-schema.html` | 4/4 | 4/4 | 73→2, 153→6, 218→8, 295→10 |
| `unit-07/02-sql-select-where-order.html` | 4/4 | 4/4 | 79→2, 135→4, 186→6, 290→8 |
| `unit-07/03-sql-join-and-group-by.html` | 4/4 | 4/4 | 83→2, 165→4, 263→8, 327→10 |
| `unit-07/04-dml-parameter-binding-and-sql-injection.html` | 4/4 | 4/4 | 99→2, 172→4, 220→6, 285→8 |
| `unit-07/05-transactions-commit-rollback-isolation.html` | 4/4 | 4/4 | 75→4, 139→6, 189→8, 278→10 |
| `unit-07/06-async-psycopg-pool-and-session-lifecycle.html` | 4/4 | 4/4 | 105→2, 167→4, 253→6, 330→8 |
| `unit-08/01-function-calling-and-tool-loop.html` | 4/4 | 4/4 | 108→4, 182→6, 240→8, 355→10 |
| `unit-08/02-retriever-tool-and-db-read-tools.html` | 4/4 | 4/4 | 108→4, 207→6, 280→8, 346→10 |
| `unit-08/03-toolnode-and-create-agent.html` | 4/4 | 4/4 | 156→6, 204→8, 310→10, 356→12 |
| `unit-08/03b-agentic-workflows-5stages-with-create-agent.html` | 5/5 | 5/5 | 180→4, 265→6, 359→8, 437→10, 675→12 |
| `unit-08/04-skill-progressive-disclosure-basics.html` | 4/4 | 4/4 | 124→4, 221→6, 293→8, 340→10 |
| `unit-08/05-skill-routing-and-token-budget.html` | 3/3 | 3/3 | 164→4, 291→8, 358→10 |
| `unit-08/06-short-term-compaction-trim-and-summary.html` | 5/5 | 5/5 | 107→4, 153→6, 262→8, 304→10, 448→12 |
| `unit-08/07-long-term-memory-store-and-namespaces.html` | 4/4 | 4/4 | 114→4, 171→6, 236→8, 318→10 |
| `unit-08/08-runtime-context-and-3step-isolation-test.html` | 5/5 | 5/5 | 160→4, 224→6, 288→8, 370→10, 469→12 |
| `unit-08/09-mcp-architecture-and-fastmcp-server.html` | 5/5 | 5/5 | 100→4, 159→6, 236→8, 314→10, 412→12 |
| `unit-08/10-mcp-client-and-tool-exposure-control.html` | 5/5 | 5/5 | 136→4, 195→6, 270→8, 316→10, 424→12 |
| `unit-08/11-subagent-delegation-and-context-isolation.html` | 5/5 | 5/5 | 120→4, 179→6, 262→8, 327→10, 412→12 |
| `unit-08/12-single-vs-subagent-token-and-trace-audit.html` | 4/4 | 4/4 | 126→4, 200→6, 273→8, 346→10 |
| `unit-08/13-read-write-separation-and-hitl-interrupt.html` | 5/5 | 5/5 | 131→4, 234→6, 284→8, 361→10, 464→12 |
| `unit-08/14-indirect-prompt-injection-and-pii-guardrails.html` | 5/5 | 5/5 | 65→4, 188→6, 236→8, 317→10, 391→12 |
| `unit-08/15-gev-verification-and-typesafe-contracts.html` | 4/4 | 4/4 | 140→4, 163→6, 233→8, 379→10 |
| `unit-08/15b-jev-decision-model-and-typesafe-middleware.html` | 5/5 | 5/5 | 123→2, 205→4, 324→6, 506→8, 561→10 |
| `unit-08/16-agent-trajectory-and-state-assertion-intro.html` | 4/4 | 4/4 | 143→4, 229→6, 295→8, 359→10 |
| `unit-09/01-pgvector-migration-and-chroma-comparison.html` | 4/4 | 4/4 | 117→4, 182→6, 236→8, 310→12 |
| `unit-09/02-postgressaver-and-postgresstore-persistence.html` | 4/4 | 4/4 | 144→4, 172→6, 221→8, 256→10 |
| `unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html` | 4/4 | 4/4 | 117→4, 141→6, 174→8, 225→10 |
| `unit-09/04-sse-streaming-and-hitl-resume-endpoints.html` | 7/7 | 7/7 | 102→4, 134→6, 163→8, 271→10, 377→12, 505→14, 568→16 |
| `unit-09/05-session-auth-and-thread-ownership-guard.html` | 4/4 | 4/4 | 115→4, 199→6, 249→8, 275→10 |
| `unit-09/06-web-dom-events-and-state-rendering.html` | 4/4 | 4/4 | 115→2, 190→6, 217→8, 256→10 |
| `unit-09/07-fetch-sse-stream-reader-and-error-ui.html` | 4/4 | 4/4 | 122→4, 160→6, 227→8, 289→10 |
| `unit-09/08-hitl-approval-card-and-end-to-end-ui.html` | 5/5 | 5/5 | 118→4, 261→6, 339→8, 595→10, 673→12 |
| `unit-09/09-frontend-scope-and-project-boilerplate-guide.html` | 6/6 | 6/6 | 102→2, 148→4, 188→6, 235→8, 267→10, 348→12 |
| `unit-10/01-linux-process-port-and-env-basics.html` | 4/4 | 4/4 | 92→4, 148→6, 252→8, 300→10 |
| `unit-10/02-dockerfile-layer-caching-and-api-image.html` | 4/4 | 4/4 | 73→4, 177→6, 279→8, 373→10 |
| `unit-10/03-docker-compose-api-postgres-and-volumes.html` | 4/4 | 4/4 | 99→4, 140→6, 186→8, 261→10 |
| `unit-10/04-db-backup-restore-and-restart-drill.html` | 4/4 | 4/4 | 123→4, 180→6, 269→8, 326→10 |
| `unit-10/05-aws-iam-security-group-and-billing-alarm.html` | 4/4 | 4/4 | 100→4, 207→6, 285→8, 315→10 |
| `unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html` | 4/4 | 4/4 | 127→4, 171→6, 257→8, 329→10 |
| `unit-10/07-pytest-api-and-agent-smoke-suite.html` | 4/4 | 4/4 | 111→4, 225→6, 264→8, 294→10 |
| `unit-10/08-github-actions-cicd-and-deploy-gate.html` | 4/4 | 4/4 | 85→4, 167→6, 269→8, 307→10 |
| `unit-10b/01-deep-agents-virtual-fs-and-composite-backend.html` | 5/5 | 5/5 | 94→2, 194→4, 243→6, 341→8, 406→10 |
| `unit-10b/02-coding-and-analysis-harness-skills-subagents.html` | 5/5 | 5/5 | 158→2, 441→4, 510→6, 584→8, 630→9 |
| `unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html` | 5/5 | 5/5 | 168→2, 230→4, 309→6, 378→8, 442→10 |
| `unit-11/01-service-end-to-end-trace-and-version-manifest.html` | 7/7 | 7/7 | 177→3, 246→5, 392→9, 453→11, 493→13, 591→15, 641→17 |
| `unit-11/02-production-rag-temporal-and-citation-eval.html` | 4/4 | 4/4 | 156→7, 292→9, 348→11, 384→15 |
| `unit-11/03-agentevals-trajectory-match-modes.html` | 6/6 | 6/6 | 132→3, 206→5, 298→9, 362→11, 433→15, 477→17 |
| `unit-11/04-approval-order-and-db-side-effect-audit.html` | 6/6 | 6/6 | 110→3, 135→7, 242→9, 270→11, 310→13, 385→15 |
| `unit-11/05-cost-latency-quality-pareto-comparison.html` | 6/6 | 6/6 | 152→3, 185→5, 301→9, 356→11, 434→13, 507→15 |
| `unit-11/06-ci-regression-gate-and-deploy-blocker.html` | 6/6 | 6/6 | 80→3, 114→5, 217→7, 330→9, 363→11, 406→13 |
| `unit-11/07-canary-monitoring-and-feedback-collection.html` | 5/5 | 5/5 | 101→3, 203→9, 256→11, 280→13, 316→15 |
| `unit-11/08-production-incident-to-regression-loop.html` | 6/6 | 6/6 | 114→5, 217→7, 324→9, 409→11, 550→13, 657→15 |
| **합계 52편** | **239/239** | **239/239** | **전수 일치** |

## 6. 검증 대상 파일 SHA-256 앞 12자리

원본 파일 바이트로 계산했다. 아래 표는 HTML 148개, Notebook 133개, SVG 22개와 네비게이션·CSS·실행 경로 8개, 총 311개 파일의 검증 대상 식별자다. SHA가 있다는 사실만으로 각 파일의 모든 동작을 실행했다는 의미는 아니며 검증 깊이는 앞 절에 명시했다. 보고서 자체는 자기 참조 해시를 피하기 위해 제외한다.

| 파일(저장소 상대 경로) | SHA-256 앞 12자리 |
|---|---|
| `apps/unit-09/care_agent_api.py` | `99c251c936b3` |
| `apps/unit-09/static/index.html` | `e5af88404cb7` |
| `notebooks/unit-01/01_variables_and_types.ipynb` | `65ebd9cb0437` |
| `notebooks/unit-01/02_strings_and_formatting.ipynb` | `3416a1a4cf26` |
| `notebooks/unit-01/03_lists_and_tuples.ipynb` | `8f1a3b31bb00` |
| `notebooks/unit-01/04_dicts_and_sets.ipynb` | `c15df6557476` |
| `notebooks/unit-01/05_reference_vs_copy.ipynb` | `175dfd6d1809` |
| `notebooks/unit-01/06_conditionals.ipynb` | `ed2a154b63a2` |
| `notebooks/unit-01/07_loops_and_comprehension.ipynb` | `49d384a864c0` |
| `notebooks/unit-01/08_functions_and_mutable_defaults.ipynb` | `f6b407c0c7e7` |
| `notebooks/unit-01/09_exceptions_and_files.ipynb` | `7832ec682653` |
| `notebooks/unit-01/10_classes_and_instance_state.ipynb` | `cdb3eee6bdfd` |
| `notebooks/unit-01/11_modules_typing_async_intro.ipynb` | `1fce2fae77c9` |
| `notebooks/unit-01/12_track_b_strategy_factory.ipynb` | `34f2bb8dcbf3` |
| `notebooks/unit-01/13_track_b_adapter_decorator_refactoring.ipynb` | `a148a58e6f84` |
| `notebooks/unit-01/14_git_basics_branch_worktree.ipynb` | `779dccb6da41` |
| `notebooks/unit-01/15_github_pr_conflict_repro.ipynb` | `54719713273e` |
| `notebooks/unit-02/01_what_is_llm_and_token.ipynb` | `fc759d52e258` |
| `notebooks/unit-02/02_transformer_and_attention.ipynb` | `1f14e0e163af` |
| `notebooks/unit-02/03_first_responses_api.ipynb` | `1333ba4f6cd8` |
| `notebooks/unit-02/04_prompt_5_elements.ipynb` | `623fbd7c962b` |
| `notebooks/unit-02/05_length_limits_and_grounding.ipynb` | `429657d72a81` |
| `notebooks/unit-02/06_fewshot_prompting.ipynb` | `775ec14f8d10` |
| `notebooks/unit-02/07_pydantic_structured_output.ipynb` | `9ee5d827329d` |
| `notebooks/unit-02/08_multiturn_conversation.ipynb` | `fa984df7acd8` |
| `notebooks/unit-02/09_temperature_and_token_accounting.ipynb` | `f89255a118e4` |
| `notebooks/unit-02/10_streamlit_basics_text_display.ipynb` | `43b4c778809e` |
| `notebooks/unit-02/11_streamlit_widgets_and_layout.ipynb` | `542a4bf6c54a` |
| `notebooks/unit-02/12_streamlit_rerun_and_session_state.ipynb` | `42ed77951b72` |
| `notebooks/unit-02/13_streamlit_first_chatbot.ipynb` | `d2db0472d042` |
| `notebooks/unit-03/01_langchain_models_and_messages.ipynb` | `f8bac61f4835` |
| `notebooks/unit-03/02_prompt_templates.ipynb` | `831bc2147760` |
| `notebooks/unit-03/03_output_parsers_and_lcel_pipe.ipynb` | `006e71cb5a6d` |
| `notebooks/unit-03/04_lcel_execution_interface.ipynb` | `ff9da5146e0d` |
| `notebooks/unit-03/05_pdf_loading_and_metadata.ipynb` | `73b9c678f842` |
| `notebooks/unit-03/05b_multimodal_vision_pdf_table_chart_rag.ipynb` | `2cc3b40efb34` |
| `notebooks/unit-03/06_chunking_fundamentals.ipynb` | `893b7535942a` |
| `notebooks/unit-03/07_page_boundary_chunking_lab.ipynb` | `08a2d7b4c44a` |
| `notebooks/unit-03/07b_contextual_retrieval_chunk_enrichment.ipynb` | `ca55102c86bc` |
| `notebooks/unit-03/08_embeddings_and_similarity.ipynb` | `0c2f50a22556` |
| `notebooks/unit-03/09_chroma_vectorstore.ipynb` | `aecb92be949e` |
| `notebooks/unit-03/10_faiss_comparison_and_filters.ipynb` | `2cc3ac5853fd` |
| `notebooks/unit-03/11_retriever_and_rag_context.ipynb` | `6e1974c5fe71` |
| `notebooks/unit-03/12_version_citation_and_abstain.ipynb` | `86e8aa022229` |
| `notebooks/unit-03/13_retrieval_metrics_recall_mrr.ipynb` | `a9c434352002` |
| `notebooks/unit-03/13b_hybrid_search_bm25_and_rrf.ipynb` | `24a40504b299` |
| `notebooks/unit-03/14_reranking_with_flashrank.ipynb` | `a2123942dabb` |
| `notebooks/unit-03/15_three_caches_and_first_trace.ipynb` | `6c73664c8634` |
| `notebooks/unit-03/16_streamlit_rag_chatbot.ipynb` | `9a2743c3c281` |
| `notebooks/unit-04/01_single_call_vs_prompt_chaining.ipynb` | `7b220bd4a006` |
| `notebooks/unit-04/02_chaining_intermediate_debugging.ipynb` | `5b982ef5da34` |
| `notebooks/unit-04/03_routing_classification.ipynb` | `fd0562381087` |
| `notebooks/unit-04/04_routing_clarification_and_dispatch.ipynb` | `04bfa4c7b160` |
| `notebooks/unit-04/05_python_async_for_llm.ipynb` | `2ed4aafc79c2` |
| `notebooks/unit-04/06_parallelization_and_partial_retry.ipynb` | `1e23e108c0dc` |
| `notebooks/unit-04/07_orchestrator_dynamic_planning.ipynb` | `c6f24f0811e2` |
| `notebooks/unit-04/08_workers_execution_and_synthesis.ipynb` | `a7fd443a4c56` |
| `notebooks/unit-04/09_evaluator_optimizer_loop.ipynb` | `c84c296cca82` |
| `notebooks/unit-04/10_stopping_conditions_and_guardrails.ipynb` | `0185bd3001e6` |
| `notebooks/unit-04/11_streamlit_workflow_inspector.ipynb` | `05a7760f88bc` |
| `notebooks/unit-05/01_state_schema_and_typeddict.ipynb` | `4c564206b4b3` |
| `notebooks/unit-05/02_nodes_edges_first_graph.ipynb` | `d5add147e841` |
| `notebooks/unit-05/03_reducers_overwrite_vs_append.ipynb` | `cee7e50eeb8d` |
| `notebooks/unit-05/04_conditional_edges.ipynb` | `fa75312270fe` |
| `notebooks/unit-05/05_loops_and_termination.ipynb` | `b59920626c39` |
| `notebooks/unit-05/06_messages_state_and_reducer.ipynb` | `571d66af4982` |
| `notebooks/unit-05/07_checkpointer_and_threads.ipynb` | `a5cece409af9` |
| `notebooks/unit-05/08_retriever_node_integration.ipynb` | `24aa458a011c` |
| `notebooks/unit-05/09_target_resolution_and_metadata.ipynb` | `3bd34b724c03` |
| `notebooks/unit-05/10_evidence_grading_node.ipynb` | `a00e525295eb` |
| `notebooks/unit-05/11_query_rewrite_and_retry.ipynb` | `8b7c2f8a75ce` |
| `notebooks/unit-05/12_abstain_node_and_full_crag.ipynb` | `ed3a0cbd9d87` |
| `notebooks/unit-05/13_streamlit_graph_path_app.ipynb` | `337754689814` |
| `notebooks/unit-06/01_langsmith_setup_and_first_trace.ipynb` | `658a1e3455d3` |
| `notebooks/unit-06/02_tags_metadata_and_filtering.ipynb` | `595955f013d8` |
| `notebooks/unit-06/03_failure_trace_a_vs_b_diagnosis.ipynb` | `76642a136c80` |
| `notebooks/unit-06/04_golden_dataset_design.ipynb` | `0d7bcbb9fd49` |
| `notebooks/unit-06/05_rule_based_evaluators.ipynb` | `14461ad3d480` |
| `notebooks/unit-06/06_llm_as_judge_groundedness.ipynb` | `3ecfc5557cac` |
| `notebooks/unit-06/07_baseline_lcel_vs_langgraph.ipynb` | `501cff216614` |
| `notebooks/unit-06/08_controlled_experiment.ipynb` | `c0c20caf2db9` |
| `notebooks/unit-06/09_ship_hold_decision_gate.ipynb` | `f3dc2ff77c10` |
| `notebooks/unit-06/10_regression_registration_and_midterm_bridge.ipynb` | `33b531f34573` |
| `notebooks/unit-07/01_postgres_setup_and_relational_schema.ipynb` | `661cb1997f87` |
| `notebooks/unit-07/02_sql_select_where_order.ipynb` | `1cbd84f719d6` |
| `notebooks/unit-07/03_sql_join_and_group_by.ipynb` | `7cccdf483ca3` |
| `notebooks/unit-07/04_dml_parameter_binding_and_sql_injection.ipynb` | `08b22c47a88a` |
| `notebooks/unit-07/05_transactions_commit_rollback_isolation.ipynb` | `e096abfc881b` |
| `notebooks/unit-07/06_async_psycopg_pool_and_session_lifecycle.ipynb` | `cae2a715fdd4` |
| `notebooks/unit-08/01_function_calling_and_tool_loop.ipynb` | `0a725bc061cb` |
| `notebooks/unit-08/02_retriever_tool_and_db_read_tools.ipynb` | `2fecad0a5d22` |
| `notebooks/unit-08/03_toolnode_and_create_agent.ipynb` | `de39529a1091` |
| `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `7f708bcc6ad9` |
| `notebooks/unit-08/04_skill_progressive_disclosure_basics.ipynb` | `3b630e6f85d5` |
| `notebooks/unit-08/05_skill_routing_and_token_budget.ipynb` | `48dcb0820acb` |
| `notebooks/unit-08/06_short_term_compaction_trim_and_summary.ipynb` | `41b7339c86cb` |
| `notebooks/unit-08/07_long_term_memory_store_and_namespaces.ipynb` | `d0380405a81c` |
| `notebooks/unit-08/08_runtime_context_and_3step_isolation_test.ipynb` | `713e27150b6f` |
| `notebooks/unit-08/09_mcp_architecture_and_fastmcp_server.ipynb` | `c485d1ba66d6` |
| `notebooks/unit-08/10_mcp_client_and_tool_exposure_control.ipynb` | `86747c015634` |
| `notebooks/unit-08/11_subagent_delegation_and_context_isolation.ipynb` | `470aa51a13f3` |
| `notebooks/unit-08/12_single_vs_subagent_token_and_trace_audit.ipynb` | `6b39a49ea021` |
| `notebooks/unit-08/13_read_write_separation_and_hitl_interrupt.ipynb` | `dc5e3d8dd8aa` |
| `notebooks/unit-08/14_indirect_prompt_injection_and_pii_guardrails.ipynb` | `285fd54cb7c4` |
| `notebooks/unit-08/15_gev_verification_and_typesafe_contracts.ipynb` | `ad53e5b9a059` |
| `notebooks/unit-08/15b_jev_decision_model_and_typesafe_middleware.ipynb` | `859fdcadfca4` |
| `notebooks/unit-08/16_agent_trajectory_and_state_assertion_intro.ipynb` | `6257a5de0293` |
| `notebooks/unit-09/01_pgvector_migration_and_chroma_comparison.ipynb` | `593c9f65aa03` |
| `notebooks/unit-09/02_postgressaver_and_postgresstore_persistence.ipynb` | `9dcf6bd004d0` |
| `notebooks/unit-09/03_fastapi_async_lifespan_and_pydantic_contracts.ipynb` | `0d5f6e4db4ce` |
| `notebooks/unit-09/04_sse_streaming_and_hitl_resume_endpoints.ipynb` | `ced38129cc3a` |
| `notebooks/unit-09/05_session_auth_and_thread_ownership_guard.ipynb` | `86d33edb8286` |
| `notebooks/unit-09/06_web_dom_events_and_state_rendering.ipynb` | `e590ba434b99` |
| `notebooks/unit-09/07_fetch_sse_stream_reader_and_error_ui.ipynb` | `177a966f8716` |
| `notebooks/unit-09/08_hitl_approval_card_and_end_to_end_ui.ipynb` | `7dee0ba5d6ff` |
| `notebooks/unit-09/09_frontend_scope_and_project_boilerplate_guide.ipynb` | `0635b805311c` |
| `notebooks/unit-10/01_linux_process_port_and_env_basics.ipynb` | `d3f9f0dadc01` |
| `notebooks/unit-10/02_dockerfile_layer_caching_and_api_image.ipynb` | `f33ee114481d` |
| `notebooks/unit-10/03_docker_compose_api_postgres_and_volumes.ipynb` | `4d47126df2ab` |
| `notebooks/unit-10/04_db_backup_restore_and_restart_drill.ipynb` | `1961d1414a34` |
| `notebooks/unit-10/05_aws_iam_security_group_and_billing_alarm.ipynb` | `f218d7c4c560` |
| `notebooks/unit-10/06_aws_ec2_deploy_reverse_proxy_and_runbook.ipynb` | `e6059bc86573` |
| `notebooks/unit-10/07_pytest_api_and_agent_smoke_suite.ipynb` | `3d5799a407e6` |
| `notebooks/unit-10/08_github_actions_cicd_and_deploy_gate.ipynb` | `3262a6186c5e` |
| `notebooks/unit-10b/01_deep_agents_virtual_fs_and_composite_backend.ipynb` | `f2a9003d4e35` |
| `notebooks/unit-10b/02_coding_and_analysis_harness_skills_subagents.ipynb` | `18ef71eaae87` |
| `notebooks/unit-10b/03_harness_guardrails_hitl_and_deterministic_testing.ipynb` | `ddbab3d8ad26` |
| `notebooks/unit-11/01_service_end_to_end_trace_and_version_manifest.ipynb` | `f35e73972695` |
| `notebooks/unit-11/02_production_rag_temporal_and_citation_eval.ipynb` | `ba7bf7a3a42a` |
| `notebooks/unit-11/03_agentevals_trajectory_match_modes.ipynb` | `81f4ded84983` |
| `notebooks/unit-11/04_approval_order_and_db_side_effect_audit.ipynb` | `2aefb1220380` |
| `notebooks/unit-11/05_cost_latency_quality_pareto_comparison.ipynb` | `06df444e5886` |
| `notebooks/unit-11/06_ci_regression_gate_and_deploy_blocker.ipynb` | `57c2555402dd` |
| `notebooks/unit-11/07_canary_monitoring_and_feedback_collection.ipynb` | `baf6f5f1949a` |
| `notebooks/unit-11/08_production_incident_to_regression_loop.ipynb` | `3b00e0544c7b` |
| `scripts/run_deploy_gate.py` | `6f80bd230222` |
| `src/langchain_lecture/__init__.py` | `03d9c0dc9420` |
| `src/langchain_lecture/post_mid_db.py` | `abd49cb78931` |
| `tests/test_care_service_smoke.py` | `9a2a3fa96fa2` |
| `web/assets/css/style.css` | `423fbbb47c99` |
| `web/assets/images/unit01-git-worktree-flow.svg` | `913598a86228` |
| `web/assets/images/unit01-mutable-ref-vs-copy.svg` | `f8a8615e9a24` |
| `web/assets/images/unit01-python-data-structures.svg` | `555a5ab0cce6` |
| `web/assets/images/unit02-llm-next-token-attention.svg` | `b2a962dc8071` |
| `web/assets/images/unit02-streamlit-rerun-loop.svg` | `f68686980eb4` |
| `web/assets/images/unit02-streamlit-widgets-layout.svg` | `3793cd7242f8` |
| `web/assets/images/unit03-chunking-reranking.svg` | `650e24c1ee3d` |
| `web/assets/images/unit03-hybrid-search-rrf.svg` | `185092bae5bd` |
| `web/assets/images/unit03-rag-architecture.svg` | `3f38aaf3375c` |
| `web/assets/images/unit04-five-workflow-patterns.svg` | `8f85002132a0` |
| `web/assets/images/unit05-langgraph-crag-state.svg` | `33e3a80eb7c2` |
| `web/assets/images/unit06-langsmith-llmops-cycle.svg` | `bf09b1aa8fa0` |
| `web/assets/images/unit06-trace-tree-and-evaluators.svg` | `59cf666eab26` |
| `web/assets/images/unit07-postgres-tx-pool.svg` | `903a50005306` |
| `web/assets/images/unit08-context-engineering-4pillars.svg` | `d4330f4b7cbf` |
| `web/assets/images/unit08-mcp-subagent-hitl.svg` | `889818bcd631` |
| `web/assets/images/unit08-memory-compaction-store.svg` | `5191518989c4` |
| `web/assets/images/unit08-skill-progressive-disclosure.svg` | `d7100a07f5da` |
| `web/assets/images/unit09-fastapi-sse-postgres-arch.svg` | `931b9aa5759e` |
| `web/assets/images/unit10-docker-aws-cicd-pipeline.svg` | `dbff55536761` |
| `web/assets/images/unit10b-deepagents-harness-arch.svg` | `21e75abf9c18` |
| `web/assets/images/unit11-service-llmops-agentevals.svg` | `b97b21e5695f` |
| `web/assets/js/app.js` | `dcbb8941b976` |
| `web/index.html` | `cf867753645f` |
| `web/post-mid/reading-guide.html` | `3cb34799e131` |
| `web/post-mid/unit-07/01-postgres-setup-and-relational-schema.html` | `71bd70e213ea` |
| `web/post-mid/unit-07/02-sql-select-where-order.html` | `363b0dc31c0d` |
| `web/post-mid/unit-07/03-sql-join-and-group-by.html` | `1aac1d4e23fe` |
| `web/post-mid/unit-07/04-dml-parameter-binding-and-sql-injection.html` | `d4c6ec0c1b5c` |
| `web/post-mid/unit-07/05-transactions-commit-rollback-isolation.html` | `629429e82512` |
| `web/post-mid/unit-07/06-async-psycopg-pool-and-session-lifecycle.html` | `3d65be1bada8` |
| `web/post-mid/unit-07/index.html` | `eea793a2ec07` |
| `web/post-mid/unit-08/01-function-calling-and-tool-loop.html` | `3fcefd6b2713` |
| `web/post-mid/unit-08/02-retriever-tool-and-db-read-tools.html` | `a4c724ec6575` |
| `web/post-mid/unit-08/03-toolnode-and-create-agent.html` | `ab6273747dab` |
| `web/post-mid/unit-08/03b-agentic-workflows-5stages-with-create-agent.html` | `1293582b793f` |
| `web/post-mid/unit-08/04-skill-progressive-disclosure-basics.html` | `b99030a9f5d1` |
| `web/post-mid/unit-08/05-skill-routing-and-token-budget.html` | `fe40590709dc` |
| `web/post-mid/unit-08/06-short-term-compaction-trim-and-summary.html` | `fbf390403875` |
| `web/post-mid/unit-08/07-long-term-memory-store-and-namespaces.html` | `965ef1bc911f` |
| `web/post-mid/unit-08/08-runtime-context-and-3step-isolation-test.html` | `3472eb46398e` |
| `web/post-mid/unit-08/09-mcp-architecture-and-fastmcp-server.html` | `442e979c3b31` |
| `web/post-mid/unit-08/10-mcp-client-and-tool-exposure-control.html` | `c95dc516e9a9` |
| `web/post-mid/unit-08/11-subagent-delegation-and-context-isolation.html` | `c760612465f6` |
| `web/post-mid/unit-08/12-single-vs-subagent-token-and-trace-audit.html` | `f5033b4693d1` |
| `web/post-mid/unit-08/13-read-write-separation-and-hitl-interrupt.html` | `ccf3a74d162d` |
| `web/post-mid/unit-08/14-indirect-prompt-injection-and-pii-guardrails.html` | `f770759ee1f7` |
| `web/post-mid/unit-08/15-gev-verification-and-typesafe-contracts.html` | `c72e8104e136` |
| `web/post-mid/unit-08/15b-jev-decision-model-and-typesafe-middleware.html` | `2260fccc3beb` |
| `web/post-mid/unit-08/16-agent-trajectory-and-state-assertion-intro.html` | `ac1b9669da05` |
| `web/post-mid/unit-08/index.html` | `2d7c6ca27cc1` |
| `web/post-mid/unit-09/01-pgvector-migration-and-chroma-comparison.html` | `18ee3afc2e80` |
| `web/post-mid/unit-09/02-postgressaver-and-postgresstore-persistence.html` | `150fc354d8ef` |
| `web/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html` | `57d31c3576c9` |
| `web/post-mid/unit-09/04-sse-streaming-and-hitl-resume-endpoints.html` | `2d03c0097641` |
| `web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html` | `488955515baf` |
| `web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html` | `837fa0c2aa2d` |
| `web/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html` | `7d9d5dbaab94` |
| `web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html` | `1fba598a0328` |
| `web/post-mid/unit-09/09-frontend-scope-and-project-boilerplate-guide.html` | `4399ed02038c` |
| `web/post-mid/unit-09/index.html` | `2936fd455430` |
| `web/post-mid/unit-10/01-linux-process-port-and-env-basics.html` | `8231ef2213e9` |
| `web/post-mid/unit-10/02-dockerfile-layer-caching-and-api-image.html` | `4248db246f89` |
| `web/post-mid/unit-10/03-docker-compose-api-postgres-and-volumes.html` | `5df2942903a2` |
| `web/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html` | `acc41826f3f1` |
| `web/post-mid/unit-10/05-aws-iam-security-group-and-billing-alarm.html` | `6151cfde5c89` |
| `web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html` | `d6c480cbe147` |
| `web/post-mid/unit-10/07-pytest-api-and-agent-smoke-suite.html` | `6207e17ecbfe` |
| `web/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html` | `9d0c4757d0d3` |
| `web/post-mid/unit-10/index.html` | `a84726e2a51f` |
| `web/post-mid/unit-10b/01-deep-agents-virtual-fs-and-composite-backend.html` | `ec51de4f20e6` |
| `web/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html` | `3a5b3871e6dc` |
| `web/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html` | `cf6e7da7235f` |
| `web/post-mid/unit-10b/index.html` | `a881b24b4080` |
| `web/post-mid/unit-11/01-service-end-to-end-trace-and-version-manifest.html` | `a222e7e8b3b3` |
| `web/post-mid/unit-11/02-production-rag-temporal-and-citation-eval.html` | `de4a9ac1262b` |
| `web/post-mid/unit-11/03-agentevals-trajectory-match-modes.html` | `4875839a7682` |
| `web/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html` | `5bf7723577a1` |
| `web/post-mid/unit-11/05-cost-latency-quality-pareto-comparison.html` | `41268a5871b9` |
| `web/post-mid/unit-11/06-ci-regression-gate-and-deploy-blocker.html` | `23a93f63585c` |
| `web/post-mid/unit-11/07-canary-monitoring-and-feedback-collection.html` | `dffb9dedef6e` |
| `web/post-mid/unit-11/08-production-incident-to-regression-loop.html` | `8670a2aae230` |
| `web/post-mid/unit-11/index.html` | `007e378a4efd` |
| `web/pre-mid/reading-guide.html` | `6b67d0abff65` |
| `web/pre-mid/unit-01/01-variables-and-types.html` | `f4916e6a7423` |
| `web/pre-mid/unit-01/02-strings-and-formatting.html` | `71a4aa10bceb` |
| `web/pre-mid/unit-01/03-lists-and-tuples.html` | `e2262305f554` |
| `web/pre-mid/unit-01/04-dicts-and-sets.html` | `914b773a9111` |
| `web/pre-mid/unit-01/05-reference-vs-copy.html` | `d03ce6c38085` |
| `web/pre-mid/unit-01/06-conditionals.html` | `859038b0f511` |
| `web/pre-mid/unit-01/07-loops-and-comprehension.html` | `d39cd763c2c1` |
| `web/pre-mid/unit-01/08-functions-and-mutable-defaults.html` | `28dd081fa7ed` |
| `web/pre-mid/unit-01/09-exceptions-and-files.html` | `a1beca861ba5` |
| `web/pre-mid/unit-01/10-classes-and-instance-state.html` | `c0c265df52f6` |
| `web/pre-mid/unit-01/11-modules-typing-async-intro.html` | `f27b0c85a4a3` |
| `web/pre-mid/unit-01/12-track-b-strategy-factory.html` | `6aacb368e224` |
| `web/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html` | `82378f1ee708` |
| `web/pre-mid/unit-01/14-git-basics-branch-worktree.html` | `2de77a282c8f` |
| `web/pre-mid/unit-01/15-github-pr-conflict-repro.html` | `9ad7de690543` |
| `web/pre-mid/unit-01/index.html` | `e000e785a913` |
| `web/pre-mid/unit-02/01-what-is-llm-and-token.html` | `2cfd8146f16a` |
| `web/pre-mid/unit-02/02-transformer-and-attention.html` | `2789463b2d53` |
| `web/pre-mid/unit-02/03-first-responses-api.html` | `2b34c452378e` |
| `web/pre-mid/unit-02/04-prompt-5-elements.html` | `a36e51577f57` |
| `web/pre-mid/unit-02/05-length-limits-and-grounding.html` | `064eef19c32c` |
| `web/pre-mid/unit-02/06-fewshot-prompting.html` | `559e9f6e7f88` |
| `web/pre-mid/unit-02/07-pydantic-structured-output.html` | `a5b4039683d9` |
| `web/pre-mid/unit-02/08-multiturn-conversation.html` | `36bb5ff3a6d5` |
| `web/pre-mid/unit-02/09-temperature-and-token-accounting.html` | `ff344a934afd` |
| `web/pre-mid/unit-02/10-streamlit-basics-text-display.html` | `c9f1fce6e615` |
| `web/pre-mid/unit-02/11-streamlit-widgets-and-layout.html` | `043c8931d181` |
| `web/pre-mid/unit-02/12-streamlit-rerun-and-session-state.html` | `1a1c74118be8` |
| `web/pre-mid/unit-02/13-streamlit-first-chatbot.html` | `230f743e8a18` |
| `web/pre-mid/unit-02/index.html` | `b363760ca87e` |
| `web/pre-mid/unit-03/01-langchain-models-and-messages.html` | `91deee0949e6` |
| `web/pre-mid/unit-03/02-prompt-templates.html` | `59fe12b4c9b8` |
| `web/pre-mid/unit-03/03-output-parsers-and-lcel-pipe.html` | `a55b5136d6c2` |
| `web/pre-mid/unit-03/04-lcel-execution-interface.html` | `5f1dce731964` |
| `web/pre-mid/unit-03/05-pdf-loading-and-metadata.html` | `d52795ccec65` |
| `web/pre-mid/unit-03/05b-multimodal-vision-pdf-table-chart-rag.html` | `21aabba630eb` |
| `web/pre-mid/unit-03/06-chunking-fundamentals.html` | `70279ce9a102` |
| `web/pre-mid/unit-03/07-page-boundary-chunking-lab.html` | `a17ca484cd9c` |
| `web/pre-mid/unit-03/07b-contextual-retrieval-chunk-enrichment.html` | `77d54db16d08` |
| `web/pre-mid/unit-03/08-embeddings-and-similarity.html` | `e0b5436183ab` |
| `web/pre-mid/unit-03/09-chroma-vectorstore.html` | `554a4c5eb9c4` |
| `web/pre-mid/unit-03/10-faiss-comparison-and-filters.html` | `750b2bfca884` |
| `web/pre-mid/unit-03/11-retriever-and-rag-context.html` | `35fdab6c23db` |
| `web/pre-mid/unit-03/12-version-citation-and-abstain.html` | `cbd40b11b2b9` |
| `web/pre-mid/unit-03/13-retrieval-metrics-recall-mrr.html` | `c28a55221611` |
| `web/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html` | `2ce56bd891a6` |
| `web/pre-mid/unit-03/14-reranking-with-flashrank.html` | `0027beea3d49` |
| `web/pre-mid/unit-03/15-three-caches-and-first-trace.html` | `54dd0ca71e58` |
| `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html` | `4e3bebec8e13` |
| `web/pre-mid/unit-03/index.html` | `29ba8510e4fb` |
| `web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html` | `f38d639d5041` |
| `web/pre-mid/unit-04/02-chaining-intermediate-debugging.html` | `f6387b57c4d5` |
| `web/pre-mid/unit-04/03-routing-classification.html` | `cc0281390b58` |
| `web/pre-mid/unit-04/04-routing-clarification-and-dispatch.html` | `3d1a3c428437` |
| `web/pre-mid/unit-04/05-python-async-for-llm.html` | `f6d42d6bbb34` |
| `web/pre-mid/unit-04/06-parallelization-and-partial-retry.html` | `dc7114ae9399` |
| `web/pre-mid/unit-04/07-orchestrator-dynamic-planning.html` | `e09976dbd084` |
| `web/pre-mid/unit-04/08-workers-execution-and-synthesis.html` | `3b9704785870` |
| `web/pre-mid/unit-04/09-evaluator-optimizer-loop.html` | `5c69b5aa7487` |
| `web/pre-mid/unit-04/10-stopping-conditions-and-guardrails.html` | `5d92309fa6db` |
| `web/pre-mid/unit-04/11-streamlit-workflow-inspector.html` | `4b4da12353d7` |
| `web/pre-mid/unit-04/index.html` | `a9b71f5c363a` |
| `web/pre-mid/unit-05/01-state-schema-and-typeddict.html` | `42728db7f216` |
| `web/pre-mid/unit-05/02-nodes-edges-first-graph.html` | `5e807af7cda2` |
| `web/pre-mid/unit-05/03-reducers-overwrite-vs-append.html` | `cc65d8a45aed` |
| `web/pre-mid/unit-05/04-conditional-edges.html` | `e19b43fd4cc5` |
| `web/pre-mid/unit-05/05-loops-and-termination.html` | `ea588c0cdb72` |
| `web/pre-mid/unit-05/06-messages-state-and-reducer.html` | `288d5c4c97ec` |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | `9c6158898bf9` |
| `web/pre-mid/unit-05/08-retriever-node-integration.html` | `465f65f4be56` |
| `web/pre-mid/unit-05/09-target-resolution-and-metadata.html` | `baa5647fff0b` |
| `web/pre-mid/unit-05/10-evidence-grading-node.html` | `4b8cd721d7cb` |
| `web/pre-mid/unit-05/11-query-rewrite-and-retry.html` | `b4945797b19b` |
| `web/pre-mid/unit-05/12-abstain-node-and-full-crag.html` | `acbe0cd1adf0` |
| `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` | `32198c3c528d` |
| `web/pre-mid/unit-05/index.html` | `e10e062548bc` |
| `web/pre-mid/unit-06/01-langsmith-setup-and-first-trace.html` | `6966667c1356` |
| `web/pre-mid/unit-06/02-tags-metadata-and-filtering.html` | `40cbf227d014` |
| `web/pre-mid/unit-06/03-failure-trace-a-vs-b-diagnosis.html` | `4160fbb248d1` |
| `web/pre-mid/unit-06/04-golden-dataset-design.html` | `6f6ada541818` |
| `web/pre-mid/unit-06/05-rule-based-evaluators.html` | `53f6ff6f0b0e` |
| `web/pre-mid/unit-06/06-llm-as-judge-groundedness.html` | `ffb2c9433386` |
| `web/pre-mid/unit-06/07-baseline-lcel-vs-langgraph.html` | `662309ad6ad2` |
| `web/pre-mid/unit-06/08-controlled-experiment.html` | `39dfee253552` |
| `web/pre-mid/unit-06/09-ship-hold-decision-gate.html` | `85dd040d1dd0` |
| `web/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html` | `ce8fc11512be` |
| `web/pre-mid/unit-06/index.html` | `58a1a4942f37` |

## 7. 변경·정리 확인

이번 추가 감사 시작 시 저장소 파일 해시를 별도로 스냅샷하고 종료 시 비교했다. 기존 작성자가 변경한 Unit 10B-02 NB·HTML을 검증 대상으로 삼았으며, 감사 과정에서는 이 보고서 하나만 수정한다. 직전 SHA 표 기준 변경 두 파일은 위 before/after 표에 기록했고 나머지 309개는 동일하다. 이번에는 DB 스키마를 생성하거나 DB에 접근하지 않았으며 직전 전수 감사의 임시 스키마 10개 삭제·잔존 0건 기록을 유지한다.

임시 파일 정리: 이번 추가 감사의 `/tmp/langchain-v7-f7-review.RHqbv9` 트리(검증 스크립트·중간 결과·후보 및 클린룸 임시 폴더)를 삭제하고 해당 경로의 부재를 확인했다. 종료 해시 비교에서 지정 보고서 이외 저장소 파일의 추가·삭제·내용 변경은 0건이다. SHA 표 311개 모두 현재 원본과 일치한다.
