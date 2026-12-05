# Units 04–06 Pedagogical / Technical / Visual QA

- 검토일: 2026-11-27
- 판정: **FAIL — 배포/강의용 승인 전 아래 수정 필요.** 검토 보고서 작성은 완료했으며, 실제 브라우저 렌더링 검증은 환경 제약으로 미완료이다.
- 범위: HTML 19개, 노트북 16개, 앱 2개. 수정한 산출물은 이 보고서뿐이며 단원 소스/노트북 출력은 수정하지 않았다.
- 셀 번호는 **마크다운을 포함한 1부터 시작하는 전체 셀 번호**이다. `cell N:L`은 해당 셀 소스 내부 줄 번호이다.
- 우선순위: P1 = 핵심 결론/검증을 무효화하는 문제, P2 = 교육/기능 정확성 문제, P3 = 작성 규약/경미한 표현 문제. 아래 발견 사항의 신뢰도는 별도 표시가 없으면 높음이다.

## 1. 검증 범위와 증거 수준

1. 지정된 `.venv/bin/python`으로 모든 ipynb를 파싱하고 `nbformat.validate`, 코드 AST 구문 검사를 수행했다. **84/84 코드 셀에 execution_count가 있으며 75개 코드 셀에 출력이 있다.** 정의 전용 셀에 출력이 없는 것은 정상이다. 저장 출력의 `output_type=error`, `ename`, `traceback`은 0건이며 core `# TODO` 빈칸도 0건이다. 실행 번호도 각 노트북에서 1부터 연속이다.
2. 앱 2개는 `compile(source, path, 'exec')`와 `importlib` 실제 모듈 로드가 모두 통과했다. 이는 전체 Streamlit UI/실제 OpenAI 호출 통과를 의미하지 않는다.
3. 읽기 전용 검토를 유지하기 위해 `nbconvert --execute --inplace`를 실행하지 않았다. 기존 출력은 실행 흔적 확인에 사용했고, 이번 검토에서 모델/임베딩 API나 LangSmith 데이터셋 생성·평가를 재실행하지 않았다.
4. 외부 호출 없는 검증을 추가했다: 실제 평가자 함수의 반례 실행, 데이터셋 함수의 가짜 클라이언트 2회 실행, Unit 05 최소 상태 그래프/리듀서 실제 실행, 실제 앱 그래프에 가짜 검색기·모델을 주입한 세 경로 실행. 결과는 §4에 있다.
5. HTML 전 파일의 body 경로, CSS/JS/src/href, fragment, 공통 JS의 내비게이션 대상, 하이라이트/코드/입출력 카드 클래스를 검사했다. **19/19 body 경로 일치, 깨진 로컬 링크 0건, 공통 내비게이션 대상 누락 0건.** 직접 외부 링크는 없다. 지정 SVG 3개는 존재하며 XML 파싱도 통과한다.
6. 실제 브라우저를 열려고 했으나 CUA가 `The browser access host is unavailable`을 반환했다. 따라서 데스크톱/모바일 실제 렌더, 스크롤·오버플로·대비·SVG 글자 겹침, 사이드바/테마/복사 버튼 클릭은 **UNVERIFIED**이다. 정적 클래스 검사를 시각 검증 PASS로 포장하지 않았다.
7. **`docs/curriculum.md`가 0바이트**라 요청된 53–84행 자체가 없다. 원문 교육과정 대조는 INCONCLUSIVE이며, 아래 정렬 평가는 작업 지시의 명시적 체크리스트를 기준으로 했다. 담당자가 원문을 복원해야 한다(F00).

## 2. 체크리스트 전 항목 대조

| 필수 항목 | 결과 | 근거 / 제한 |
|---|---|---|
| U04 Prompt Chaining: 누락이 시작된 단계 찾기 | PASS(기능), 수정 필요(검증 의미) | NB01 cell 12에서 추출 누락/작성 누락 재현, NB06 cell 6과 앱 단계 기록. 키워드 존재를 의미적 충족으로 오인하는 F09 |
| U04 Routing: 불완전 입력 → 재질문 | FAIL | 분기는 있으나 저장된 반품 예제가 주문번호를 묻지 않고 이미 있는 구매 시점을 되물음(F05) |
| U04 Async Parallelization: 성공 보존/실패만 재시도 | PASS(기능), 설명 수정 | NB03 cell 10/12에 서로 반대 방향 부분 실패 실험. gather 설명 오류 F10 |
| U04 Orchestrator–Workers: 동적 개수 + Python cap vs 고정 병렬 | PASS | NB04 cell 4/6: 단순 1개, 복합 5개 제안 → 실제 3개, dropped 목록 출력 |
| U04 Evaluator–Optimizer: 3개 종료 이유 | PASS | NB05 cell 6/8 출력에 pass_first_try / pass_after_revision / max_iters_reached 모두 존재 |
| U04 Streamlit 단계 inspector | PASS(구조/임포트), UI 미검증 | 최초 입력, 단계별 출력·시간·토큰, 누락 지점, trace JSON 구현. F09의 의미적 한계 |
| U05 LangGraph 개념 primer + LCEL/루프 대비 StateGraph/Checkpointer 이유 | PASS(존재/설명), 표현 수정 | index.html:23–110에 명확한 정의·비교·체크포인터 비유. LCEL의 능력을 지나치게 좁히는 F14 |
| U05 Unit03 retriever 재사용, 로딩/청킹 재강의 금지 | PASS | 공통 `get_manual_vectorstore`를 호출하며 PDF 로딩/청킹 구현을 다시 가르치지 않음. 저장 경로 규약은 F13 |
| U05 ToolNode/create_agent 후반부 침범 금지 | PASS | 이름은 범위 제외 안내에만 사용. 실행 코드에서 import/호출하지 않음 |
| U05 State/Node/Edge | PASS | NB01 실제 부분 상태 업데이트 실행 확인 |
| U05 조건부 간선/순환/종료 | PASS | NB02 cell 6/8에 즉시 종료·재작성·상한 종료 출력 |
| U05 add_messages + thread 격리 | PASS(실습), 설명 보완 | NB03 두 스레드 저장 스냅샷/정정 이력과 새 스레드 출력 존재. 순수 리듀서 셀 재실행 통과. F14 |
| U05 A100/B200, v1.0/v2.0 근거 판정 | FAIL(충분성 정의) | 메타데이터 필터는 구현. 복합 질문 일부만 답해도 sufficient가 되는 F03, 구매 시점 판본 규칙 F04 |
| U05 질의 재작성 + 1회 재검색 + 보류 | PASS(경로), 판정 개선 필요 | NB05 실제 3경로 출력, 앱 mock 검증 3/3. F03/F04가 응답 품질에 영향 |
| U05 Streamlit 세 경로 검증 | PASS(저장 출력/오프라인 경로), UI 미검증 | NB06 cell 4의 세 프리셋 PASS. 추가 Q04 검증이 답 누락을 통과시키는 F03 |
| U06 LLMOps/LangSmith 개념 primer | PASS(존재), 표현 수정 | index.html:30–45,77–111에 LLMOps 정의와 Trace/Dataset/Evaluator/Experiment 설명. F14 |
| U06 A100 질문의 B200 인용 실패 trace; Retrieval Miss vs Generation Misread | FAIL(진단 기준) | 두 실패를 재현했지만 A100 후보 존재만으로 검색 정상 판정, B200 실습도 A100에 고정(F06) |
| U06 dev/holdout + LCEL/LangGraph baseline | FAIL(기준선 동일성) | split·데이터셋 등록은 존재. Unit05 구현을 다른 그래프로 교체했으며 LCEL 이름도 실제 파이프 구성과 불일치(F07) |
| U06 한 변수 통제 evaluate + 정답/출처/보류/시간/토큰 비교 | PASS(실험 구성), FAIL(평가자/해석) | NB03은 k만 변경. 평가자의 거짓 양성 F01/F02, 근거성 회귀 누락 F08 |
| U06 Ship/Hold 표 + 개선/회귀 + 신규 회귀 등록 | FAIL(승인 기준) | 표와 REG01 등록은 존재. 합산 점수/예산 무시/holdout 연결 누락 F08, 데이터셋 동기화 F11 |
| HTML exact body·상대 자원·깨진 링크 | PASS | 19개 전부 app.js와 경로 일치, CSS/JS/SVG 경로 유효 |
| HTML 4색·code-hl·io-grid | FAIL | F12의 정확한 누락 목록 참고 |
| Notebook 저장된 실행 결과·오류 없음·TODO 없음 | PASS | 전체 16개/84코드셀 검사 |
| LangSmith 데이터셋 멱등성 | PASS(동일 입력 순차 재실행), FAIL(불완전/수정 데이터 동기화) | 동일 입력 2회 등록 시 1건 유지. 수정된 같은 ID는 무시(F11) |
| 앱 syntax/import | PASS | 2/2 실제 로드 성공 |

## 3. 파일별 PASS/FAIL 매트릭스

### HTML 19개

`자원` = body/app.js/상대 CSS·JS·SVG·로컬 링크. `Y/B/G/R` = 4색 클래스 개수. `C/I` = code-hl/io-grid 개수. `정적 형식`과 `내용`은 분리한다. **아래 모든 행의 실제 화면 판정은 UNVERIFIED**이다. PASS는 해당 정적 검사에서 발견된 문제 없음이라는 뜻이다.

| 파일 (`web/pre-mid/` 기준) | 자원 | Y/B/G/R | C/I | 정적 형식 | 내용 | 이슈 |
|---|---|---:|---:|---|---|---|
| unit-04/index.html | PASS | 9/6/4/4 | 0/0 | FAIL | PASS | F12 |
| unit-04/01-prompt-chaining.html | PASS | 4/3/3/2 | 6/1 | PASS | FAIL | F09 |
| unit-04/02-routing.html | PASS | 2/1/6/3 | 7/1 | PASS | FAIL | F05 |
| unit-04/03-parallelization.html | PASS | 4/4/3/1 | 11/2 | PASS | FAIL | F10 |
| unit-04/04-orchestrator-workers.html | PASS | 3/1/2/2 | 4/1 | PASS | PASS | — |
| unit-04/05-evaluator-optimizer.html | PASS | 1/2/2/2 | 4/1 | PASS | PASS | — |
| unit-04/06-workflow-streamlit.html | PASS | 2/2/1/2 | 5/1 | PASS | FAIL | F09 |
| unit-05/index.html | PASS | 7/6/5/1 | 2/1 | PASS | FAIL | F14 |
| unit-05/01-state-node-edge.html | PASS | 4/4/3/1 | 8/1 | PASS | PASS | — |
| unit-05/02-conditional-edges-loop.html | PASS | 1/3/2/2 | 6/1 | PASS | PASS | — |
| unit-05/03-messages-checkpointer-threads.html | PASS | 4/2/1/1 | 7/1 | PASS | FAIL | F14 |
| unit-05/04-retriever-node-grading.html | PASS | 2/1/4/12 | 6/1 | PASS | FAIL | F03/F04/F15 |
| unit-05/05-rewrite-retry-abstain.html | PASS | 2/3/2/3 | 7/1 | PASS | FAIL | F03의 sufficient 전제 |
| unit-05/06-streamlit-graph-rag.html | PASS | 2/2/4/0 | 8/1 | FAIL | FAIL | F03/F12 |
| unit-06/index.html | PASS | 4/8/6/3 | 0/1 | FAIL | FAIL | F12/F14 |
| unit-06/01-failure-trace-debugging.html | PASS | 4/9/6/8 | 6/1 | PASS | FAIL | F06 |
| unit-06/02-dataset-and-baseline.html | PASS | 2/6/11/6 | 1/1 | PASS | FAIL | F01/F02/F07/F11 |
| unit-06/03-controlled-experiment.html | PASS | 2/2/7/7 | 2/0 | FAIL | FAIL | F01/F02/F08/F12/F14 |
| unit-06/04-ship-decision-regression.html | PASS | 2/1/15/8 | 3/1 | PASS | FAIL | F01/F02/F08/F11 |

### Notebook 16개

`실행/출력` = execution_count가 있는 코드셀 수 / outputs가 있는 코드셀 수. 모든 행의 JSON/schema/AST 검사 PASS, error 출력 0, TODO 0, 마지막 실험 섹션 존재. 실제 API 전체 재실행은 하지 않았다.

| 파일 (`notebooks/` 기준) | 실행/출력 | 실행 흔적 | 내용/작성 규약 | 이슈 |
|---|---:|---|---|---|
| unit-04/01_prompt_chaining.ipynb | 7/6 | PASS | FAIL | F09 |
| unit-04/02_routing_workflow.ipynb | 6/4 | PASS | FAIL | F05 |
| unit-04/03_async_parallelization.ipynb | 6/5 | PASS | FAIL | F10/F13 |
| unit-04/04_orchestrator_workers.ipynb | 4/3 | PASS | FAIL(규약만) | F13 |
| unit-04/05_evaluator_optimizer.ipynb | 5/4 | PASS | FAIL(규약만) | F13 |
| unit-04/06_workflow_integration_lab.ipynb | 5/4 | PASS | FAIL | F09/F13 |
| unit-05/01_state_node_edge_basics.ipynb | 6/6 | PASS | PASS | — |
| unit-05/02_conditional_edges_and_loop.ipynb | 5/5 | PASS | FAIL(규약만) | F13 |
| unit-05/03_messages_reducer_and_checkpointer.ipynb | 5/5 | PASS | FAIL | F13/F14 |
| unit-05/04_retriever_node_and_evidence_grading.ipynb | 5/5 | PASS | FAIL | F03/F04/F13 |
| unit-05/05_query_rewrite_retry_abstain_crag.ipynb | 4/4 | PASS | FAIL | F03/F04/F13 |
| unit-05/06_graph_path_verification.ipynb | 4/4 | PASS | FAIL | F03/F13 |
| unit-06/01_failure_trace_a_vs_b_manual.ipynb | 5/4 | PASS | FAIL | F06/F13 |
| unit-06/02_eval_dataset_and_baseline.ipynb | 6/6 | PASS | FAIL | F01/F02/F07/F11/F13 |
| unit-06/03_controlled_experiment_comparison.ipynb | 5/4 | PASS | FAIL | F01/F02/F08/F11/F13 |
| unit-06/04_adoption_decision_and_regression.ipynb | 6/6 | PASS | FAIL | F01/F02/F08/F11/F13/F16 |

### 앱

| 파일 | 구문 | import | 추가 검증 | 판정 |
|---|---|---|---|---|
| apps/unit-04/01_workflow_inspector.py | PASS | PASS | 단계 기록/실행 버튼/session_state 정적 확인 | FAIL: F09; 실제 UI 미검증 |
| apps/unit-05/01_langgraph_rag_app.py | PASS | PASS | 실제 그래프 mock 세 경로 PASS | FAIL: F03/F04; 실제 UI 미검증 |

## 4. 수정해야 할 발견 사항

### F00 — P1 / 기준 교육과정 파일 비어 있음 (원문 대조 불가)

- 위치: `docs/curriculum.md` 전체(0바이트; 53–84행 없음).
- 영향: 단원별 시수·중복 금지·범위 원문에 대한 합격 판정을 내릴 수 없다.
- 수정: 공유 문서 담당자가 원본 커리큘럼을 복원하고 53–84행의 요구를 확인한다. 단원 저자가 임의로 내용을 재구성하지 말 것. 이 보고서의 명시적 체크리스트 대조 결과와 별도로 원문 정렬을 재검증한다.

### F01 — P1 / 잘못된 B200 인용도 citation_accuracy=1.0으로 통과

- 위치: `notebooks/unit-06/02_eval_dataset_and_baseline.ipynb` **cell 8:34** `citation_accuracy`; `03_controlled_experiment_comparison.ipynb` **cell 4:68**; `04_adoption_decision_and_regression.ipynb` **cell 4:66**.
- 문제: `expected_source in answer OR expected_source in retrieved_sources` 때문에 올바른 문서가 검색되기만 하면 다른 문서를 답변에 인용해도 source_ok=True. 쪽수 역시 답변 어디에든 `1쪽`이 있으면 통과하여 파일·판본·쪽수 결합을 확인하지 않는다. 보류 시에도 `[출처:` 문자열 하나만 차단한다.
- 실제 오프라인 반례: 기대 출처=A100 v2, 기대 쪽=[1,2], 검색 후보=[A100 v2,B200 v2], 답변=`외장 마이크 미지원, 보증 6개월. [출처: voicenote_b200_manual_v2.pdf, v2.0, 1쪽]` → **세 노트북 모두 1.0**. `보류합니다. [fake.pdf | A100 | v2.0 | 99쪽]`도 보류 인용 점수 **1.0**.
- 수정: 답변의 실제 citation을 구조화 `{source, model, version, page}`로 파싱/출력하고 검색 문서 목록과 분리해 채점한다. 기대 출처와 쪽수가 같은 citation에 결합되어야 하며, 다중 주장에 필요한 근거 범위도 확인한다. 무인용/타모델/타판본/엉뚱한 쪽/다른 표기법의 가짜 인용을 모두 부정 테스트로 추가한다.
- 후속: 관련 HTML의 실측 점수/표를 전부 새 평가 결과로 갱신한다. 현재 점수는 인용 정확도 증거로 사용할 수 없다.

### F02 — P1 / 정상 답변을 abstain으로 오인하고 오답 섞인 보류에도 점수 부여

- 위치: U06 NB02 **cell 6:12** `detect_abstain`, cell 8 평가자; NB03 **cell 4:12** 및 평가자; NB04 **cell 4:25** 및 평가자.
- 문제: `ABSTAIN_KEYWORDS`에 `제공된 문서`가 포함되어 정상 설명문도 보류로 분류한다. 보류 문항의 keyword 점수는 보류 단어 하나만 있어도 통과하여 보류 뒤에 근거 없는 가격/수치가 붙는 실패를 놓친다.
- 실제 반례: `제공된 문서에 따르면 A100 반품은 14일입니다.` → 세 노트북 모두 **detect_abstain=True**.
- 수정: 그래프는 명시적 `outcome`을 사용하고 선형 응답도 구조화 `abstained` 및 `answer`를 반환하게 한다. 부분 답변/완전 보류의 정책을 정의하고, 보류 답변에 단정적 미지원 정보나 수치를 덧붙인 경우도 검사한다. 정상 답변/완전 보류/혼합 응답의 평가자 반례를 실행하고 표를 재생성한다.

### F03 — P1 / 근거가 일부만 있어도 sufficient; Q04 보증 답 누락을 성공으로 제시

- 위치: `apps/unit-05/01_langgraph_rag_app.py:80–84,297`; U05 NB04 **cell 4** `grade_docs_node`, **cell 6 Q04 출력**; NB05 **cell 4:128** `grade_docs`; NB06 **cell 6** 추가 검증.
- HTML: `unit-05/04-retriever-node-grading.html:118–125`, `06-streamlit-graph-rag.html:109–123`.
- 증거: NB04 Q04의 PASS 사유 자체가 “무상 보증 기간에 대한 정보는 제공되지 않아 질문의 두 번째 부분에 대한 답변은 없습니다”라고 말하는데 최종 grade는 SUFFICIENT. NB06 Q04도 “무상 보증 기간에 대한 정보는 제공되지 않았습니다”라고 답하지만 `outcome != abstained`만 확인해 일치=True로 기록한다. HTML은 Q04에서 보증 기간 질문을 아예 생략하여 실패를 가린다.
- 수정: 문단의 관련성과 전체 근거 집합의 충분성을 분리한다. 필요한 하위 질문(마이크 지원/보증 1년)을 목록화하고 채택 집합이 모든 필수 항목을 덮는지 판정한다. 부족한 하위 질문으로 1회 재검색한 뒤 합친 근거를 재판정하고, 여전히 부족하면 명시적 부분 보류/전체 보류 정책을 따른다. NB06에 경로뿐 아니라 Q04 두 답과 출처 쪽의 assertion을 추가하고 HTML에 원질문 전체/실제 결과를 표시한다.

### F04 — P2 / 2026년이면 무조건 v2.0이라는 규칙이 적용일 이전 구매를 오판

- 위치: `apps/unit-05/01_langgraph_rag_app.py:71–72,135–136`; U05 NB04 **cell 4** `QueryTarget`/target_chain, NB05 **cell 4** target_chain; HTML `unit-05/04-retriever-node-grading.html:56–58`.
- 증거: 제공 근거는 **2026-09-01 이후 구매분**부터 14일 정책이라고 명시한다(NB04 cell 8 출력). 그런데 추출 지침은 2025 또는 v1.0 명시만 구판, 2026년은 모두 v2.0이다. “2026년 4월 구매 A100 반품”을 정상적으로 다룰 수 없는 규칙이다.
- 수정: 명시 판본과 구매일/정책 적용일의 우선순위를 정의하고 날짜 경계를 비교한다. 적용 문서가 없는 기간은 추가 질문/보류로 처리한다. 2026-08-31 / 2026-09-01 / 날짜 미상 사례를 추가한다. 현재 시연에 쓰인 2026년 10월 자체는 유효하다.

### F05 — P1 / 라우팅 핵심 예제의 누락 정보 판단이 틀림

- 위치: `notebooks/unit-04/02_routing_workflow.ipynb` **cell 4,8,10,12**; `web/pre-mid/unit-04/02-routing.html:94–98,128–133,148–151`.
- 증거: “어제 산 거 … 반품”은 구매 시점이 있고 주문번호가 없다. 저장 출력은 `missing_info=['제품명 또는 구매 시점']`이며 실제 재질문도 제품명과 구매 시점만 묻는다. HTML은 이를 성공 사례로 복사했다. `카드 영수증`에도 결제 수단이 빠졌다고 재질문한다.
- 수정: `found_info`를 자유 문자열 목록 대신 필수 필드별 구조화 값으로 추출하고, 주문번호/제품명/구매시점의 충족 규칙은 Python에서 계산한다. 이 반품 사례는 최소 `주문번호`를 반드시 요구해야 한다. 예상 missing_info/route를 fixture로 assert하고 수정된 출력으로 HTML 표를 교체한다. 단순히 clarification_branch로 갔는지 확인하는 것은 부족하다.
- 추가: cell 8 완전-반품 답변의 “접수하겠습니다/이메일로 보내드리겠습니다”는 실제 접수 기능이 없는 시연이다. 접수 **방법 안내**로 제한하고 실제 처리 완료로 오해되지 않게 한다.

### F06 — P1 / Trace 진단이 정답 근거 확보 대신 A100 문서 존재만 확인

- 위치: `notebooks/unit-06/01_failure_trace_a_vs_b_manual.ipynb` **cell 4:13,83**, **cell 6**, **cell 10**; HTML `unit-06/01-failure-trace-debugging.html:58–68,141–145,173–175`.
- 문제: `retrieval_has_a100 = 'A100' in retrieved_models`로 검색 정상 여부를 판정한다. A100의 엉뚱한 쪽이나 구판만 있어도 답이 틀리면 Generation Misread가 된다. 제공된 generation_misread 출력의 A100 후보는 p1/p3이고, 과제의 보증 정답 근거 p2가 확보됐다는 검증은 없다. fixed 답변은 지원+보증을 모두 p1로 인용해도 PASS이다.
- 별도 재현 가능 오류: 마지막 실습은 B200 질문인데 `mode='fixed'` 검색 필터와 정답 검사 모두 A100/1년/미지원 금지에 고정되어 있다. HTML은 이 B200 질문에 default/fixed를 비교하라고 한다.
- 수정: 질문별 기대 모델·판본·핵심 사실/청크를 인자로 받도록 한다. 필요한 근거가 전체 확보됐는지 먼저 검증하고, 그 후에 생성 오류를 분류한다. generation_misread fixture에는 p1+p2 정답 근거를 확실히 넣고 의도적 잘못된 선택을 분리한다. fixed는 질문 대상 필터를 사용하고 실제 주장별 citation도 검증한다. 실패를 프롬프트로 의도적으로 유도한 fixture임을 명시한다.

### F07 — P1 / 'Unit 03 vs Unit 05 기준선'이 실제 이전 구현이 아님

- 위치: `notebooks/unit-06/02_eval_dataset_and_baseline.ipynb` **cell 5, cell 6:17–끝**; HTML `unit-06/02-dataset-and-baseline.html:28,111–167`.
- 증거: `target_lcel_baseline`은 `similarity_search → llm.invoke` 수동 함수로 LCEL Runnable 파이프를 구성/재사용하지 않는다. 더 중요한 문제는 Unit05 앱의 대상 추출·결정적 모델/판본 필터·단일 문단 grade·k=2→4 구성을 버리고, 문서 전체를 LLM 한 번으로 grade하는 k=3→5 그래프를 새로 만든 것이다. 그러므로 이 결과로 “Unit05 CRAG의 Q03 과보류”를 설명할 수 없다.
- 수정: Unit03의 실제 체인과 Unit05의 실제 그래프 빌더를 공통 callable로 불러와 동일 평가 입출력 어댑터를 씌운다. 아키텍처 비교와 한 변수 실험을 구분하고 검색 설정 변경이 필요하면 명시한다. 새 간소화 구현을 유지하려면 별도 이름을 붙이고 Unit03/05 기존 시스템 측정이라는 문구를 제거한다. baseline 표를 실제 대상 함수로 다시 실행한다.

### F08 — P1 / 회귀/SHIP 판정이 근거성·개별 지표·예산·최종 게이트를 반영하지 않음

- 위치: U06 NB03 **cell 8:27** `classify_delta`; NB04 **cell 5:24** `make_decision_row`, **cell 7,9**; HTML `unit-06/03-controlled-experiment.html:75–163`, `04-ship-decision-regression.html:38–40,63–70`.
- 증거: NB03 저장 결과에 근거성 **1.000 → 0.750** 하락이 있지만 문항 판정은 정답/인용/보류 세 점수만 합산해 개선/유지를 표시한다. NB04 역시 개별 지표의 하락이 다른 지표 상승으로 상쇄되면 회귀가 사라진다. 지연·토큰은 출력만 하고 SHIP 조건에는 없다. 회귀/holdout 결과 이후 최종 승인 상태를 다시 계산하지 않는다.
- 실제 반례: ground_k2=1, ground_k5=0이고 다른 점수가 같으면 `유지 =`; 후보 점수가 같고 latency=9999초, tokens=999999라도 `SHIP (채택)`.
- 수정: 문항×지표별 개선/악화를 보여주고 근거성 및 핵심 문항 회귀를 별도 veto로 다룬다. 미리 정의한 품질·지연·토큰 한도를 코드에 넣고, dev 판단은 provisional로 표시한다. regression 및 holdout 결과까지 합쳐 최종 SHIP/HOLD를 산출한다. Q11의 의역 오탐은 판정 근거를 기록한 수동 심사로 처리하고, holdout을 보고 정답 표현을 튜닝한 뒤 같은 시험지로 재승인하지 않는다.

### F09 — P2 / 키워드 존재를 필수 조건 보존으로 과장

- 위치: U04 NB01 **cell 6** `audit_draft`, **cell 10,14**; NB06 **cell 4,6**; 앱 `apps/unit-04/01_workflow_inspector.py:67–77`; HTML `unit-04/01-prompt-chaining.html:128`, `06-workflow-streamlit.html:85–89`.
- 실제 반례: `audit_draft('- A100CARE 14일 침수 임의 분해 모두 무상수리 가능합니다.')` → **passed=True / 모든 항목 OK**. A100은 쿠폰 코드 일부에서 매칭되고, “침수·분해 모두 무상수리”라는 반대 정책도 통과한다. NB06 실제 2단계 출력은 제품 A100 대신 A100CARE만 있는데 A100:OK이고 HTML은 “완벽”이라고 한다.
- 추가: NB01 `run_prompt_chain(CUSTOM_REQUEST)`는 B200/180자/2불릿/금지어 최고 실험에도 A100/220자/3불릿 고정 audit을 반환한다.
- 수정: 문자열 탐지기는 의미 검증이 아닌 단순 신호라고 명확히 이름/문구를 제한한다. 제품명 경계, 정책 수치, 제외/허용 부정 관계를 검증할 명시적 기대 조건을 원입력과 함께 전달한다. 커스텀 실험의 audit 기준도 파라미터화하고, 추출 결과 자체를 정답 기준으로 삼아 누락을 숨기지 않는다. HTML의 “완벽/7개 통과”는 해당 검사 범위 내 결과로만 표현한다.

### F10 — P2 / gather 기본 동작을 '성공 결과가 전부 사라짐'으로 잘못 설명

- 위치: U04 NB03 **cell 9**; HTML `unit-04/03-parallelization.html:137–142`.
- 증거: 기본 gather는 첫 예외를 호출자에게 전파하지만 다른 task를 자동 취소/삭제하지 않는다. 이번 검토에서 `create_task(ok())`를 보관하고 `await gather(task,bad())` 예외를 잡은 뒤 `await task`를 실행해 **retained** 결과를 얻었다.
- 수정: “gather의 aggregate 반환을 받지 못하므로 결과 수집을 별도로 설계해야 한다”로 고친다. `return_exceptions=True`는 성공/실패를 모두 모으기 편한 방법임을 설명하고 cancellation과 구분한다. 현 부분 재시도 코드는 유지 가능하다.

### F11 — P2 / 동일 입력 중복 방지는 되지만 데이터셋 동기화·완전성은 보장하지 않음

- 위치: U06 NB02 **cell 4:5**; NB03 **cell 2** dataset exists 분기; NB04 **cell 2:40**, **cell 7 REG01 등록**; HTML `unit-06/02-dataset-and-baseline.html:76–97`.
- 확인된 PASS: NB02/NB04 함수에 가짜 클라이언트로 같은 문항을 두 번 등록하면 1건만 남는다(기본 순차 멱등성).
- 실패: 기존 ID의 질문/expected output이 바뀌어도 update 없이 재사용한다. 가짜 클라이언트에서 Q1 질문 old→corrected로 재등록했을 때 저장 질문은 **old**. NB03은 dataset 존재만 확인하고 부분 생성된 빈/7문항 셋도 “8문항 준비 완료”라고 출력한다. 실험 데이터 버전도 명시적으로 고정하지 않는다.
- 수정: 고정 example ID 또는 course ID 매핑으로 변경된 입력/정답을 update하고, 누락·중복·예상하지 않은 ID를 검증한다. NB03도 같은 ensure 함수를 쓰고 실제 개수/ID를 assert한다. 평가 시작 시 snapshot/version을 고정해 두 후보에 동일하게 사용한다. 같은 입력 재실행, 중단 후 복구, 같은 ID 정답 수정 세 경우를 가짜 클라이언트로 검증한다.

### F12 — P2 / 필수 HTML 하이라이트·입출력 카드 누락

- `web/pre-mid/unit-04/index.html:100–157` 부근: **code-hl 0, io-grid 0**. 작은 체이닝 코드와 입력 요청→중간 JSON/출력 카드를 추가한다.
- `web/pre-mid/unit-05/06-streamlit-graph-rag.html:137–149` 부근: **hl-red 0**. 예: “기대 경로 일치만으로 답변 정확성을 보장하지 않음” 경고에 빨강을 의미 있게 사용한다.
- `web/pre-mid/unit-06/index.html:77–115` 부근: **code-hl 0**. 최소 `evaluate(target, data=..., evaluators=...)` 예시에서 대상/데이터/평가 연결 줄을 강조한다.
- `web/pre-mid/unit-06/03-controlled-experiment.html:45–69` 부근: **io-grid 0**. 입력 카드에는 고정 설정과 k=2/5 차이, 출력 카드에는 실제 정답/인용/보류/근거성/시간/토큰 변화와 해석을 둔다.
- 기준: 가이드는 index 페이지 예외를 두지 않았고 작업 지시도 every HTML을 요구한다. 나머지 페이지는 네 색상·code-hl·io-grid가 모두 존재하며 하이라이트가 개념/API/판단/주의사항에 배치되어 있다.

### F13 — P3(첫 셀 규약) / P2(Chroma 격리 규약)

- 가이드 §3.1의 `get_data_dir` 첫 코드 셀 import 누락: U04 **NB03, NB04, NB05, NB06 각각 cell 2**; U05 **NB02, NB03, NB04, NB05 각각 cell 2**. 모두 load_course_env 호출은 있으므로 현재 경로 로드가 깨진다는 주장은 아니다. 규정된 공통 import로 통일한다.
- 가이드 §3.5는 노트북마다 전용 Chroma 하위 폴더를 요구한다. 현재 U05 **NB04 cell 2, NB05 cell 2, NB06 cell 2**는 모두 `chroma_u05_manuals`; U06 **NB01–04 각각 cell 2**는 모두 `chroma_u06_manuals`를 공유한다.
- 수정: 공통 로더/자료 규격 재사용은 유지하면서 `chroma_u05_04`, `chroma_u05_05`, `chroma_u05_06`, `chroma_u06_01` …처럼 저장 경로를 분리한다. NB06은 `build_crag_graph(persist_name=...)` 인자를 이미 지원한다. U06 통제 실험 두 arm은 **같은 노트북 내 같은 불변 색인**을 쓰고, 노트북 사이 동일성은 문서/청크/설정 fingerprint로 검증한다. 공유 경로가 의도된 예외라면 공유 가이드 담당자의 명시적 규약 정리가 필요하다.

### F14 — P2 / 개념 primer의 과도한 단정 4곳

1. `web/pre-mid/unit-05/index.html:60–61,101–104`: LCEL을 한 방향 직선만 가능한 도구로 단정한다. “이전 단원에서 만든 LCEL 체인은 직선이며, 상태 지속성과 순환 제어를 그래프로 관리하려고 LangGraph를 도입한다”로 범위를 좁힌다. LCEL의 분기/병렬 합성을 부정하지 않는다.
2. `web/pre-mid/unit-05/03-messages-checkpointer-threads.html:33,37,85`, NB03 **cell 3/5**: add_messages를 단순 append로만 설명하고 thread_id만으로 사용자 격리가 완벽하다고 단정한다. 같은 message ID 업데이트는 교체된다는 작은 예와 InMemorySaver의 프로세스 수명 한계를 추가한다. thread_id는 상태 식별자이며 사용자 인증/접근 제어를 대신하지 않는다고 구분한다. 현재 두 thread의 저장 분리 실습 자체는 정상이다.
3. `web/pre-mid/unit-06/index.html:33–34`: 일반 소프트웨어는 모두 결정적이며 `assert add(2,3)==5` 한 줄 통과면 배포해도 안심이라는 설명은 잘못된 테스트 교육이다. 순수 함수의 결정적 예시라는 범위를 명시하고 경계/오류/통합 사례는 여전히 필요하다고 고친다.
4. `web/pre-mid/unit-06/03-controlled-experiment.html:39–41`: 단일 실행에서 “점수 변화 100% k 효과”를 확신할 수 없다. 모델 생성/심사와 네트워크 지연 변동이 존재한다. 가설/관측으로 표현하고 같은 고정 데이터 버전에 반복·순서 교차 실행하여 분산을 보고하도록 한다. 0.017초 차이를 안정적 속도 향상으로 해석하지 않는다.

### F15 — P2 / HTML grade 예제가 판정 로그를 전혀 저장하지 않음

- 위치: `web/pre-mid/unit-05/04-retriever-node-grading.html:71–89`.
- 문제: `logs=[]`를 만들고 `reason`을 계산하지만 `logs.append(...)` 없이 빈 grade_logs를 반환한다. 그대로 복사하면 각 후보가 왜 탈락했는지 볼 수 없다. 대응 노트북에는 append가 있어 HTML 발췌에서 빠진 것이다.
- 수정: source/model/version/page/passed/reason을 넣는 append를 코드 예시에 포함한다. 생략본이라면 생략 지점과 전체 구현 위치를 명시하되, 정상 반환 필드처럼 빈 로그를 돌려주지 않는다.

### F16 — P3 / 회귀 실패 재현 설명과 저장된 실제 검색 위치가 불일치

- 위치: `notebooks/unit-06/04_adoption_decision_and_regression.ipynb` **cell 6 마지막 번호 목록 1번** vs **cell 7 출력**.
- 문제: 설명은 k=1이 p1 사양표만 가져온다고 하지만 실제 출력은 p2를 가져오고 보류한다. HTML:102는 p2로 정정되어 있어 노트북 설명과 불일치한다.
- 수정: 검색된 실제 청크 본문/ID를 출력해 p2 내 어떤 청크에서 핫스팟 제한이 빠졌는지 보여주고 설명을 맞춘다. 페이지가 같다고 필요한 조항이 같은 청크에 있다는 뜻이 아님을 직접 설명하면 좋은 교육 사례가 된다.

## 5. 수정 후 재검증 기준

1. F01/F02의 부정 예제가 실패하고 정상 인용/정상 응답은 통과해야 한다. 변경한 평가자로 baseline/통제/회귀/holdout 표의 출처를 다시 명확히 기록한다.
2. U04 반품 누락 정보가 주문번호로 잡히며, U05 Q04가 마이크 지원과 보증 1년 양쪽에 근거를 제시해야 한다. 판본 날짜 경계도 확인한다.
3. U06 기준선 callable이 실제 Unit03/05 구현으로 연결됐는지 확인한다. 실험 식별자·대상 설정·dataset version·색인 fingerprint를 기록해 표와 실행을 연결한다.
4. SHIP은 지표별 회귀, 근거성, 지연/토큰 한도, regression/holdout 최종 판정까지 반영해야 한다. 결과를 미리 SHIP으로 정해 놓고 가르치지 않는다.
5. 노트북을 저자가 실행해 저장한 뒤 16개 오류 0건 및 실제 출력과 HTML 표 일치를 다시 확인한다. 예전 정상 출력이 현재 수정 소스를 증명한다고 취급하지 않는다.
6. 브라우저 환경 복구 후 **19개 전 페이지**를 데스크톱/모바일에서 확인한다: 좌우 IO 카드, 4색/코드 강조, 표·코드 가로 스크롤, SVG 겹침/잘림, 현재 목차, 이전/다음, 다크 모드, 하이라이트 집중, 복사 버튼. 앱은 Unit04 세 패턴과 Unit05 세 경로를 실제 클릭하고 기대 결과를 캡처한다. 현재 보고서는 이 단계의 합격을 주장하지 않는다.
