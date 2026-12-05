# V2 Part 2 출력·해설 정정 최종 재검증 — Units 04·05·06

**최종 판정: PASS. O01–O09 모두 해결되었으며 요청 범위의 남은 수정 사항은 없다.** 잘못된 모델 출력이 정상 답변으로 바뀐 것은 아니다. 해당 출력을 숨기지 않고 실패 사례로 제시하며, assertion·분류·출처 부착의 보장 범위를 구분하도록 교육 설명이 정정되었다. 기존 F01–F08·F04-R1/R2·C01 계약도 유지된다.

검토일: **2026-11-27 (KST)**. 대상은 Part 2 HTML 37개(본문 34개+index 3개), 노트북 34개, 앱 2개 및 공용 참조다. 직전 출력 검수 이후 변경 파일은 HTML 8개와 노트북 1개이며, 해당 노트북은 주석 한 줄만 바뀌었다. `.venv/bin/python`으로 검수했고 **이 보고서만 수정**했다. Unit 01 병렬 작업은 스냅샷 범위에서 제외했다.

## 1. O01–O09 해결 확인

아래 위치는 현재 파일 기준이다. 노트북 cell은 1부터 센 실제 셀 순서다.

| 항목 | 판정 | 현재 수정 위치 | 확인 결과 |
|---|---|---|---|
| O01 본문 오인용 누락·차단 과장 | **PASS** | `web/pre-mid/unit-05/12-abstain-node-and-full-crag.html:190,207`; `notebooks/unit-05/12_abstain_node_and_full_crag.ipynb:429` | 저장 Q04 답변의 존재하지 않는 4쪽 인용 줄이 복원됐다. 하단 출처 목록 부착이 본문 인용까지 검증하지 않는다는 설명 및 후속 Unit 06 검증 필요성이 명시됐다. 노트북 주석도 같은 범위로 정정됐다. |
| O02 LLM 판정 사유 편집 | **PASS** | `web/pre-mid/unit-05/10-evidence-grading-node.html:195–210` | Cell 10의 출력 전체가 공백 정규화 후 저장 출력과 일치한다. [1] 가능성 추측 및 [3] 반품/보증 혼동을 그대로 싣고 집합 SUFFICIENT와 개별 사유 정확성을 구분한다. |
| O03 AMBIGUOUS 답변 누락 | **PASS** | `web/pre-mid/unit-05/12-abstain-node-and-full-crag.html:225–253` | Cell 12의 모든 비어 있지 않은 저장 출력 행이 HTML에 존재한다. 월 미상에서 14일만 답한 결과와 수령일 미상 상태의 9월 7일 계산을 모두 복원했다. 해설·입출력 카드가 관측 실패와 실무 보강 목표를 구분한다. |
| O04 Semaphore와 429 | **PASS** | `web/pre-mid/unit-04/05-python-async-for-llm.html:250` | 동시성 제한의 역할을 폭주 완화로 한정하고 RPM/TPM 및 429 백오프를 별도 제어로 명시한다. |
| O05 구조화 출력 스키마 전송 | **PASS** | `web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html:114` | JSON Schema를 `text.format`으로 전달한다고 정정했다. 789토큰을 전체 입력 실측값으로 소개하며 시스템 프롬프트 자동 삽입이라는 잘못된 설명은 제거됐다. |
| O06 snapshot_hash 보장 범위 | **PASS** | `web/pre-mid/unit-06/04-golden-dataset-design.html:190` | 문항·참조 정답 페이로드 추적에 한정하고 평가자·Judge·색인·실행 설정의 별도 대조를 요구한다. 해시 단독으로 공정성을 수학적으로 보증한다는 표현은 제거됐다. |
| O07 인용 구분자 수 | **PASS** | `web/pre-mid/unit-06/05-rule-based-evaluators.html:130` | 파이프 3개·필드 4개로 정정되어 실제 parser 계약과 일치한다. |
| O08 단일 실험 인과 과장 | **PASS** | `web/pre-mid/unit-06/08-controlled-experiment.html:107` | 이번 관측의 유력한 설명으로 한정하고 모델 변동을 고려한 반복 실행을 안내한다. |
| O09 토큰 선형 증가 표현 | **PASS** | `web/pre-mid/unit-06/02-tags-metadata-and-filtering.html:340` | 866→1,312→1,418을 관측된 증가로 설명하며 청크·생성 길이에 따른 증가폭 변화를 명시한다. |

### O01–O03의 원본 보존과 검증 한계

- Q04의 잘못된 4쪽 출처 줄은 대응 노트북 cell 10에 저장된 문장과 일치한다. 실제 `generate` 함수를 추출하고 모델 반환만 99쪽 인용으로 대체한 오프라인 반례에서도 본문 오인용과 정상 하단 출처가 함께 남는다. 새 해설은 이 동작을 정확히 한계로 설명한다.
- 복원된 본문 인용을 Unit 06의 `citation_accuracy`에 넣으면 0점이다. 원래 `모델=A100`·`판본=v2.0` 접두사를 가진 형식도 엄격 계약에서 거부되며, 이를 허용 형식으로 정규화한 별도 대조에서도 최대 3쪽을 넘는 **4쪽** 때문에 0점을 받는다. 정상 출처를 뒤에 추가해도 잘못된 본문 인용은 통과하지 않는다.
- O02의 원문 사유와 O03의 날짜 출력은 자동 문자열 대조와 직접 읽기를 함께 수행했다. 노트북의 PASS 배너는 저장된 실행 결과이므로 보존하되, 새 해설은 그 assertion이 자연어 답변 전체의 정확성을 검증하지 않는다고 분명히 설명한다.
- `12_abstain_node_and_full_crag.ipynb:429`의 새 주석을 메모리 내에서 이전 주석으로 되돌려 SHA-256을 계산하면 직전 검수 해시와 정확히 일치한다. 따라서 실행 코드·출력·메타데이터는 변경되지 않았고 재실행이 필요한 코드 수정은 없었다.

## 2. 형식·실행·기존 계약 회귀

| 검사 | 판정 | 이번 증거 |
|---|---|---|
| 출력·해설 보강 | PASS | 본문 34/34, `.nb-output` 114개·`.output-note` 114개, 레슨당 3–4쌍 유지 |
| HTML / COURSE_NAV / data-page | PASS | Unit 04=12, 05=14, 06=11, 총 37개 1:1 대응 |
| 필수 클래스·태그 | PASS | 37/37의 9종 필수 클래스 유지, 태그 스택 불일치/미닫힘/원시 `<` 이상 0 |
| 로컬 링크·JS | PASS | href/src 117개 broken 0, 동일 페이지 fragment 오류 0, `node --check` 통과. 메뉴·자산 변경 없음 |
| 노트북 형식 | PASS | 34/34 JSON·nbformat·AST·cell 2 환경 helper·마지막 실험절 통과, TODO 0 |
| 저장 실행 | PASS | 코드 셀 243/243 execution_count 존재, error output 0 |
| Chroma·앱 | PASS (검토 범위) | 12개 사용 노트북의 격리 persist 유지, 앱 2개 compile 통과. 앱은 이전 import 검증 당시와 해시 동일 |
| PNG | PASS | 5/5 PNG 검증 및 1400×980 확인, 이전 직접 시각 검수 이후 파일·캡션 페이지 변경 없음 |
| F01·기존 기본 교육 계약 | PASS | required_ids·unresolved_failures 기반 fail-closed, missing_info·async/await·시행일·Q04 근거 집합 보존. 관련 실행 코드의 해시 동일 |
| F02·F03 엄격 인용/혼합 보류 | PASS | 06-05 코드 셀 8개 네트워크 차단 상태 재실행, 인용14·보류13종 및 공용 suite 통과 |
| F04-R1 원시 예산 비교 | PASS | 공용 경계 suite 재실행: Dev/Holdout 2001tok·4.001s 1건 및 Holdout kw=.999 모두 HOLD; 정확한 경계 양성 대조 통과 |
| F04-R2 안전한 최종 표 | PASS | 실제 06-10 결과 처리 코드에 REG01 누락·Q11 한 행·둘 모두 부분·빈 입력 주입 → 예외 없이 FINAL_HOLD 4행 표와 HTML 생성. 정상 입력 FINAL_SHIP |
| F04 완전성·F05 면제 제거 | PASS | 공용 코드 동일, 경계·부분 결과 방어 재실행 및 사후 자동 면제 없는 설명 유지. 이전 141종 입력 변이 증거 유지 |
| F06 recursion_limit | PASS | 05-05의 langgraph 1.2.24·내부 10007·명시적 super-step 상한 설명과 출력 보존 |
| F07 기산점 구분 | PASS | 06 index의 수령일부터 14일/구입일부터 14일 대비 유지. 05-12의 잘못된 날짜 출력은 O03에서 실패 사례로 명시 |
| F08 분할 분리 | PASS | 06-05 HTML 및 전체 notebook JSON에서 Q09/Q10/Q11/Q12/EX_Q11/클라우드 자동 백업 각각 0건, 마지막 실험 Dev/합성 fixture 유지 |
| C01 지표별 모순 | PASS | 로컬·공용 평가자 양쪽에서 아래 네 대조가 설명과 일치 |

| C01 입력 | keyword | citation | abstain |
|---|---:|---:|---:|
| 보류 문항, 빈 답변, True | 0.0 | 0.0 | 0.0 |
| 보류 문항, 표준 보류 본문, False | 0.0 | 1.0 | 0.0 |
| 응답 가능 문항, 일반 정답·정상 인용, True | 1.0 | 1.0 | 0.0 |
| 같은 일반 정답, False | 1.0 | 1.0 | 1.0 |

**실행 범위:** 243/243은 저장 기록 검사다. 전체 API 노트북을 새로 실행하지 않았다. 이번에는 06-05의 8개 코드 셀, 실제 06-10의 결과 처리·표 생성 경로(SDK 결과 대역), 공용 경계 suite 및 결정적 반례를 메모리 내 실행했다. OpenAI SDK의 `responses.parse()` 요청은 mock HTTP transport로 검사하여 `instructions` 보존 및 `text.format` 스키마 전송을 재확인했다. 실제 LLM 호출·LangSmith 업로드·Chroma 재색인은 하지 않았다.

## 3. Streamlit 캡처 증거 유지

아래 PNG와 캡션/앱은 직전 검수 이후 해시가 동일하다. 이번에는 파일·PNG 디코딩을 다시 검사했고 직접 시각 대조는 직전 검수의 증거를 유지한다. 새 브라우저 실행·캡처를 수행했다고 주장하지 않는다.

| PNG (`web/assets/images/screenshots/`) | 판정 | 유지되는 화면 대조 증거 |
|---|---|---|
| `u04-11-workflow-inspector-chaining.png` | PASS | Step 3 누락, 3단계·5600ms·834/183토큰, Step 1 JSON·4개 초록 신호 |
| `u04-11-workflow-inspector-eval-loop.png` | PASS | max_iters_reached 3/3, 6단계·9919ms·2226/444토큰, 98자 초안·FAIL 65/100 |
| `u05-13-langgraph-crag-overview.png` | PASS | 3개 시나리오, 자유 입력, 재시도 기본 1, Mermaid 구조 소스 표시 |
| `u05-13-langgraph-crag-rewrite.png` | PASS | 침수 질문, A100/v2.0, 재시도 1회, 7노드 경로, 3쪽 근거·유상 수리 |
| `u05-13-langgraph-crag-abstain.png` | PASS | 노란 보류, iOS/구독료 미확보, abstain_response, 채택 0·R1 FAIL |

Mermaid는 캡처에서 도형 대신 구조 소스 코드로 표시된다. Unit 04 캡처와 노트북은 별도 실행이므로 실측 시간이나 종료 사유가 다를 수 있다. 전체 UI 상호작용 및 원격 실행 이력은 이번 검수 범위가 아니다.

## 4. 파일별 PASS/FAIL 행렬

HTML의 형식/링크 열은 NAV·data-page·9종 클래스·태그·로컬 링크를 포함한다. 출력/해설 수는 실제 클래스 개수다. 내용 판정은 이번 추가 출력과 해설 대조 범위이며, index는 기존 계약 회귀 범위다.

| HTML (`web/pre-mid/` 이하) | 출력/해설 | 형식/링크 | 내용 |
|---|---:|---|---|
| `unit-04/01-single-call-vs-prompt-chaining.html` | 3/3 | PASS | PASS — O05 해소 |
| `unit-04/02-chaining-intermediate-debugging.html` | 4/4 | PASS | PASS |
| `unit-04/03-routing-classification.html` | 3/3 | PASS | PASS |
| `unit-04/04-routing-clarification-and-dispatch.html` | 3/3 | PASS | PASS |
| `unit-04/05-python-async-for-llm.html` | 4/4 | PASS | PASS — O04 해소 |
| `unit-04/06-parallelization-and-partial-retry.html` | 3/3 | PASS | PASS |
| `unit-04/07-orchestrator-dynamic-planning.html` | 3/3 | PASS | PASS |
| `unit-04/08-workers-execution-and-synthesis.html` | 3/3 | PASS | PASS |
| `unit-04/09-evaluator-optimizer-loop.html` | 3/3 | PASS | PASS |
| `unit-04/10-stopping-conditions-and-guardrails.html` | 3/3 | PASS | PASS |
| `unit-04/11-streamlit-workflow-inspector.html` | 3/3 | PASS | PASS |
| `unit-04/index.html` | N/A (index) | PASS | PASS |
| `unit-05/01-state-schema-and-typeddict.html` | 3/3 | PASS | PASS |
| `unit-05/02-nodes-edges-first-graph.html` | 3/3 | PASS | PASS |
| `unit-05/03-reducers-overwrite-vs-append.html` | 3/3 | PASS | PASS |
| `unit-05/04-conditional-edges.html` | 3/3 | PASS | PASS |
| `unit-05/05-loops-and-termination.html` | 3/3 | PASS | PASS |
| `unit-05/06-messages-state-and-reducer.html` | 3/3 | PASS | PASS |
| `unit-05/07-checkpointer-and-threads.html` | 3/3 | PASS | PASS |
| `unit-05/08-retriever-node-integration.html` | 3/3 | PASS | PASS |
| `unit-05/09-target-resolution-and-metadata.html` | 3/3 | PASS | PASS |
| `unit-05/10-evidence-grading-node.html` | 3/3 | PASS | PASS — O02 해소 |
| `unit-05/11-query-rewrite-and-retry.html` | 3/3 | PASS | PASS |
| `unit-05/12-abstain-node-and-full-crag.html` | 3/3 | PASS | PASS — O01, O03 해소 |
| `unit-05/13-streamlit-graph-path-app.html` | 3/3 | PASS | PASS |
| `unit-05/index.html` | N/A (index) | PASS | PASS |
| `unit-06/01-langsmith-setup-and-first-trace.html` | 4/4 | PASS | PASS |
| `unit-06/02-tags-metadata-and-filtering.html` | 4/4 | PASS | PASS — O09 해소 |
| `unit-06/03-failure-trace-a-vs-b-diagnosis.html` | 4/4 | PASS | PASS |
| `unit-06/04-golden-dataset-design.html` | 4/4 | PASS | PASS — O06 해소 |
| `unit-06/05-rule-based-evaluators.html` | 4/4 | PASS | PASS — O07 해소 |
| `unit-06/06-llm-as-judge-groundedness.html` | 4/4 | PASS | PASS |
| `unit-06/07-baseline-lcel-vs-langgraph.html` | 4/4 | PASS | PASS |
| `unit-06/08-controlled-experiment.html` | 4/4 | PASS | PASS — O08 해소 |
| `unit-06/09-ship-hold-decision-gate.html` | 4/4 | PASS | PASS |
| `unit-06/10-regression-registration-and-midterm-bridge.html` | 4/4 | PASS | PASS |
| `unit-06/index.html` | N/A (index) | PASS | PASS |

노트북은 **형식·저장 실행·HTML 대조의 원본**으로 검사했다. 오류 없는 저장 실행을 답변 품질의 전면 PASS로 해석하지 않는다. O01–O03의 잘못된 모델 출력은 실제 저장된 내용이며, 수정 보고서에서는 그 관측 결과를 보존해야 한다.

| Notebook (`notebooks/` 이하) | 형식·환경·실험절 | 저장 실행/오류 | Chroma | 출력 참고 |
|---|---|---:|---|---|
| `unit-04/01_single_call_vs_prompt_chaining.ipynb` | PASS | 8/8 / 0 | N/A | 원본 대조 완료 |
| `unit-04/02_chaining_intermediate_debugging.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-04/03_routing_classification.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-04/04_routing_clarification_and_dispatch.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-04/05_python_async_for_llm.ipynb` | PASS | 8/8 / 0 | N/A | 원본 대조 완료 |
| `unit-04/06_parallelization_and_partial_retry.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-04/07_orchestrator_dynamic_planning.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-04/08_workers_execution_and_synthesis.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-04/09_evaluator_optimizer_loop.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-04/10_stopping_conditions_and_guardrails.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-04/11_streamlit_workflow_inspector.ipynb` | PASS | 6/6 / 0 | N/A | 원본 대조 완료 |
| `unit-05/01_state_schema_and_typeddict.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-05/02_nodes_edges_first_graph.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-05/03_reducers_overwrite_vs_append.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-05/04_conditional_edges.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-05/05_loops_and_termination.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-05/06_messages_state_and_reducer.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-05/07_checkpointer_and_threads.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-05/08_retriever_node_integration.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-05/09_target_resolution_and_metadata.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-05/10_evidence_grading_node.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 사유·실패 해설 일치 (O02 해소) |
| `unit-05/11_query_rewrite_and_retry.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-05/12_abstain_node_and_full_crag.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 오류·실패 해설 일치 (O01/O03 해소) |
| `unit-05/13_streamlit_graph_path_app.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-06/01_langsmith_setup_and_first_trace.ipynb` | PASS | 8/8 / 0 | N/A | 원본 대조 완료 |
| `unit-06/02_tags_metadata_and_filtering.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-06/03_failure_trace_a_vs_b_diagnosis.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-06/04_golden_dataset_design.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-06/05_rule_based_evaluators.ipynb` | PASS | 8/8 / 0 | N/A | 원본 대조 완료 |
| `unit-06/06_llm_as_judge_groundedness.ipynb` | PASS | 7/7 / 0 | N/A | 원본 대조 완료 |
| `unit-06/07_baseline_lcel_vs_langgraph.ipynb` | PASS | 8/8 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-06/08_controlled_experiment.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-06/09_ship_hold_decision_gate.ipynb` | PASS | 7/7 / 0 | PASS (개별 persist) | 원본 대조 완료 |
| `unit-06/10_regression_registration_and_midterm_bridge.ipynb` | PASS | 8/8 / 0 | PASS (개별 persist) | 원본 대조 완료 |

| 앱 / 공용 참조 | 판정 | 근거 |
|---|---|---|
| `apps/unit-04/01_workflow_inspector.py` | PASS | compile·기존 import 증거, PNG 2장 UI 일치 |
| `apps/unit-05/01_langgraph_rag_app.py` | PASS | compile·기존 import 증거, PNG 3장 UI 일치 |
| `src/langchain_lecture/eval_utils.py` | PASS (기존 계약) | 동일 소스, 평가자·원시 경계·최종 표 회귀 실행; 해시 보증 설명 O06의 참조 원본 |
| `src/langchain_lecture/rag_baseline.py` / 환경 유틸리티 | PASS (참조 범위) | 직전 PASS 해시 동일 |
| `data/eval/rag_golden_dataset.json` / manifest | PASS (참조 범위) | 동일 해시 및 Dev8/Regression9/Holdout4 계약 유지 |
| `web/assets/js/app.js` / `web/assets/css/style.css` | PASS | NAV·구문·추가 클래스 스타일 및 링크 확인 |
| `web/assets/images/screenshots/` PNG 5개 | PASS | 파일·디코딩·크기·직접 시각 대조 |


## 5. 스냅샷 및 마감

시작/종료 SHA-256 범위는 Part 2 HTML·노트북·앱 및 `web/assets/` **100개 파일**이다. 검수 중 변경·추가·삭제 0건이며 병행 중인 Unit 01은 제외했다. 공용 소스/평가 데이터 5개도 직전 검수 해시와 동일하다. 원격 CSS·폰트 HTTP는 이번에 재조회하지 않았다.

재현 증거: `/tmp/v2-review-part2-o-final/`의 `audit.json`, `structure.json`, `closure.py`·`closure.json`, `probes.py`·`probes.json`, `delta.py`·`delta.json`, `hashes.json` 및 `closing.json`. 핵심 판정은 임시 파일 보존 여부와 무관하게 위 표와 설명에 기록했다.

**O01–O09 및 기존 F/C 수정 계약을 모두 해결 상태로 닫는다.** 이번 PASS는 실행 출력의 충실한 제시, 기술 설명의 보장 범위 및 형식·회귀 검증에 대한 판정이다. 교재에 실패 사례로 남겨 둔 모델 답변까지 정답으로 승인하거나 미래 모델 응답을 보증하는 의미는 아니다.
