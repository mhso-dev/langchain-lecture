Verdict: PASS

# V8 전 구간 교육공학 정련 독립 QA — 수리 후 재검증

- 검증일: 2026-11-28 (Asia/Seoul)
- 대상: `/Users/mhso/working/lecture/langchain-lecture`의 수리 완료 후 현재 산출물.
- **현재 결함: P0 0건 / P1 0건 / P2 0건. 기존 P1-01~P1-05 모두 해소.**
- 이번 범위: 수리 항목과 132강 전체 코드·출력 정합성, 160 HTML/132 NB/24 SVG 전역 정적 회귀, 지정된 4개 실행 게이트, 소스 해시 보존 및 임시 산출물 정리.
- 보고서 외 저장소 파일 수정 없음. 이 보고서의 셀 번호는 **마크다운을 포함한 물리 셀 순서, 1부터 시작**한다.

## 1. 기존 P1 5건 수리 재검증

| 이전 ID | 이전 결함 | 현재 독립 확인 결과 | 상태 |
|---|---|---|---|
| P1-01 | 비공개 `._collection` 11파일·18곳 | `web/`, `notebooks/`, `src/`에서 비공개 심볼 3종과 QA 태그 5종을 전수 재검색, 모든 패턴 0건; 수리된 8개 Chroma 강의의 HTML 코드·출력도 NB와 일치 | **해소** |
| P1-02 | 04-07 스키마·clamp_plan 반환 계약·출력 차이 | HTML 45/76/111/197/251행 코드가 NB 셀 4/6/8/10/12와 각각 전체 텍스트 동일; `complexity`, `max_workers`, 상한 검증과 출력 문자열 포함; 5개 출력도 모두 동일 | **해소** |
| P1-03 | 04-08 실패 주입·합성기 반환형·프롬프트 차이 | HTML 45/124/183/271/343행 코드가 NB 셀 6/8/10/12/14와 동일; 실패 인자·503 분기·튜플 반환·instructions/input 포함; 5개 출력 동일 | **해소** |
| P1-04 | 05-04 분류기 지침과 Field 설명 차이 | HTML 50/131/200/231/347행이 NB 셀 4/6/12/8/10과 동일; 분류기 상세 프롬프트·필드 설명 복원 포함; 5개 출력 동일 | **해소** |
| P1-05 | 05-13 미표시 출력 요약·재작성 및 출력 코드 차이 | HTML 83/112/205/301/338행이 NB 셀 2/4/6/8/10과 동일; Mermaid·개별 평가 로그·출처 목록을 포함한 5개 stream 출력 전부 동일 | **해소** |

확인 대상 경로:

- `web/pre-mid/unit-04/07-orchestrator-dynamic-planning.html` ↔ `notebooks/unit-04/07_orchestrator_dynamic_planning.ipynb`
- `web/pre-mid/unit-04/08-workers-execution-and-synthesis.html` ↔ `notebooks/unit-04/08_workers_execution_and_synthesis.ipynb`
- `web/pre-mid/unit-05/04-conditional-edges.html` ↔ `notebooks/unit-05/04_conditional_edges.ipynb`
- `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` ↔ `notebooks/unit-05/13_streamlit_graph_path_app.ipynb`

`전체 텍스트 동일`은 의미가 비슷하다는 판정이 아니다. HTML 엔티티 복원·code-hl 태그 제거·문자열 바깥 공백 제거 후 코드의 주석·문자열·프롬프트·내부 개행까지 같은지 직접 비교했다. 이번에는 정확히 매칭되지 않는 코드를 단순 동작 동등성이나 부분 발췌로 통과시킨 예외가 없다.

### 비공개 심볼·내부 QA 태그

| 전수 검색 패턴 | web | notebooks | src | 합계 |
|---|---:|---:|---:|---:|
| `._collection` | 0 | 0 | 0 | 0 |
| `_internal._config` | 0 | 0 | 0 | 0 |
| `_resolve_tracing_mode` | 0 | 0 | 0 | 0 |
| 단어 경계 `F02/F03/R01/R05/R06` | 0 | 0 | 0 | 0 |

소스 텍스트와 NB JSON 원문 전체를 검사했다. 바이너리 및 `__pycache__`는 제외했으며, 보고서 자신의 과거 결함 설명은 검색 대상 밖이다.

### Chroma 관련 수리 8강

| 강의 | NB 코드와 정확히 일치하는 실습 블록 | NB stream과 정확히 일치하는 출력 | 비고 |
|---|---:|---:|---|
| Unit 03-10 FAISS 비교 | 5/5 | 5/5 | PASS |
| Unit 03-12 판본·출처·보류 | 4/4 | 4/4 | PASS |
| Unit 03-13b 하이브리드·RRF | 4/4 | 4/4 | PASS |
| Unit 03-14 FlashRank | 4/4 | 4/4 | PASS |
| Unit 08-02 Retriever·DB 도구 | 4/4 | 4/4 | PASS |
| Unit 08-03 ToolNode·create_agent | 4/4 | 4/4 | PASS |
| Unit 08-11 서브에이전트 | 5/5 | 5/5 | PASS |
| Unit 09-01 pgvector·Chroma | 4/4 | 4/4 | 별도 설명용 where/SQL 비교 그림 2블록은 실습 셀 대조 제외 |

## 2. 전역 정적 무결성 회귀

| 항목 | 현재 실측 | 판정 |
|---|---|---|
| HTML 수 | **160 = 홈 1 + pre-mid 88 + post-mid 71** | PASS |
| COURSE_NAV | **160항목**, 디스크 누락·초과·중복 모두 0 | PASS |
| body[data-page] | 160파일 모두 실제 경로와 일치 | PASS |
| `node --check web/assets/js/app.js` | 종료 코드 **0** | PASS |
| href/src 내부 상대·루트 경로 | **714개** 전수 확인, 깨진 파일 대상 0 | PASS |
| 태그 스택 | **160/160** 균형, 잘못된 닫기·미종결 0 | PASS |
| code-hl | **1,636개** span, 내부 실제 개행 0 | PASS |
| Unit 12 agent-tabs | 13페이지, 총 **13그룹**, 각 claude/codex/agy 3버튼·3패널 대칭 | PASS |
| 노트북 수 | **132 = 전반부 81 + 후반부 51** | PASS |
| 노트북 코드 실행 메타데이터 | **921개** 비어 있지 않은 코드 셀; execution_count=None 0 | PASS |
| error 출력 | **0건** | PASS |
| `.ipynb_checkpoints` | **0개** | PASS |
| SVG XML | **24/24** ElementTree.parse 성공 | PASS |

상대 링크는 해당 HTML 디렉터리 기준, `/`로 시작하는 경로는 `web/` 기준으로 검사했다. query/fragment는 파일 경로 검사에서 분리했다. 태그 검사는 void/self-closing 태그를 제외한 HTMLParser 스택 방식이며, 브라우저 화면 배치 검사와는 구별한다.

## 3. 132강 전체 HTML ↔ NB 전수 대조

정규 강의 HTML 132개를 같은 unit과 파일명 `-`→`_` 변환으로 대응시켰다. Unit 개요(index), 가이드, Unit 12는 정규 NB 대응 대상에서 제외했다. 대상 NB 누락 0, 중복 매핑 0이다.

### 집계

| 코드 블록 분류 | 현재 개수 | 결과 |
|---|---:|---|
| **실제 실습 코드 → NB 코드 셀 전체 일치** | **577/577** | **100% 일치** |
| 입력/출력 설명 그림·예시 traceback | 137 | 명시적 설명용 예시로 분리 |
| 외부 앱 구조 발췌 | 3 | NB 셀 직접 전재 대상 아님 |
| Bash 터미널 명령 | 3 | 터미널 실행 안내로 분리 |
| 실제 code-drift / 미분류 블록 | **0 / 0** | PASS |
| 출력 제외 전체 pre 블록 | **720** | 577 + 137 + 3 + 3 |
| **nb-output-pre → NB stream 전체 일치** | **576/576** | **100% 일치** |
| 미표시 재작성·요약 출력 | **0** | PASS |

원래 실패 판정 당시의 557개 코드/562개 출력 완전 일치에서 **현재 577개 코드/576개 출력 완전 일치**로 증가했다. 예전의 코드 부분 발췌·f-string 서식 차이·빈 줄 생략·미표시 요약 출력 예외는 현재 남아 있지 않다. 설명용 그림 등 143블록을 실습 577개에 섞어 720개 전부 NB 셀이라고 주장하지 않는다.

추가로, HTML에서 정확히 매칭되는 실습 코드 바로 다음의 출력이 **동일 NB 셀의 stream**인지 대조했으며, 서로 다른 셀에 잘못 연결된 쌍은 0건이었다. NB 안내 배지의 경로도 확인했으며, Unit 04-11 배지는 NB 경로 뒤에 대응 앱 경로를 함께 기재한 정상 사례였다.

### 132강 파일별 결과

`실습/전체`의 분모는 출력용 pre를 제외한 모든 pre다. 분자 외 나머지는 표 아래 예외 목록에서 설명용 그림/외부 앱/터미널로 분류했다. 출력은 각 블록에서 stream 문자열 전체가 일치한 수이다. NB는 같은 unit에서 HTML 파일명 `-`를 `_`로 바꾼 `.ipynb`다.

| HTML 경로 | NB 코드 셀 | 실습 일치/전체 | 출력 일치/전체 | 결과 |
|---|---:|---:|---:|---|
| `web/pre-mid/unit-01/01-variables-and-types.html` | 8 | 4/7 | 4/4 | PASS |
| `web/pre-mid/unit-01/02-strings-and-formatting.html` | 8 | 4/7 | 4/4 | PASS |
| `web/pre-mid/unit-01/03-lists-and-tuples.html` | 8 | 5/9 | 5/5 | PASS |
| `web/pre-mid/unit-01/04-dicts-and-sets.html` | 8 | 4/7 | 4/4 | PASS |
| `web/pre-mid/unit-01/05-reference-vs-copy.html` | 8 | 4/6 | 4/4 | PASS |
| `web/pre-mid/unit-01/06-conditionals.html` | 8 | 4/7 | 4/4 | PASS |
| `web/pre-mid/unit-01/07-loops-and-comprehension.html` | 8 | 4/6 | 4/4 | PASS |
| `web/pre-mid/unit-01/08-functions-and-mutable-defaults.html` | 8 | 4/7 | 4/4 | PASS |
| `web/pre-mid/unit-01/09-exceptions-and-files.html` | 8 | 3/8 | 3/3 | PASS |
| `web/pre-mid/unit-01/10-classes-and-instance-state.html` | 7 | 4/8 | 4/4 | PASS |
| `web/pre-mid/unit-01/11-modules-typing-async-intro.html` | 8 | 5/7 | 5/5 | PASS |
| `web/pre-mid/unit-01/12-track-b-strategy-factory.html` | 7 | 3/7 | 3/3 | PASS |
| `web/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html` | 8 | 3/5 | 3/3 | PASS |
| `web/pre-mid/unit-01/14-git-basics-branch-worktree.html` | 5 | 3/5 | 3/3 | PASS |
| `web/pre-mid/unit-01/15-github-pr-conflict-repro.html` | 5 | 3/5 | 3/3 | PASS |
| `web/pre-mid/unit-02/01-what-is-llm-and-token.html` | 5 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-02/02-transformer-and-attention.html` | 7 | 2/4 | 2/2 | PASS |
| `web/pre-mid/unit-02/03-first-responses-api.html` | 8 | 3/7 | 3/3 | PASS |
| `web/pre-mid/unit-02/04-prompt-5-elements.html` | 5 | 3/3 | 3/3 | PASS |
| `web/pre-mid/unit-02/05-length-limits-and-grounding.html` | 7 | 3/7 | 3/3 | PASS |
| `web/pre-mid/unit-02/06-fewshot-prompting.html` | 7 | 3/7 | 3/3 | PASS |
| `web/pre-mid/unit-02/07-pydantic-structured-output.html` | 6 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-02/08-multiturn-conversation.html` | 9 | 6/9 | 6/6 | PASS |
| `web/pre-mid/unit-02/09-temperature-and-token-accounting.html` | 9 | 5/9 | 5/5 | PASS |
| `web/pre-mid/unit-02/10-streamlit-basics-text-display.html` | 4 | 3/5 | 3/3 | PASS |
| `web/pre-mid/unit-02/11-streamlit-widgets-and-layout.html` | 4 | 3/3 | 3/3 | PASS |
| `web/pre-mid/unit-02/12-streamlit-rerun-and-session-state.html` | 4 | 3/5 | 3/3 | PASS |
| `web/pre-mid/unit-02/13-streamlit-first-chatbot.html` | 4 | 3/5 | 3/3 | PASS |
| `web/pre-mid/unit-03/01-langchain-models-and-messages.html` | 9 | 5/5 | 5/5 | PASS |
| `web/pre-mid/unit-03/02-prompt-templates.html` | 8 | 5/5 | 5/5 | PASS |
| `web/pre-mid/unit-03/03-output-parsers-and-lcel-pipe.html` | 8 | 3/3 | 3/3 | PASS |
| `web/pre-mid/unit-03/04-lcel-execution-interface.html` | 8 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/05-pdf-loading-and-metadata.html` | 9 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/06-chunking-fundamentals.html` | 8 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/07-page-boundary-chunking-lab.html` | 8 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/08-embeddings-and-similarity.html` | 8 | 3/3 | 3/3 | PASS |
| `web/pre-mid/unit-03/09-chroma-vectorstore.html` | 8 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/10-faiss-comparison-and-filters.html` | 8 | 5/5 | 5/5 | PASS |
| `web/pre-mid/unit-03/11-retriever-and-rag-context.html` | 8 | 3/3 | 3/3 | PASS |
| `web/pre-mid/unit-03/12-version-citation-and-abstain.html` | 8 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/13-retrieval-metrics-recall-mrr.html` | 8 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html` | 8 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/13c-contextual-retrieval-chunk-enrichment.html` | 7 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/14-reranking-with-flashrank.html` | 7 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/14b-multimodal-vision-pdf-table-chart-rag.html` | 7 | 5/5 | 5/5 | PASS |
| `web/pre-mid/unit-03/15-three-caches-and-first-trace.html` | 7 | 4/4 | 4/4 | PASS |
| `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html` | 6 | 4/6 | 4/4 | PASS |
| `web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html` | 8 | 3/6 | 3/3 | PASS |
| `web/pre-mid/unit-04/02-chaining-intermediate-debugging.html` | 7 | 4/6 | 4/4 | PASS |
| `web/pre-mid/unit-04/03-routing-classification.html` | 7 | 5/7 | 5/5 | PASS |
| `web/pre-mid/unit-04/04-routing-clarification-and-dispatch.html` | 7 | 5/7 | 5/5 | PASS |
| `web/pre-mid/unit-04/05-python-async-for-llm.html` | 8 | 4/6 | 4/4 | PASS |
| `web/pre-mid/unit-04/06-parallelization-and-partial-retry.html` | 7 | 3/5 | 3/3 | PASS |
| `web/pre-mid/unit-04/07-orchestrator-dynamic-planning.html` | 7 | 5/7 | 5/5 | PASS |
| `web/pre-mid/unit-04/08-workers-execution-and-synthesis.html` | 7 | 5/6 | 5/5 | PASS |
| `web/pre-mid/unit-04/09-evaluator-optimizer-loop.html` | 7 | 4/6 | 4/4 | PASS |
| `web/pre-mid/unit-04/10-stopping-conditions-and-guardrails.html` | 7 | 4/5 | 4/4 | PASS |
| `web/pre-mid/unit-04/11-streamlit-workflow-inspector.html` | 6 | 3/6 | 3/3 | PASS |
| `web/pre-mid/unit-05/01-state-schema-and-typeddict.html` | 7 | 4/7 | 4/4 | PASS |
| `web/pre-mid/unit-05/02-nodes-edges-first-graph.html` | 7 | 5/8 | 5/5 | PASS |
| `web/pre-mid/unit-05/03-reducers-overwrite-vs-append.html` | 7 | 5/8 | 5/5 | PASS |
| `web/pre-mid/unit-05/04-conditional-edges.html` | 7 | 5/7 | 5/5 | PASS |
| `web/pre-mid/unit-05/05-loops-and-termination.html` | 7 | 4/6 | 4/4 | PASS |
| `web/pre-mid/unit-05/06-messages-state-and-reducer.html` | 7 | 4/8 | 4/4 | PASS |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | 7 | 5/11 | 5/5 | PASS |
| `web/pre-mid/unit-05/08-retriever-node-integration.html` | 7 | 5/7 | 5/5 | PASS |
| `web/pre-mid/unit-05/09-target-resolution-and-metadata.html` | 7 | 5/7 | 5/5 | PASS |
| `web/pre-mid/unit-05/10-evidence-grading-node.html` | 7 | 4/6 | 4/4 | PASS |
| `web/pre-mid/unit-05/11-query-rewrite-and-retry.html` | 7 | 6/8 | 6/6 | PASS |
| `web/pre-mid/unit-05/12-abstain-node-and-full-crag.html` | 7 | 5/7 | 5/5 | PASS |
| `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` | 7 | 5/10 | 5/5 | PASS |
| `web/pre-mid/unit-06/01-langsmith-setup-and-first-trace.html` | 8 | 5/5 | 5/5 | PASS |
| `web/pre-mid/unit-06/02-tags-metadata-and-filtering.html` | 7 | 7/7 | 7/7 | PASS |
| `web/pre-mid/unit-06/03-failure-trace-a-vs-b-diagnosis.html` | 7 | 6/6 | 6/6 | PASS |
| `web/pre-mid/unit-06/04-golden-dataset-design.html` | 7 | 7/7 | 6/6 | PASS |
| `web/pre-mid/unit-06/05-rule-based-evaluators.html` | 8 | 5/5 | 5/5 | PASS |
| `web/pre-mid/unit-06/06-llm-as-judge-groundedness.html` | 7 | 6/6 | 6/6 | PASS |
| `web/pre-mid/unit-06/07-baseline-lcel-vs-langgraph.html` | 8 | 5/5 | 5/5 | PASS |
| `web/pre-mid/unit-06/08-controlled-experiment.html` | 7 | 6/6 | 6/6 | PASS |
| `web/pre-mid/unit-06/09-ship-hold-decision-gate.html` | 7 | 5/5 | 5/5 | PASS |
| `web/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html` | 8 | 6/6 | 6/6 | PASS |
| `web/post-mid/unit-07/01-postgres-setup-and-relational-schema.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-07/02-sql-select-where-order.html` | 5 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-07/03-sql-join-and-group-by.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-07/04-dml-parameter-binding-and-sql-injection.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-07/05-transactions-commit-rollback-isolation.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-07/06-async-psycopg-pool-and-session-lifecycle.html` | 5 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-08/01-function-calling-and-tool-loop.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-08/02-retriever-tool-and-db-read-tools.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-08/03-toolnode-and-create-agent.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-08/03b-agentic-workflows-5stages-with-create-agent.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-08/04-skill-progressive-disclosure-basics.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-08/05-skill-routing-and-token-budget.html` | 6 | 3/3 | 3/3 | PASS |
| `web/post-mid/unit-08/06-short-term-compaction-trim-and-summary.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-08/07-long-term-memory-store-and-namespaces.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-08/08-runtime-context-and-3step-isolation-test.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-08/09-mcp-architecture-and-fastmcp-server.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-08/10-mcp-client-and-tool-exposure-control.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-08/11-subagent-delegation-and-context-isolation.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-08/12-single-vs-subagent-token-and-trace-audit.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-08/13-read-write-separation-and-hitl-interrupt.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-08/14-indirect-prompt-injection-and-pii-guardrails.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-08/15-gev-verification-and-typesafe-contracts.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-08/16-agent-trajectory-and-state-assertion-intro.html` | 6 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-09/01-pgvector-migration-and-chroma-comparison.html` | 8 | 4/6 | 4/4 | PASS |
| `web/post-mid/unit-09/02-postgressaver-and-postgresstore-persistence.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html` | 7 | 4/6 | 4/4 | PASS |
| `web/post-mid/unit-09/04-sse-streaming-and-hitl-resume-endpoints.html` | 8 | 6/6 | 6/6 | PASS |
| `web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html` | 6 | 4/6 | 4/4 | PASS |
| `web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html` | 6 | 4/6 | 4/4 | PASS |
| `web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html` | 7 | 5/6 | 5/5 | PASS |
| `web/post-mid/unit-09/09-frontend-scope-and-project-boilerplate-guide.html` | 7 | 6/6 | 6/6 | PASS |
| `web/post-mid/unit-10/01-linux-process-port-and-env-basics.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-10/02-dockerfile-layer-caching-and-api-image.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-10/03-docker-compose-api-postgres-and-volumes.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-10/05-aws-iam-security-group-and-billing-alarm.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html` | 7 | 4/5 | 4/4 | PASS |
| `web/post-mid/unit-10/07-pytest-api-and-agent-smoke-suite.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-10b/01-deep-agents-virtual-fs-and-composite-backend.html` | 6 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html` | 6 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html` | 6 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-11/01-service-end-to-end-trace-and-version-manifest.html` | 8 | 7/7 | 7/7 | PASS |
| `web/post-mid/unit-11/02-production-rag-temporal-and-citation-eval.html` | 7 | 4/4 | 4/4 | PASS |
| `web/post-mid/unit-11/03-agentevals-trajectory-match-modes.html` | 8 | 6/6 | 6/6 | PASS |
| `web/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html` | 7 | 6/6 | 6/6 | PASS |
| `web/post-mid/unit-11/05-cost-latency-quality-pareto-comparison.html` | 7 | 6/6 | 6/6 | PASS |
| `web/post-mid/unit-11/06-ci-regression-gate-and-deploy-blocker.html` | 6 | 6/6 | 6/6 | PASS |
| `web/post-mid/unit-11/07-canary-monitoring-and-feedback-collection.html` | 7 | 5/5 | 5/5 | PASS |
| `web/post-mid/unit-11/08-production-incident-to-regression-loop.html` | 7 | 6/6 | 6/6 | PASS |

921개 NB 코드 셀에는 환경 준비·보조 실험·개인 과제가 포함되어 있다. 이 판정은 HTML 실습 블록과 출력의 정확한 대응을 뜻하며, 모든 NB 셀을 HTML에 중복 게재했다는 뜻은 아니다. 저장된 132개 NB의 실행 상태·오류 출력·소스·출력은 전수 검사했지만, 이번에 132개 전체를 새 커널로 재실행하거나 LLM 결과를 새로 생성하지는 않았다.

## 4. 지정 실행 게이트 실측

원본 소스를 수정하지 않고 기존 가상환경에서 실행했다. `UV_FROZEN=1`로 의존성 잠금 갱신을 막고, `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS='-p no:cacheprovider'`, 작업 전용 TMPDIR로 캐시·임시 파일을 격리했다.

| 명령 | 현재 실측 결과 | exit |
|---|---|---:|
| `uv run pytest tests/test_care_service_smoke.py -v` | **3 passed in 18.06s** | 0 |
| `uv run python scripts/run_deploy_gate.py --schema care_qa_v8_reverify` | **DEPLOY_ALLOW**, checked_cases=2, reasons=[] | 0 |
| `PYTHONPATH=apps/daypilot/backend/src uv run pytest apps/daypilot/backend/tests apps/daypilot/legacy/test_characterize_legacy.py -v` | **32 passed in 2.02s** | 0 |
| `uv run python apps/daypilot/scripts/check_api_types.py` | **3 enums & 14 models 100% synchronized** | 0 |

Care 스모크 테스트의 현재 실행 결과:

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.15, pytest-9.2.0, pluggy-1.7.0 -- /Users/mhso/working/lecture/langchain-lecture/.venv/bin/python
rootdir: /Users/mhso/working/lecture/langchain-lecture
configfile: pyproject.toml
plugins: platformdirs-4.14.8, langsmith-0.16.2, anyio-4.16.0, asyncio-1.5.0
asyncio: mode=Mode.AUTO, debug=False, asyncio_default_fixture_loop_scope=function, asyncio_default_test_loop_scope=function
collecting ... collected 3 items

tests/test_care_service_smoke.py::test_session_auth_persistence_and_concurrent_hitl_safety PASSED [ 33%]
tests/test_care_service_smoke.py::test_pii_masking_and_indirect_injection_sanitizer PASSED [ 66%]
tests/test_care_service_smoke.py::test_multi_instance_lease_exclusivity_and_crash_recovery PASSED [100%]

============================== 3 passed in 18.06s ==============================
```

배포 판정 CLI의 현재 원시 출력:

```json
{
  "decision": "DEPLOY_ALLOW",
  "exit_code": 0,
  "checked_cases": 2,
  "p95_latency_sec": 0.0774,
  "avg_cost_per_1k_usd": 0.0907,
  "cost_metric_note": "tiktoken 실측 입출력 토큰 기반 시나리오 단가 추정치",
  "reasons": [],
  "commit_sha": "local-dev",
  "schema": "care_qa_v8_reverify"
}
```

DayPilot 테스트의 현재 실행 결과:

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.15, pytest-9.2.0, pluggy-1.7.0 -- /Users/mhso/working/lecture/langchain-lecture/.venv/bin/python
rootdir: /Users/mhso/working/lecture/langchain-lecture
configfile: pyproject.toml
plugins: platformdirs-4.14.8, langsmith-0.16.2, anyio-4.16.0, asyncio-1.5.0
asyncio: mode=Mode.AUTO, debug=False, asyncio_default_fixture_loop_scope=function, asyncio_default_test_loop_scope=function
collecting ... collected 32 items

apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_pre_tool_guard_blocks_dotenv_across_claude_codex_and_agy PASSED [  3%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_pre_tool_guard_blocks_destructive_sql_and_tdd_test_tampering PASSED [  6%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_stop_quality_gate_loop_prevention_and_failure_protocol PASSED [  9%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f01_antigravity_hooks_json_matches_official_named_group_schema PASSED [ 12%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f02_official_antigravity_payloads_and_cli_platform_override PASSED [ 15%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f03_codex_starlark_rules_pass_execpolicy_check PASSED [ 18%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f09_tdd_anti_tampering_blocks_inline_interpreters_and_verifies_tests_sha256 PASSED [ 21%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f06_frontend_isolation_guards_and_source_line_cap PASSED [ 25%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_contract_checker_passes_and_detects_drift PASSED [ 28%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_fastmcp_inspector_tools_return_live_metadata PASSED [ 31%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_missing_or_blank_user_header_returns_401 PASSED [ 34%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_goal_decompose_and_cross_tenant_task_isolation_403 PASSED [ 37%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_f05_cross_tenant_goal_and_task_references_blocked_with_403_and_404 PASSED [ 40%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_time_block_conflict_detection_via_api PASSED [ 43%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_hitl_bulk_clear_and_six_way_concurrent_resolve_atomicity PASSED [ 46%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_hitl_reject_preserves_tasks_and_sse_briefing_streams PASSED [ 50%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_f07_briefing_stream_empty_focus_date_returns_zero_blocks PASSED [ 53%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_f08_max_length_200_char_goal_title_decomposes_safely PASSED [ 56%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_touching_boundaries_are_not_conflicts PASSED [ 59%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_one_minute_overlap_and_contained_interval_detected PASSED [ 62%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_invalid_or_naive_datetimes_raise_value_error PASSED [ 65%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_validate_subtask_deadlines_enforces_goal_due_date PASSED [ 68%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[0-False] PASSED [ 71%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[1-False] PASSED [ 75%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[2-False] PASSED [ 78%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[3-True] PASSED [ 81%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[5-True] PASSED [ 84%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_goal_split_populates_three_open_items PASSED [ 87%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_state_aliases_and_digest_counts PASSED [ 90%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_slot_touching_boundary_vs_overlap_banner PASSED [ 93%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_purge_threshold_and_confirmation_behavior PASSED [ 96%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_purge_three_unfinished_with_human_approval PASSED [100%]

============================== 32 passed in 2.02s ==============================
```

API 타입 검사:

```text
[OK] API contract check passed: 3 enums & 14 models 100% synchronized.
```

**이번 범위와 이전 결과 구분:** 이번 요청의 실행 게이트는 위 4개이며 npm 설치/TypeScript/프론트엔드 빌드는 다시 실행하지 않았다. 직전 최초 QA에서는 임시 복사본의 `npm ci`, `npx tsc --noEmit`, `npm run build` 모두 exit 0이었으나, 이는 이전 실행 이력이다. 이번 PASS는 요청된 수리·정적·4개 실행 게이트 재검증 결과이며 실제 원격 배포 또는 브라우저 E2E 성공을 주장하지 않는다.

## 5. 소스 불변성·테스트 자원 정리

| 항목 | 재검증 시작 | 재검증 종료 |
|---|---|---|
| 소스 명세 파일 수(보고서 제외) | 1,338 | 1,338 |
| 기존 파일 SHA-256 변경 | — | **0** |
| 파일 추가/삭제(보고서 제외) | — | **0 / 0** |
| 정렬된 상대경로→SHA-256 JSON의 SHA-256 | `705ef602072f32de9cc2d3c532472e2a871df0914987aac4078e54306a861753` | `705ef602072f32de9cc2d3c532472e2a871df0914987aac4078e54306a861753` |

해시 명세는 추적 여부에 관계없이 저장소 파일을 포함하고 `.git`, `.venv`, `node_modules`, `dist`, `__pycache__`, `.pytest_cache`, `.ruff_cache`, `.mypy_cache` 런타임/의존성 경로를 제외했다. 보고서 자신은 유일한 쓰기 허용 경로이므로 비교에서 제외했다. 이전 QA의 해시와 달라진 것은 **이번 시작 전에 수리된 파일** 때문이며, 이번 QA 시작·종료 사이에는 단 1개도 바뀌지 않았다.

- 신규 생성 스키마: **`care_qa_v8_reverify`, `daypilot_test` 2개**.
- 두 스키마 모두 `DROP SCHEMA IF EXISTS ... CASCADE` 후 SQL로 재조회했다. 시작/종료 스키마 집합의 추가·삭제 차이 **0/0**, `care_qa_*`, `daypilot_test*` 잔존 **0개**.
- 기존 `care_u10_pytest*`, `care_u10_multi_inst`는 시작부터 존재하는 전용 스모크 테스트 스키마로, 지정 테스트가 데이터를 재설정한다. 기존 스키마를 임의 삭제하지 않았으며 DB 전체 데이터 불변성을 주장하지 않는다.
- 기존 `__pycache__`/`.pytest_cache`는 보존하고 이번 검사에서 만든 임시 자원만 정리했다. 최종 폴더 삭제·해시 재확인은 보고서 마지막 종료 감사에 기록한다.

## 6. 과거 판정 이력

| 단계 | 판정 | 근거 |
|---|---|---|
| 최초 V8 QA | FAIL | 비공개 심볼 18곳 및 4강의 코드·출력 계약 차이, P1 5건 |
| **수리 후 이번 재검증** | **PASS** | 금지 패턴 0, code-drift 0, 미표시 출력 재작성 0, 전역 정적 검사 및 지정 실행 게이트 통과 |

최초 검증의 나머지 6대 개정 계약(08-15b 폐지, psycopg3 단일화, Unit 03 순서/일차, 입문 트랙, 용어 보강, 600/960시간 편성)은 최초 보고 당시 통과했다. 이번 보고서는 요청된 수리 및 회귀 범위를 재검증한 것으로, 해당 교육 내용 전반을 별도 새 검토했다는 의미는 아니다.

## 부록 A. NB 실습 대조에서 제외한 143개 블록

`illustration`: 입출력 비교 그림/예시 traceback. `app-excerpt`: 외부 앱 구조 발췌. `terminal`: Bash 실행 명령. 분류 불명 또는 실제 구현이 다른 코드를 예외로 인정한 사례는 0개이다.

| HTML | pre 시작 줄 | 분류 |
|---|---:|---|
| `web/pre-mid/unit-01/01-variables-and-types.html` | 203 | illustration |
| `web/pre-mid/unit-01/01-variables-and-types.html` | 254 | illustration |
| `web/pre-mid/unit-01/01-variables-and-types.html` | 262 | illustration |
| `web/pre-mid/unit-01/02-strings-and-formatting.html` | 85 | illustration |
| `web/pre-mid/unit-01/02-strings-and-formatting.html` | 275 | illustration |
| `web/pre-mid/unit-01/02-strings-and-formatting.html` | 283 | illustration |
| `web/pre-mid/unit-01/03-lists-and-tuples.html` | 133 | illustration |
| `web/pre-mid/unit-01/03-lists-and-tuples.html` | 143 | illustration |
| `web/pre-mid/unit-01/03-lists-and-tuples.html` | 231 | illustration |
| `web/pre-mid/unit-01/03-lists-and-tuples.html` | 239 | illustration |
| `web/pre-mid/unit-01/04-dicts-and-sets.html` | 84 | illustration |
| `web/pre-mid/unit-01/04-dicts-and-sets.html` | 94 | illustration |
| `web/pre-mid/unit-01/04-dicts-and-sets.html` | 246 | illustration |
| `web/pre-mid/unit-01/05-reference-vs-copy.html` | 108 | illustration |
| `web/pre-mid/unit-01/05-reference-vs-copy.html` | 207 | illustration |
| `web/pre-mid/unit-01/06-conditionals.html` | 180 | illustration |
| `web/pre-mid/unit-01/06-conditionals.html` | 188 | illustration |
| `web/pre-mid/unit-01/06-conditionals.html` | 225 | illustration |
| `web/pre-mid/unit-01/07-loops-and-comprehension.html` | 85 | illustration |
| `web/pre-mid/unit-01/07-loops-and-comprehension.html` | 197 | illustration |
| `web/pre-mid/unit-01/08-functions-and-mutable-defaults.html` | 84 | illustration |
| `web/pre-mid/unit-01/08-functions-and-mutable-defaults.html` | 206 | illustration |
| `web/pre-mid/unit-01/08-functions-and-mutable-defaults.html` | 218 | illustration |
| `web/pre-mid/unit-01/09-exceptions-and-files.html` | 49 | illustration |
| `web/pre-mid/unit-01/09-exceptions-and-files.html` | 215 | illustration |
| `web/pre-mid/unit-01/09-exceptions-and-files.html` | 224 | illustration |
| `web/pre-mid/unit-01/09-exceptions-and-files.html` | 297 | illustration |
| `web/pre-mid/unit-01/09-exceptions-and-files.html` | 305 | illustration |
| `web/pre-mid/unit-01/10-classes-and-instance-state.html` | 89 | illustration |
| `web/pre-mid/unit-01/10-classes-and-instance-state.html` | 97 | illustration |
| `web/pre-mid/unit-01/10-classes-and-instance-state.html` | 237 | illustration |
| `web/pre-mid/unit-01/10-classes-and-instance-state.html` | 249 | illustration |
| `web/pre-mid/unit-01/11-modules-typing-async-intro.html` | 125 | illustration |
| `web/pre-mid/unit-01/11-modules-typing-async-intro.html` | 135 | illustration |
| `web/pre-mid/unit-01/12-track-b-strategy-factory.html` | 171 | illustration |
| `web/pre-mid/unit-01/12-track-b-strategy-factory.html` | 181 | illustration |
| `web/pre-mid/unit-01/12-track-b-strategy-factory.html` | 267 | illustration |
| `web/pre-mid/unit-01/12-track-b-strategy-factory.html` | 275 | illustration |
| `web/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html` | 192 | illustration |
| `web/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html` | 199 | illustration |
| `web/pre-mid/unit-01/14-git-basics-branch-worktree.html` | 162 | illustration |
| `web/pre-mid/unit-01/14-git-basics-branch-worktree.html` | 173 | illustration |
| `web/pre-mid/unit-01/15-github-pr-conflict-repro.html` | 156 | illustration |
| `web/pre-mid/unit-01/15-github-pr-conflict-repro.html` | 166 | illustration |
| `web/pre-mid/unit-02/02-transformer-and-attention.html` | 98 | illustration |
| `web/pre-mid/unit-02/02-transformer-and-attention.html` | 218 | illustration |
| `web/pre-mid/unit-02/03-first-responses-api.html` | 151 | illustration |
| `web/pre-mid/unit-02/03-first-responses-api.html` | 160 | illustration |
| `web/pre-mid/unit-02/03-first-responses-api.html` | 198 | illustration |
| `web/pre-mid/unit-02/03-first-responses-api.html` | 209 | illustration |
| `web/pre-mid/unit-02/05-length-limits-and-grounding.html` | 94 | illustration |
| `web/pre-mid/unit-02/05-length-limits-and-grounding.html` | 109 | illustration |
| `web/pre-mid/unit-02/05-length-limits-and-grounding.html` | 246 | illustration |
| `web/pre-mid/unit-02/05-length-limits-and-grounding.html` | 255 | illustration |
| `web/pre-mid/unit-02/06-fewshot-prompting.html` | 125 | illustration |
| `web/pre-mid/unit-02/06-fewshot-prompting.html` | 135 | illustration |
| `web/pre-mid/unit-02/06-fewshot-prompting.html` | 229 | illustration |
| `web/pre-mid/unit-02/06-fewshot-prompting.html` | 238 | illustration |
| `web/pre-mid/unit-02/08-multiturn-conversation.html` | 133 | illustration |
| `web/pre-mid/unit-02/08-multiturn-conversation.html` | 158 | illustration |
| `web/pre-mid/unit-02/08-multiturn-conversation.html` | 171 | illustration |
| `web/pre-mid/unit-02/09-temperature-and-token-accounting.html` | 103 | illustration |
| `web/pre-mid/unit-02/09-temperature-and-token-accounting.html` | 116 | illustration |
| `web/pre-mid/unit-02/09-temperature-and-token-accounting.html` | 327 | illustration |
| `web/pre-mid/unit-02/09-temperature-and-token-accounting.html` | 337 | illustration |
| `web/pre-mid/unit-02/10-streamlit-basics-text-display.html` | 46 | illustration |
| `web/pre-mid/unit-02/10-streamlit-basics-text-display.html` | 53 | illustration |
| `web/pre-mid/unit-02/12-streamlit-rerun-and-session-state.html` | 53 | illustration |
| `web/pre-mid/unit-02/12-streamlit-rerun-and-session-state.html` | 62 | illustration |
| `web/pre-mid/unit-02/13-streamlit-first-chatbot.html` | 103 | illustration |
| `web/pre-mid/unit-02/13-streamlit-first-chatbot.html` | 124 | illustration |
| `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html` | 42 | illustration |
| `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html` | 60 | illustration |
| `web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html` | 128 | illustration |
| `web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html` | 219 | illustration |
| `web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html` | 233 | illustration |
| `web/pre-mid/unit-04/02-chaining-intermediate-debugging.html` | 68 | illustration |
| `web/pre-mid/unit-04/02-chaining-intermediate-debugging.html` | 280 | illustration |
| `web/pre-mid/unit-04/03-routing-classification.html` | 90 | illustration |
| `web/pre-mid/unit-04/03-routing-classification.html` | 322 | illustration |
| `web/pre-mid/unit-04/04-routing-clarification-and-dispatch.html` | 413 | illustration |
| `web/pre-mid/unit-04/04-routing-clarification-and-dispatch.html` | 435 | illustration |
| `web/pre-mid/unit-04/05-python-async-for-llm.html` | 125 | illustration |
| `web/pre-mid/unit-04/05-python-async-for-llm.html` | 134 | illustration |
| `web/pre-mid/unit-04/06-parallelization-and-partial-retry.html` | 236 | illustration |
| `web/pre-mid/unit-04/06-parallelization-and-partial-retry.html` | 248 | illustration |
| `web/pre-mid/unit-04/07-orchestrator-dynamic-planning.html` | 173 | illustration |
| `web/pre-mid/unit-04/07-orchestrator-dynamic-planning.html` | 181 | illustration |
| `web/pre-mid/unit-04/08-workers-execution-and-synthesis.html` | 328 | illustration |
| `web/pre-mid/unit-04/09-evaluator-optimizer-loop.html` | 229 | illustration |
| `web/pre-mid/unit-04/09-evaluator-optimizer-loop.html` | 239 | illustration |
| `web/pre-mid/unit-04/10-stopping-conditions-and-guardrails.html` | 361 | illustration |
| `web/pre-mid/unit-04/11-streamlit-workflow-inspector.html` | 144 | illustration |
| `web/pre-mid/unit-04/11-streamlit-workflow-inspector.html` | 243 | terminal |
| `web/pre-mid/unit-04/11-streamlit-workflow-inspector.html` | 325 | illustration |
| `web/pre-mid/unit-05/01-state-schema-and-typeddict.html` | 96 | illustration |
| `web/pre-mid/unit-05/01-state-schema-and-typeddict.html` | 191 | illustration |
| `web/pre-mid/unit-05/01-state-schema-and-typeddict.html` | 205 | illustration |
| `web/pre-mid/unit-05/02-nodes-edges-first-graph.html` | 160 | illustration |
| `web/pre-mid/unit-05/02-nodes-edges-first-graph.html` | 252 | illustration |
| `web/pre-mid/unit-05/02-nodes-edges-first-graph.html` | 267 | illustration |
| `web/pre-mid/unit-05/03-reducers-overwrite-vs-append.html` | 193 | illustration |
| `web/pre-mid/unit-05/03-reducers-overwrite-vs-append.html` | 201 | illustration |
| `web/pre-mid/unit-05/03-reducers-overwrite-vs-append.html` | 292 | illustration |
| `web/pre-mid/unit-05/04-conditional-edges.html` | 177 | illustration |
| `web/pre-mid/unit-05/04-conditional-edges.html` | 400 | illustration |
| `web/pre-mid/unit-05/05-loops-and-termination.html` | 307 | illustration |
| `web/pre-mid/unit-05/05-loops-and-termination.html` | 320 | illustration |
| `web/pre-mid/unit-05/06-messages-state-and-reducer.html` | 119 | illustration |
| `web/pre-mid/unit-05/06-messages-state-and-reducer.html` | 127 | illustration |
| `web/pre-mid/unit-05/06-messages-state-and-reducer.html` | 208 | illustration |
| `web/pre-mid/unit-05/06-messages-state-and-reducer.html` | 219 | illustration |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | 104 | illustration |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | 111 | illustration |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | 198 | illustration |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | 207 | illustration |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | 333 | illustration |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | 344 | illustration |
| `web/pre-mid/unit-05/08-retriever-node-integration.html` | 284 | illustration |
| `web/pre-mid/unit-05/08-retriever-node-integration.html` | 298 | illustration |
| `web/pre-mid/unit-05/09-target-resolution-and-metadata.html` | 455 | illustration |
| `web/pre-mid/unit-05/09-target-resolution-and-metadata.html` | 467 | illustration |
| `web/pre-mid/unit-05/10-evidence-grading-node.html` | 428 | illustration |
| `web/pre-mid/unit-05/10-evidence-grading-node.html` | 441 | illustration |
| `web/pre-mid/unit-05/11-query-rewrite-and-retry.html` | 336 | illustration |
| `web/pre-mid/unit-05/11-query-rewrite-and-retry.html` | 348 | illustration |
| `web/pre-mid/unit-05/12-abstain-node-and-full-crag.html` | 634 | illustration |
| `web/pre-mid/unit-05/12-abstain-node-and-full-crag.html` | 646 | illustration |
| `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` | 50 | app-excerpt |
| `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` | 279 | app-excerpt |
| `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` | 444 | illustration |
| `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` | 458 | illustration |
| `web/pre-mid/unit-05/13-streamlit-graph-path-app.html` | 475 | terminal |
| `web/post-mid/unit-09/01-pgvector-migration-and-chroma-comparison.html` | 268 | illustration |
| `web/post-mid/unit-09/01-pgvector-migration-and-chroma-comparison.html` | 280 | illustration |
| `web/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html` | 247 | illustration |
| `web/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html` | 255 | illustration |
| `web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html` | 319 | illustration |
| `web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html` | 328 | illustration |
| `web/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html` | 166 | illustration |
| `web/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html` | 173 | illustration |
| `web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html` | 365 | app-excerpt |
| `web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html` | 47 | terminal |

## 부록 B. 전수 검사 재현 스크립트

아래 코드를 저장소 밖 임시 폴더의 `audit.py`로 저장한 후 기존 `.venv/bin/python`으로 실행한다. 코드/출력 비교 JSON은 해당 임시 폴더에 생성되므로 재현 후 정리한다. `best`/유사도는 미일치 후보 조사에만 쓰이며, 통과는 `exact`의 문자열 동일성으로만 결정한다.

```python
from pathlib import Path
from bs4 import BeautifulSoup
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from collections import Counter
import re,json,hashlib,xml.etree.ElementTree as ET,difflib
ROOT=Path('/Users/mhso/working/lecture/langchain-lecture'); TMP=Path(__file__).parent
htmls=sorted((ROOT/'web').rglob('*.html')); nbs=sorted((ROOT/'notebooks').rglob('*.ipynb'))
R={'counts':{'html':len(htmls),'pre':sum('/pre-mid/' in str(p) for p in htmls),'post':sum('/post-mid/' in str(p) for p in htmls),'nb':len(nbs),'nb_pre':sum(p.parent.name in [f'unit-{i:02}' for i in range(1,7)] for p in nbs)},'links':[],'balance':[],'hl_newline':[],'tabs':[],'nb_errors':[],'unexecuted':[],'mapping':[]}
R['counts']['nb_post']=len(nbs)-R['counts']['nb_pre']; R['checkpoints']=[str(p.relative_to(ROOT)) for p in (ROOT/'notebooks').rglob('.ipynb_checkpoints')]
class Balance(HTMLParser):
 def __init__(self): super().__init__(convert_charrefs=False); self.stack=[]; self.errors=[]
 def handle_starttag(self,tag,attrs):
  if tag not in 'area base br col embed hr img input link meta param source track wbr'.split(): self.stack.append((tag,self.getpos()[0]))
 def handle_startendtag(self,tag,attrs): pass
 def handle_endtag(self,tag):
  if self.stack and self.stack[-1][0]==tag: self.stack.pop()
  else: self.errors.append([self.getpos()[0],tag,list(self.stack[-3:])])
nav=re.findall(r'path:\s*"([^"]+)"',(ROOT/'web/assets/js/app.js').read_text().split('const COURSE_NAV = [',1)[1].split('\n  ];',1)[0])
R['nav']={'count':len(nav),'duplicates':[p for p,n in Counter(nav).items() if n>1],'missing':sorted(set('/'+str(p.relative_to(ROOT/'web')) for p in htmls)-set(nav)),'extra':sorted(set(nav)-set('/'+str(p.relative_to(ROOT/'web')) for p in htmls)),'body_bad':[]}
for p in nbs:
 n=json.loads(p.read_text());
 for i,c in enumerate(n['cells'],1):
  if c['cell_type']=='code':
   if ''.join(c['source']).strip() and c.get('execution_count') is None: R['unexecuted'].append([str(p.relative_to(ROOT)),i])
   for o in c.get('outputs',[]):
    if o.get('output_type')=='error':R['nb_errors'].append([str(p.relative_to(ROOT)),i,o.get('ename'),o.get('evalue')])
svgs=list((ROOT/'web/assets/images').glob('*.svg'));R['svg']={'count':len(svgs),'errors':[]}
for p in svgs:
 try:ET.parse(p)
 except Exception as e:R['svg']['errors'].append([str(p),str(e)])
for p in htmls:
 txt=p.read_text(); rel=str(p.relative_to(ROOT)); soup=BeautifulSoup(txt,'html.parser'); b=Balance();b.feed(txt)
 if b.errors or b.stack:R['balance'].append([rel,b.errors,b.stack])
 if not soup.body or soup.body.get('data-page')!='/'+str(p.relative_to(ROOT/'web')):R['nav']['body_bad'].append(rel)
 for node in soup.find_all(href=True)+soup.find_all(src=True):
  a=node.get('href') if node.has_attr('href') else node.get('src'); u=urlsplit(a)
  if u.scheme or u.netloc or not u.path:continue
  target=(ROOT/'web'/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (p.parent/unquote(u.path))
  if not target.exists():R['links'].append([rel,node.sourceline,a,str(target)])
 for node in soup.select('span.code-hl'):
  if '\n' in node.get_text():R['hl_newline'].append([rel,node.sourceline,node.get_text()[:100]])
 if p.parent.name=='unit-12':
  for node in soup.select('.agent-tabs'):
   buttons=[x.get('data-agent') for x in node.select('.agent-tab-btn')]; panels=[x.get('data-agent') for x in node.select('.agent-tab-panel')]
   R['tabs'].append([rel,node.sourceline,buttons,panels,sorted(buttons)==sorted(panels)==['agy','claude','codex']])
 if p.name=='index.html' or p.parent.name=='unit-12' or not p.parent.name.startswith('unit-'):continue
 nb=ROOT/'notebooks'/p.parent.name/(p.stem.replace('-','_')+'.ipynb')
 if not nb.exists():R['mapping'].append({'html':rel,'missing_nb':str(nb)});continue
 n=json.loads(nb.read_text());cells={i:''.join(c['source']).strip() for i,c in enumerate(n['cells'],1) if c['cell_type']=='code'}
 streams={i:''.join(''.join(o.get('text',[])) for o in c.get('outputs',[]) if o['output_type']=='stream').strip() for i,c in enumerate(n['cells'],1) if c['cell_type']=='code'}
 row={'html':rel,'nb':str(nb.relative_to(ROOT)),'cells':len(cells),'blocks':[],'outputs':[]}
 for pre in soup.select('pre'):
  code=pre.find('code'); text=(code or pre).get_text().strip(); isout='nb-output-pre' in pre.get('class',[])
  header=pre.find_previous(class_='nb-output-header' if isout else 'code-block-header'); headertext=header.get_text(' ',strip=True) if header else ''
  # A header belongs only to its following pre, not later unrelated illustrations.
  if header and header.find_next('pre') is not pre:headertext=''
  refs=[int(x) for x in re.findall(r'셀\s*(\d+)',headertext)]
  pool=streams if isout else cells; exact=[i for i,s in pool.items() if text==s]
  best=max(pool,key=lambda i:difflib.SequenceMatcher(None,text,pool[i]).ratio()) if pool else None
  ratio=difflib.SequenceMatcher(None,text,pool.get(best,'')).ratio()
  record={'line':pre.sourceline,'header':headertext,'refs':refs,'exact':exact,'best':best,'ratio':round(ratio,4),'text':text}
  (row['outputs'] if isout else row['blocks']).append(record)
 R['mapping'].append(row)
R['day_badges']={}
for unit in ['unit-02','unit-03']:
 entries=[]
 for path in nav:
  if '/'+unit+'/' in path and not path.endswith('/index.html'):
   s=BeautifulSoup((ROOT/'web'/path.lstrip('/')).read_text(),'html.parser');badge=s.select_one('.badge-unit');t=badge.get_text() if badge else ''
   entries.append([path,t,re.findall(r'(\d+)(?:[~〜–-](\d+))?일차',t)])
 R['day_badges'][unit]=entries
(TMP/'static.json').write_text(json.dumps(R,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in R.items() if k not in ['mapping','tabs','day_badges']},ensure_ascii=False,indent=2))
print('tabs',len(R['tabs']),'bad',sum(not x[-1] for x in R['tabs']))
print('mapped',len(R['mapping']))
for key in ['blocks','outputs']:
 allb=[b for row in R['mapping'] for b in row.get(key,[])];un=[b for b in allb if not b['exact']]
 print(key,'total',len(allb),'exact',len(allb)-len(un),'unmatched',len(un),'explicit unmatched',sum(bool(b['refs']) for b in un))

```

정확히 일치하지 않는 블록의 예외 분류 및 금지 패턴 전역 검색은 다음 스크립트로 수행했다(`audit.py` 실행 후 동일 임시 폴더에서 실행).

```python
from pathlib import Path
from bs4 import BeautifulSoup
from collections import Counter
from urllib.parse import urlsplit
import json,re,ast
R=Path('/Users/mhso/working/lecture/langchain-lecture');T=Path(__file__).parent
s=json.loads((T/'static.json').read_text());res=[];patterns={'private':r'\._collection|_internal\._config|_resolve_tracing_mode','qa':r'\b(?:F02|F03|R01|R05|R06)\b'}
for root in ['web','notebooks','src']:
 for p in (R/root).rglob('*'):
  if not p.is_file() or '__pycache__' in p.parts:continue
  try:text=p.read_text()
  except UnicodeError:continue
  for typ,rx in patterns.items():
   for i,line in enumerate(text.splitlines(),1):
    if re.search(rx,line):res.append([typ,str(p.relative_to(R)),i,line])
classifications=Counter();unknown=[]
for row in s['mapping']:
 soup=BeautifulSoup((R/row['html']).read_text(),'html.parser');byline={p.sourceline:p for p in soup.select('pre')}
 for b in row['blocks']:
  pre=byline[b['line']]
  if b['exact']:b['classification']='exact'
  elif pre.find_parent(class_='io-panel'):b['classification']='illustration'
  elif row['html'].endswith('09-exceptions-and-files.html') and b['text'].startswith('Traceback'):b['classification']='illustration'
  elif b['header'].startswith('Bash'):b['classification']='terminal'
  elif 'JavaScript · apps/unit-09/static/index.html' in b['header']:b['classification']='app-excerpt'
  elif row['html'].endswith('13-streamlit-graph-path-app.html') and ('apps/unit-05/' in b['header'] or 'Streamlit 채택 문단' in b['header']):b['classification']='app-excerpt'
  else:b['classification']='needs-review';unknown.append([row['html'],b])
  classifications[b['classification']]+=1
counts={'code_cells':0,'nonempty_code_cells':0,'code_hl':0,'href_src':0,'internal_paths':0}
for p in (R/'notebooks').rglob('*.ipynb'):
 for c in json.loads(p.read_text())['cells']:
  if c['cell_type']=='code':counts['code_cells']+=1;counts['nonempty_code_cells']+=int(bool(''.join(c['source']).strip()))
for p in (R/'web').rglob('*.html'):
 soup=BeautifulSoup(p.read_text(),'html.parser');counts['code_hl']+=len(soup.select('span.code-hl'))
 for tag in soup.find_all(True):
  for attr in ['href','src']:
   if attr in tag.attrs:
    counts['href_src']+=1;u=urlsplit(tag[attr]);counts['internal_paths']+=int(not u.scheme and not u.netloc and bool(u.path))
summary={'residuals':res,'classifications':dict(classifications),'unknown':unknown,'counts':counts}
(T/'reverify.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));(T/'mapping.json').write_text(json.dumps(s['mapping'],ensure_ascii=False,indent=2))
print(json.dumps(summary,ensure_ascii=False,indent=2))

```

## 종료 감사

- 임시 작업 폴더 `/tmp/v8-reverify-_k_cfpqo` 전체 삭제 후 미존재 확인: 검사 스크립트, 기준 해시 명세, 중간 JSON, 원시 로그, 이전 보고서 임시 복사본 및 테스트 임시 파일 잔존 0.
- 저장소 runtime artifact 디렉터리: 시작 14개 / 종료 14개, 신규 잔존 0. 시작부터 있던 캐시는 보존했다.
- 원본 frontend의 node_modules/dist 모두 미존재. 이번 재검증에서는 프론트엔드 설치·빌드를 수행하지 않았다.
- 보고서 작성 후 최종 SHA-256 재비교: 소스 1,338개 전부 동일, 변경/추가/삭제 0/0/0.
- 기존 미추적 상태의 `git status --short` 목록도 동일하다. 이는 깨끗한 HEAD를 뜻하지 않고, 기존 상태를 보존하면서 유일한 허용 파일인 이 보고서만 갱신했다는 의미이다.
- 최종 구조 검산: 정규 132강, 실습 코드 577개 일치, 출력 576개 전부 일치, 금지 문자열/미분류 코드 0건.

**최종 판정: PASS — 기존 P1-01~P1-05 해소, 이번 재검증 요청 범위의 미해결 결함 없음.**
