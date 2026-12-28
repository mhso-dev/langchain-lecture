/* 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 — 웹 교재 네비게이션, 검색 필터, 전역 에이전트 3탭 동기화, 하이라이트 집중, 진도 저장 */
(function () {
  const COURSE_NAV = [
    {
      group: "시작하기 · 전체 학습 가이드",
      items: [
        { title: "과정 홈 · 전체 로드맵과 자료 다운로드", path: "/index.html" },
        { title: "전반부 학습 가이드 · 세분화 목차 (Unit 01~06)", path: "/pre-mid/reading-guide.html" },
        { title: "후반부 학습 가이드 · 세분화 목차 (Unit 07~15)", path: "/post-mid/reading-guide.html" }
      ]
    },
    {
      group: "Unit 01 · Python 기초와 Git 협업",
      items: [
        { title: "00. 우유 두 잔 값부터 계산하는 파이썬 입문", path: "/pre-mid/unit-01/index.html" },
        { title: "01. 변수와 기본 자료형 · 타입 변환", path: "/pre-mid/unit-01/01-variables-and-types.html" },
        { title: "02. 문자열 다루기와 f-string 포매팅", path: "/pre-mid/unit-01/02-strings-and-formatting.html" },
        { title: "03. 자료구조 ① 리스트(list)와 튜플(tuple)", path: "/pre-mid/unit-01/03-lists-and-tuples.html" },
        { title: "04. 자료구조 ② 딕셔너리(dict)와 집합(set)", path: "/pre-mid/unit-01/04-dicts-and-sets.html" },
        { title: "05. 참조 공유와 얕은 복사 · 깊은 복사", path: "/pre-mid/unit-01/05-reference-vs-copy.html" },
        { title: "06. 조건문(if/elif/else)과 논리 · 빈 값 점검", path: "/pre-mid/unit-01/06-conditionals.html" },
        { title: "07. 반복문(for/while)과 컴프리헨션", path: "/pre-mid/unit-01/07-loops-and-comprehension.html" },
        { title: "08. 함수(def)와 가변 기본 인자 함정 해결", path: "/pre-mid/unit-01/08-functions-and-mutable-defaults.html" },
        { title: "09. 예외 처리와 파일 · JSON 입출력", path: "/pre-mid/unit-01/09-exceptions-and-files.html" },
        { title: "10. 클래스(class)와 인스턴스 상태 격리", path: "/pre-mid/unit-01/10-classes-and-instance-state.html" },
        { title: "11. 모듈 · 환경 변수와 타입 힌트(TypedDict)", path: "/pre-mid/unit-01/11-modules-typing-async-intro.html" },
        { title: "11b. 파이썬 읽기 브리지: 상속 · lambda · 정규식 · with", path: "/pre-mid/unit-01/11b-python-reading-bridge.html" },
        { title: "12. hello.txt로 배우는 Git 기록과 브랜치", path: "/pre-mid/unit-01/12-git-basics-branch.html" },
        { title: "13. GitHub Fork부터 PR 병합과 Issue 자동 종료", path: "/pre-mid/unit-01/13-github-pr-conflict-repro.html" },
        { title: "MP-01. 친구 셋의 간식비 나누기", path: "/pre-mid/unit-01/mp01-cli-expense-splitter-and-git-mission.html" }
      ]
    },
    {
      group: "Unit 02 · LLM 원리와 OpenAI SDK·Streamlit",
      items: [
        { title: "00. 규칙 기반 코드에서 생성형 AI(LLM)로", path: "/pre-mid/unit-02/index.html" },
        { title: "01. 언어 모델의 원리와 토큰(Token) · 과금 구조", path: "/pre-mid/unit-02/01-what-is-llm-and-token.html" },
        { title: "02. 트랜스포머와 자기어텐션(Self-Attention)", path: "/pre-mid/unit-02/02-transformer-and-attention.html" },
        { title: "03. API · SDK 개념과 첫 Responses API 호출", path: "/pre-mid/unit-02/03-first-responses-api.html" },
        { title: "04. 프롬프트 5요소 설계와 조건별 통제 비교", path: "/pre-mid/unit-02/04-prompt-5-elements.html" },
        { title: "05. 출력 토큰 한도(max_output_tokens)와 분량 지시", path: "/pre-mid/unit-02/05-length-limits-and-grounding.html" },
        { title: "06. Zero-shot과 Few-shot 예시 설계", path: "/pre-mid/unit-02/06-fewshot-prompting.html" },
        { title: "07. Pydantic 입문과 구조화 출력(responses.parse)", path: "/pre-mid/unit-02/07-pydantic-structured-output.html" },
        { title: "08. 멀티턴 대화 이력 구성과 정정 처리", path: "/pre-mid/unit-02/08-multiturn-conversation.html" },
        { title: "09. temperature 샘플링과 입출력 토큰 정산", path: "/pre-mid/unit-02/09-temperature-and-token-accounting.html" },
        { title: "MP-02. 공부 메모를 한 줄 복습 카드로 만들기", path: "/pre-mid/unit-02/mp02-resume-interview-structured-evaluator.html" },
        { title: "10. Streamlit 기초 ① 첫 실행과 텍스트 · 표 · 지표", path: "/pre-mid/unit-02/10-streamlit-basics-text-display.html" },
        { title: "11. Streamlit 기초 ② 입력 위젯과 레이아웃 배치", path: "/pre-mid/unit-02/11-streamlit-widgets-and-layout.html" },
        { title: "12. Streamlit 기초 ③ Rerun 원리와 session_state", path: "/pre-mid/unit-02/12-streamlit-rerun-and-session-state.html" },
        { title: "13. 첫 Streamlit 멀티턴 챗봇과 중복 호출 방지", path: "/pre-mid/unit-02/13-streamlit-first-chatbot.html" },
        { title: "MP-03. 단어를 입력하는 한 줄 용어 사전", path: "/pre-mid/unit-02/mp03-persona-interview-coach-streamlit.html" }
      ]
    },
    {
      group: "Unit 03 · LangChain과 하이브리드·멀티모달 RAG",
      items: [
        { title: "00. 환각의 원인과 RAG · LangChain 전체 지도", path: "/pre-mid/unit-03/index.html" },
        { title: "01. ChatOpenAI · init_chat_model과 메시지 객체", path: "/pre-mid/unit-03/01-langchain-models-and-messages.html" },
        { title: "02. 프롬프트 템플릿(PromptTemplate · Chat)", path: "/pre-mid/unit-03/02-prompt-templates.html" },
        { title: "03. 출력 파서와 LCEL(|) 파이프 조립 원리", path: "/pre-mid/unit-03/03-output-parsers-and-lcel-pipe.html" },
        { title: "04. invoke · batch · stream과 Runnable 기초", path: "/pre-mid/unit-03/04-lcel-execution-interface.html" },
        { title: "04b. RunnableConfig와 런타임 설정 변경(with_config)", path: "/pre-mid/unit-03/04b-runnable-config-and-runtime-configure.html" },
        { title: "05. Document 구조와 PDF 로딩 · 메타데이터 보존", path: "/pre-mid/unit-03/05-pdf-loading-and-metadata.html" },
        { title: "05b. [선택] HWP · HWPX 문서와 웹 페이지(BS4) 수집", path: "/pre-mid/unit-03/05b-hwp-hwpx-and-web-loaders.html" },
        { title: "06. 청킹(Chunking) 기초와 분할기 동작 원리", path: "/pre-mid/unit-03/06-chunking-fundamentals.html" },
        { title: "07. 실전 청킹 실험: 쪽 경계 예외 조항 구출하기", path: "/pre-mid/unit-03/07-page-boundary-chunking-lab.html" },
        { title: "08. 임베딩(Embedding) 원리와 의미 유사도 계산", path: "/pre-mid/unit-03/08-embeddings-and-similarity.html" },
        { title: "09. 벡터 저장소 ① Chroma 저장과 새 커널 재로딩", path: "/pre-mid/unit-03/09-chroma-vectorstore.html" },
        { title: "10. 벡터 저장소 ② 동일 벡터 FAISS 비교와 필터링", path: "/pre-mid/unit-03/10-faiss-comparison-and-filters.html" },
        { title: "MP-04. 도서관 안내문 검색기", path: "/pre-mid/unit-03/mp04-multiformat-doc-indexer-and-filter-search.html" },
        { title: "11. Retriever 변환과 첫 RAG 문맥 조립 체인", path: "/pre-mid/unit-03/11-retriever-and-rag-context.html" },
        { title: "12. 구판 · 개정판 출처 인용과 답변 보류(Abstain)", path: "/pre-mid/unit-03/12-version-citation-and-abstain.html" },
        { title: "12b. 근거 문자 구간까지 검수하는 LangExtract 추출", path: "/pre-mid/unit-03/12b-langextract-grounded-span-extraction.html" },
        { title: "13. 검색 품질 평가 지표(Hit@K · Recall@K · MRR@K)", path: "/pre-mid/unit-03/13-retrieval-metrics-recall-mrr.html" },
        { title: "13b. 하이브리드 검색(BM25 + Vector)과 RRF 결합", path: "/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html" },
        { title: "13b-2. [선택] Kiwi 한국어 형태소 BM25와 Sparse 비교", path: "/pre-mid/unit-03/13b2-kiwi-korean-bm25-and-sparse-alternatives.html" },
        { title: "13c. Contextual Retrieval 문맥 부착 청킹과 결합", path: "/pre-mid/unit-03/13c-contextual-retrieval-chunk-enrichment.html" },
        { title: "13d. [선택] Parent-Child 청킹과 Multi-Query · Self-Query", path: "/pre-mid/unit-03/13d-parent-child-and-multiquery-retrievers.html" },
        { title: "14. FlashRank 리랭킹(재정렬) 원리와 2단 결합", path: "/pre-mid/unit-03/14-reranking-with-flashrank.html" },
        { title: "14b. 멀티모달 Vision PDF 표 · 차트 RAG", path: "/pre-mid/unit-03/14b-multimodal-vision-pdf-table-chart-rag.html" },
        { title: "15. 3종 캐시 구분과 첫 LangSmith 실행 기록 열기", path: "/pre-mid/unit-03/15-three-caches-and-first-trace.html" },
        { title: "16. 출처가 보이는 Streamlit RAG 챗봇 통합 실습", path: "/pre-mid/unit-03/16-streamlit-rag-chatbot.html" },
        { title: "MP-05. 근거를 보여 주는 도서관 답변 카드", path: "/pre-mid/unit-03/mp05-hr-policy-hybrid-rag-citation-chatbot.html" }
      ]
    },
    {
      group: "Unit 04 · OpenAI SDK 5대 워크플로 패턴",
      items: [
        { title: "00. 단일 호출을 넘어 워크플로와 자율 에이전트로", path: "/pre-mid/unit-04/index.html" },
        { title: "01. 프롬프트 체이닝 ① 단계 분리의 원리", path: "/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html" },
        { title: "02. 프롬프트 체이닝 ② 중간 출력 검사와 누락 추적", path: "/pre-mid/unit-04/02-chaining-intermediate-debugging.html" },
        { title: "03. 라우팅 ① 구조화 의도 분류기 설계", path: "/pre-mid/unit-04/03-routing-classification.html" },
        { title: "04. 라우팅 ② Python 분기 실행과 누락 정보 재질문", path: "/pre-mid/unit-04/04-routing-clarification-and-dispatch.html" },
        { title: "05. 병렬화 기초: async/await와 AsyncOpenAI", path: "/pre-mid/unit-04/05-python-async-for-llm.html" },
        { title: "06. 병렬화 ① 다관점 동시 호출(asyncio.gather)과 종합", path: "/pre-mid/unit-04/06-parallelization-and-partial-retry.html" },
        { title: "06b. [선택] 병렬화 ② 부분 실패 재시도와 fail-closed", path: "/pre-mid/unit-04/06b-partial-retry-and-fail-closed.html" },
        { title: "MP-06. 배송과 환불 문의 나누기", path: "/pre-mid/unit-04/mp06-intent-router-and-parallel-product-briefing.html" },
        { title: "07. 오케스트레이터–워커 ① 동적 과제 계획과 상한 통제", path: "/pre-mid/unit-04/07-orchestrator-dynamic-planning.html" },
        { title: "08. 오케스트레이터–워커 ② 워커 실행과 보고서 취합", path: "/pre-mid/unit-04/08-workers-execution-and-synthesis.html" },
        { title: "09. 평가자–최적화 ① 생성 · 평가 · 피드백 루프", path: "/pre-mid/unit-04/09-evaluator-optimizer-loop.html" },
        { title: "10. 평가자–최적화 ② 3가지 종료 조건과 안전장치", path: "/pre-mid/unit-04/10-stopping-conditions-and-guardrails.html" },
        { title: "11. Streamlit 단계별 중간 결과 추적기 통합 실습", path: "/pre-mid/unit-04/11-streamlit-workflow-inspector.html" },
        { title: "MP-07. 빠진 정보를 찾아 공지 고치기", path: "/pre-mid/unit-04/mp07-code-blog-reviewer-and-travel-planner.html" }
      ]
    },
    {
      group: "Unit 05 · LangGraph 상태 그래프와 검색 교정 RAG",
      items: [
        { title: "00. LangGraph 상태 그래프(StateGraph) 전체 지도", path: "/pre-mid/unit-05/index.html" },
        { title: "01. 상태(State) 설계와 TypedDict 화이트보드", path: "/pre-mid/unit-05/01-state-schema-and-typeddict.html" },
        { title: "02. Node · Edge · compile() 가장 작은 그래프", path: "/pre-mid/unit-05/02-nodes-edges-first-graph.html" },
        { title: "03. 리듀서(Reducer) 원리: 덮어쓰기와 누적하기", path: "/pre-mid/unit-05/03-reducers-overwrite-vs-append.html" },
        { title: "04. 조건부 간선(add_conditional_edges) 분기 제어", path: "/pre-mid/unit-05/04-conditional-edges.html" },
        { title: "05. 순환(Loop) 재작성과 안전한 종료 제어", path: "/pre-mid/unit-05/05-loops-and-termination.html" },
        { title: "05b. Send로 구현하는 동적 병렬 분기(Map-Reduce)", path: "/pre-mid/unit-05/05b-send-dynamic-map-reduce.html" },
        { title: "05c. [선택] 서브그래프(Subgraphs)와 다계층 모듈화", path: "/pre-mid/unit-05/05c-subgraphs-modular-and-nested-schemas.html" },
        { title: "06. 대화 메시지 상태와 add_messages 리듀서", path: "/pre-mid/unit-05/06-messages-state-and-reducer.html" },
        { title: "07. 체크포인터 · 스레드 격리와 interrupt_before · 타임 트래블", path: "/pre-mid/unit-05/07-checkpointer-and-threads.html" },
        { title: "07b. Functional API(@entrypoint · @task)와 내구 실행", path: "/pre-mid/unit-05/07b-functional-api-entrypoint-and-task.html" },
        { title: "07c. [선택] LangGraph 스트리밍 5대 모드와 이벤트 제어", path: "/pre-mid/unit-05/07c-langgraph-streaming-modes-and-events.html" },
        { title: "08. RAG 그래프 ① Unit 03 Retriever 노드 연결", path: "/pre-mid/unit-05/08-retriever-node-integration.html" },
        { title: "09. RAG 그래프 ② 배송 등급 · 판본 시행일 판별", path: "/pre-mid/unit-05/09-target-resolution-and-metadata.html" },
        { title: "10. RAG 그래프 ③ 근거 적합성과 복합 질문 충분성 판정", path: "/pre-mid/unit-05/10-evidence-grading-node.html" },
        { title: "11. RAG 그래프 ④ 조건 보존 질의 재작성과 재검색", path: "/pre-mid/unit-05/11-query-rewrite-and-retry.html" },
        { title: "12. RAG 그래프 ⑤ 답변 보류 노드와 CRAG 완주", path: "/pre-mid/unit-05/12-abstain-node-and-full-crag.html" },
        { title: "12b. [선택] CRAG · Self-RAG · Adaptive-RAG 비교 확장", path: "/pre-mid/unit-05/12b-self-rag-and-adaptive-rag.html" },
        { title: "13. 경로가 보이는 Streamlit LangGraph 챗봇 통합 실습", path: "/pre-mid/unit-05/13-streamlit-graph-path-app.html" },
        { title: "MP-08. 답할 수 없으면 멈추는 안내 그래프", path: "/pre-mid/unit-05/mp08-self-verifying-legal-policy-graph-advisor.html" }
      ]
    },
    {
      group: "Unit 06 · LangSmith 추적과 RAG 평가 게이트",
      items: [
        { title: "00. LLMOps와 LangSmith 핵심 개념 입문", path: "/pre-mid/unit-06/index.html" },
        { title: "01. LangSmith 추적 기초(@traceable · Run 트리)", path: "/pre-mid/unit-06/01-langsmith-setup-and-first-trace.html" },
        { title: "02. 메타데이터 · 태그 기록과 실행 조건 필터링", path: "/pre-mid/unit-06/02-tags-metadata-and-filtering.html" },
        { title: "03. 실패 Trace 진단: 검색 누락과 생성 오독 구분", path: "/pre-mid/unit-06/03-failure-trace-a-vs-b-diagnosis.html" },
        { title: "04. 골든 데이터셋 설계와 dev · holdout 분리", path: "/pre-mid/unit-06/04-golden-dataset-design.html" },
        { title: "05. 자동 평가자 ① 코드 기반 인용 · 보류 정밀 채점", path: "/pre-mid/unit-06/05-rule-based-evaluators.html" },
        { title: "06. 자동 평가자 ② LLM-as-a-Judge 근거성(Groundedness)", path: "/pre-mid/unit-06/06-llm-as-judge-groundedness.html" },
        { title: "06b. [선택] RAGAS 한국어 합성 테스트셋과 4대 지표 평가", path: "/pre-mid/unit-06/06b-ragas-korean-testset-and-metrics.html" },
        { title: "07. 기준선(Baseline) 측정: LCEL과 LangGraph CRAG 비교", path: "/pre-mid/unit-06/07-baseline-lcel-vs-langgraph.html" },
        { title: "08. 단일 변수 통제 실험과 정답 순위 · 토큰 비교", path: "/pre-mid/unit-06/08-controlled-experiment.html" },
        { title: "09. 채택 판단(SHIP / HOLD) 게이트와 회귀 VETO", path: "/pre-mid/unit-06/09-ship-hold-decision-gate.html" },
        { title: "10. 신규 실패의 회귀 등록과 중간 프로젝트 연결", path: "/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html" },
        { title: "MP-09. 검색 결과 두 벌을 비교하는 점검표", path: "/pre-mid/unit-06/mp09-rag-audit-ragas-and-ship-hold-report.html" }
      ]
    },
    {
      group: "중간 프로젝트 · 바이브 코딩과 명세 설계",
      items: [
        { title: "00. 프롬프트 요행을 넘어 에이전틱 소프트웨어 공학으로", path: "/post-mid/unit-15/index.html" },
        { title: "01. 바이브 코딩 개요와 유료 플랜 모델 · Effort 전략", path: "/post-mid/unit-15/01-vibe-coding-overview-and-paradigm.html" },
        { title: "02. 실패하는 바이브 코딩 10대 케이스북", path: "/post-mid/unit-15/02-ten-vibe-coding-failure-cases.html" },
        { title: "03. 기본 지침(AGENTS.md · CLAUDE.md)과 컨텍스트 위생", path: "/post-mid/unit-15/03-agents-md-and-context-hygiene.html" },
        { title: "04. SDD 명세 주도 개발(EARS · specs/ · /plan)", path: "/post-mid/unit-15/04-spec-driven-development-pipeline.html" }
      ]
    },
    {
      group: "Unit 07 · 에이전트 진화 지도와 도구·MCP 연결",
      items: [
        { title: "00. 에이전트 엔지니어링 5단계 진화 지도", path: "/post-mid/unit-07/index.html" },
        { title: "01. Function Calling 원리와 수동 도구 실행 루프", path: "/post-mid/unit-07/01-function-calling-and-tool-loop.html" },
        { title: "02. 매뉴얼 검색(Retriever Tool)과 주문 원장 조회 결합", path: "/post-mid/unit-07/02-retriever-tool-and-db-read-tools.html" },
        { title: "03. 수동 루프와 ToolNode 그래프 · create_agent 정책", path: "/post-mid/unit-07/03-toolnode-and-create-agent.html" },
        { title: "04. 미들웨어 6단계 훅 생명주기와 내장 미들웨어", path: "/post-mid/unit-07/04-middleware-lifecycle-and-prebuilt.html" },
        { title: "05. 미들웨어 체이닝과 동적 라우팅 워크플로", path: "/post-mid/unit-07/05-agentic-workflows-5stages-with-create-agent.html" },
        { title: "06. MCP 프로토콜 구조와 로컬 MCP 서버(MCPServer) 구축", path: "/post-mid/unit-07/06-mcp-architecture-and-fastmcp-server.html" },
        { title: "07. 상용 · 공식 MCP 선별 기준과 LangGraph 연동", path: "/post-mid/unit-07/07-commercial-mcp-servers-with-langgraph.html" }
      ]
    },
    {
      group: "Unit 08 · 컨텍스트 엔지니어링과 하네스 통제",
      items: [
        { title: "00. 컨텍스트 엔지니어링과 하네스 통제 전체 지도", path: "/post-mid/unit-08/index.html" },
        { title: "01. 동적 도구 노출 제어와 런타임 필터링", path: "/post-mid/unit-08/01-mcp-client-and-tool-exposure-control.html" },
        { title: "02. SKILL.md 구조와 점진적 공개(적시 로딩)", path: "/post-mid/unit-08/02-skill-progressive-disclosure-basics.html" },
        { title: "03. 상시 적재와 온디맨드 Skill 토큰 · 정확도 비교", path: "/post-mid/unit-08/03-skill-routing-and-token-budget.html" },
        { title: "04. 단기 기억 압축(trim · RemoveMessage · 요약)", path: "/post-mid/unit-08/04-short-term-compaction-trim-and-summary.html" },
        { title: "05. 교차 스레드 LangGraph Store와 네임스페이스", path: "/post-mid/unit-08/05-long-term-memory-store-and-namespaces.html" },
        { title: "06. 런타임 동적 주입과 3단계 기억 격리 검증", path: "/post-mid/unit-08/06-runtime-context-and-3step-isolation-test.html" },
        { title: "MP-10. 친구별 음료 취향 기억하기", path: "/post-mid/unit-08/mp10-vip-concierge-skill-and-semantic-memory.html" },
        { title: "07. 읽기 · 쓰기 분리와 HumanInTheLoopMiddleware", path: "/post-mid/unit-08/07-read-write-separation-and-hitl-interrupt.html" },
        { title: "08. Streamlit 승인 앱으로 승인 · 수정 · 반려 검증", path: "/post-mid/unit-08/08-hitl-streamlit-approval-chatbot.html" },
        { title: "09. 간접 프롬프트 인젝션 방어와 한국어 PIIMiddleware", path: "/post-mid/unit-08/09-indirect-prompt-injection-and-pii-guardrails.html" }
      ]
    },
    {
      group: "Unit 09 · 루프 엔지니어링과 멀티에이전트 그래프",
      items: [
        { title: "00. 결과 수렴과 역할 분업: 루프와 그래프 엔지니어링", path: "/post-mid/unit-09/index.html" },
        { title: "01. 자체 평가 함정 극복: GEV와 타입 안전 도구 계약", path: "/post-mid/unit-09/01-gev-verification-and-typesafe-contracts.html" },
        { title: "02. 실행 궤적(Trajectory) 점검과 외부 상태 단언 기초", path: "/post-mid/unit-09/02-agent-trajectory-and-state-assertion-intro.html" },
        { title: "03. 서브에이전트(Subagent) 위임과 컨텍스트 격리", path: "/post-mid/unit-09/03-subagent-delegation-and-context-isolation.html" },
        { title: "04. 단일 에이전트와 서브에이전트 토큰 · 호출 기록 대조", path: "/post-mid/unit-09/04-single-vs-subagent-token-and-trace-audit.html" },
        { title: "05. 병렬 조사와 서브에이전트 오케스트레이터", path: "/post-mid/unit-09/05-parallel-and-orchestrator-workflows.html" },
        { title: "06. 멀티에이전트 핸드오프와 Swarm 제어권 이양", path: "/post-mid/unit-09/06-multi-agent-handoffs-and-swarm.html" },
        { title: "07. Supervisor 패턴과 2팀 계층형 멀티에이전트", path: "/post-mid/unit-09/07-supervisor-and-hierarchical-agent-teams.html" },
        { title: "MP-11. 부산 상담 시간 조회하기", path: "/post-mid/unit-09/mp11-mcp-multi-agent-research-team.html" }
      ]
    },
    {
      group: "Unit 10 · 통합 자율 하네스 Deep Agents",
      items: [
        { title: "00. 5대 기법의 수렴: 통합 하네스 Deep Agents 지도", path: "/post-mid/unit-10/index.html" },
        { title: "01. Deep Agents 아키텍처와 가상 파일 시스템 오프로딩", path: "/post-mid/unit-10/01-deep-agents-virtual-fs-and-composite-backend.html" },
        { title: "02. 코딩 · 분석 하네스: 지침 · 스킬 · 서브에이전트 · 검수", path: "/post-mid/unit-10/02-coding-and-analysis-harness-skills-subagents.html" },
        { title: "03. Deep Agents 파일 수정 결재(HITL)와 승인·거절 재개 점검", path: "/post-mid/unit-10/03-harness-guardrails-hitl-and-deterministic-testing.html" }
      ]
    },
    {
      group: "Unit 11 · PostgreSQL과 비동기 데이터 접근",
      items: [
        { title: "00. 에이전트를 위한 관계형 DB와 트랜잭션 개요", path: "/post-mid/unit-11/index.html" },
        { title: "01. 로컬 PostgreSQL 연결과 관계형 스키마(PK · FK · CHECK)", path: "/post-mid/unit-11/01-postgres-setup-and-relational-schema.html" },
        { title: "02. SELECT · WHERE · 정렬과 NULL 안전 조건 필터링", path: "/post-mid/unit-11/02-sql-select-where-order.html" },
        { title: "03. JOIN 테이블 결합과 GROUP BY · HAVING 고객별 집계", path: "/post-mid/unit-11/03-sql-join-and-group-by.html" },
        { title: "04. INSERT · UPDATE · DELETE 바인딩과 SQL 인젝션 차단", path: "/post-mid/unit-11/04-dml-parameter-binding-and-sql-injection.html" },
        { title: "05. 트랜잭션 원자성(COMMIT · ROLLBACK)과 부분 변경 복구", path: "/post-mid/unit-11/05-transactions-commit-rollback-isolation.html" },
        { title: "06. 비동기 DB 커넥션 풀(AsyncConnectionPool)과 수명 주기", path: "/post-mid/unit-11/06-async-psycopg-pool-and-session-lifecycle.html" },
        { title: "07. 읽기 전용 Text-to-SQL 에이전트와 쿼리 자가 교정", path: "/post-mid/unit-11/07-text-to-sql-agent-and-guardrails.html" }
      ]
    },
    {
      group: "Unit 12 · 운영 RAG와 AgentEvals 에이전트 평가",
      items: [
        { title: "00. 실서비스 에이전트 품질 평가 전체 지도", path: "/post-mid/unit-12/index.html" },
        { title: "01. End-to-End 단일 Trace와 5대 버전 매니페스트", path: "/post-mid/unit-12/01-service-end-to-end-trace-and-version-manifest.html" },
        { title: "02. 운영 RAG 심화 평가: 기준일 · 개정판 분기 3분리 채점", path: "/post-mid/unit-12/02-production-rag-temporal-and-citation-eval.html" },
        { title: "03. AgentEvals ① 도구 호출 궤적 4모드와 인자 정합성", path: "/post-mid/unit-12/03-agentevals-trajectory-match-modes.html" },
        { title: "04. AgentEvals ② 조회 · HITL 선행과 PostgreSQL 부수 효과 감사", path: "/post-mid/unit-12/04-approval-order-and-db-side-effect-audit.html" },
        { title: "04b. AgentEvals 멀티턴 사용자 시뮬레이션과 회귀 검증", path: "/post-mid/unit-12/04b-multiturn-user-simulation-openevals.html" },
        { title: "05. 기준선과 후보 버전 품질 · 지연 · 비용(USD) 파레토 비교", path: "/post-mid/unit-12/05-cost-latency-quality-pareto-comparison.html" },
        { title: "MP-14. 간식 주문 합계 검산하기", path: "/post-mid/unit-12/mp14-csv-eda-deep-agent-and-ci-deploy-gate.html" }
      ]
    },
    {
      group: "Unit 13 · 영속 메모리와 FastAPI 모델 서비스",
      items: [
        { title: "00. 영속 메모리 · FastAPI 백엔드 · API 계약 인수 개요", path: "/post-mid/unit-13/index.html" },
        { title: "01. 전반부 매뉴얼의 pgvector 이관과 Chroma 기준선 대조", path: "/post-mid/unit-13/01-pgvector-migration-and-chroma-comparison.html" },
        { title: "02. PostgresSaver · PostgresStore 영속 전환과 재연결 복원", path: "/post-mid/unit-13/02-postgressaver-and-postgresstore-persistence.html" },
        { title: "03. FastAPI 비동기 lifespan 커넥션 풀 공유와 Pydantic 계약", path: "/post-mid/unit-13/03-fastapi-async-lifespan-and-pydantic-contracts.html" },
        { title: "03a. 첫 JSON 모델 서비스(POST /api/ask) 구축과 실행", path: "/post-mid/unit-13/03a-json-model-service.html" },
        { title: "04. 에이전트 SSE 스트리밍과 /resume 승인 재개 엔드포인트", path: "/post-mid/unit-13/04-sse-streaming-and-hitl-resume-endpoints.html" },
        { title: "05. 인증 세션(user_id)과 스레드 소유권 검증 · 403 차단", path: "/post-mid/unit-13/05-session-auth-and-thread-ownership-guard.html" },
        { title: "06. 서버 간 토큰 인증 · 오류 계약과 타임아웃 보호", path: "/post-mid/unit-13/06-service-auth-and-errors.html" },
        { title: "07. OpenAPI 명세 읽기와 httpx 클라이언트 계약 인수 검사", path: "/post-mid/unit-13/07-api-contract-handoff.html" },
        { title: "MP-13. 고객사 수를 묻는 API 조회기", path: "/post-mid/unit-13/mp13-sales-text2sql-and-fastapi-sse-console.html" }
      ]
    },
    {
      group: "Unit 14 · Docker·AWS 배포와 CI/CD 운영",
      items: [
        { title: "00. 모델 API 운영과 Docker · AWS · CI/CD 배포 개요", path: "/post-mid/unit-14/index.html" },
        { title: "01. Docker 진입 전 리눅스 · 네트워크 · 환경 변수 기초", path: "/post-mid/unit-14/01-linux-process-port-and-env-basics.html" },
        { title: "02. 레이어 캐시와 보안을 지키는 FastAPI Dockerfile 설계", path: "/post-mid/unit-14/02-dockerfile-layer-caching-and-api-image.html" },
        { title: "03. Docker Compose 멀티 컨테이너 · 내부 DNS · 영속 볼륨", path: "/post-mid/unit-14/03-docker-compose-api-postgres-and-volumes.html" },
        { title: "04. 컨테이너 장애 대비 PostgreSQL 스냅샷 백업과 복원", path: "/post-mid/unit-14/04-db-backup-restore-and-restart-drill.html" },
        { title: "05. AWS 배포 선행 가드레일: IAM · 보안 그룹 · 과금 알림", path: "/post-mid/unit-14/05-aws-iam-security-group-and-billing-alarm.html" },
        { title: "06. AWS EC2 배포 절차 · 리버스 프록시(Nginx) · 복구 런북", path: "/post-mid/unit-14/06-aws-ec2-deploy-reverse-proxy-and-runbook.html" },
        { title: "07. CI 자동화를 위한 pytest 비동기 API · 권한 · 동시성 스위트", path: "/post-mid/unit-14/07-pytest-api-and-agent-smoke-suite.html" },
        { title: "08. 시험 배포(Canary) 모니터링과 지연 · 오류율 · 피드백 집계", path: "/post-mid/unit-14/08-canary-monitoring-and-feedback-collection.html" },
        { title: "09. 운영 사고 Trace 재현 · 수리 · 회귀 편입과 Holdout 승인", path: "/post-mid/unit-14/09-production-incident-to-regression-loop.html" },
        { title: "10. CI 회귀 검사기(run_deploy_gate.py)와 배포 차단 게이트", path: "/post-mid/unit-14/10-ci-regression-gate-and-deploy-blocker.html" },
        { title: "11. GitHub Actions CI/CD 파이프라인과 배포 자동 차단", path: "/post-mid/unit-14/11-github-actions-cicd-and-deploy-gate.html" }
      ]
    },
    {
      group: "Unit 15 · 최종 프로젝트와 DayPilot 실습",
      items: [
        { title: "05. 실용 DDD와 브라운필드 레거시 리팩터링", path: "/post-mid/unit-15/05-practical-ddd-and-brownfield-refactoring.html" },
        { title: "06. 에이전틱 TDD와 테스트 변조 방지", path: "/post-mid/unit-15/06-agentic-tdd-and-anti-tampering.html" },
        { title: "07. 하네스 ① Skills 생태계 활용과 커스텀 제작", path: "/post-mid/unit-15/07-harness-skills-ecosystem-and-custom.html" },
        { title: "08. 하네스 ② 필수 외부 MCP와 커스텀 MCPServer", path: "/post-mid/unit-15/08-harness-mcp-ecosystem-and-fastmcp.html" },
        { title: "09. 하네스 ③ Hooks 보안 차단과 자동 품질 게이트", path: "/post-mid/unit-15/09-harness-hooks-security-and-quality-gate.html" },
        { title: "10. 하네스 ④ Subagents와 git worktree 적대적 감사", path: "/post-mid/unit-15/10-harness-subagents-and-git-worktree.html" },
        { title: "11. DayPilot 실전 ① PostgreSQL · FastAPI · 에이전트 구축", path: "/post-mid/unit-15/11-daypilot-fullstack-backend-and-agent.html" },
        { title: "12. DayPilot 실전 ② React · TS 프론트엔드와 브라우저 E2E", path: "/post-mid/unit-15/12-daypilot-react-frontend-and-browser-e2e.html" }
      ]
    },
    {
      group: "부록 A · 프로덕션 심화·금융 규제·GraphRAG",
      isAppendix: true,
      items: [
        { title: "A-00. 부록 A 전체 지도와 상황별 발췌 가이드", path: "/appendix/index.html" },
        { title: "A-01. LLM 서빙(KV Cache · 양자화)과 오픈웨이트 · 파인튜닝", path: "/appendix/01-llm-inference-openweights-and-finetuning.html" },
        { title: "A-02. uv · pytest 실전과 LCEL 복원력 · st.write_stream", path: "/appendix/02-uv-pytest-lcel-resilience-and-streaming.html" },
        { title: "A-03. 증분 색인(RecordManager) · 문서 ACL · pgvector 튜닝", path: "/appendix/03-incremental-indexing-and-document-acl-rag.html" },
        { title: "A-04. AI 기본법 · 금소법과 MCP 2.x OAuth · Store 삭제권", path: "/appendix/04-fintech-regulation-mcp2-oauth-and-store-governance.html" },
        { title: "A-05. 상용 FastAPI: JWT · Argon2 · 429 쿼터 · RFC 9457", path: "/appendix/05-production-jwt-auth-rate-limit-and-rfc9457.html" },
        { title: "A-06. Alembic 무중단 마이그레이션 · 443 TLS · SAST 게이트", path: "/appendix/06-alembic-migrations-tls-docker-and-sast-gate.html" },
        { title: "A-07. 휴먼 평가(Cohen's κ · Bootstrap CI) · 합성셋 · FinOps", path: "/appendix/07-human-eval-alignment-synthetic-data-and-finops.html" },
        { title: "A-08. 다형식 오피스(MarkItDown) RAG와 음성 AI(STT/TTS)", path: "/appendix/08-multiformat-markitdown-and-voice-agent-workshop.html" },
        { title: "A-09. 자동 레드팀(Red Teaming)과 ASR 정량 보안 리포트", path: "/appendix/09-automated-red-teaming-and-asr-security-report.html" },
        { title: "A-10. 취업 · 프로젝트 마감 핸드북(루브릭 · ADR · 면접 15선)", path: "/appendix/10-career-interview-adr-postmortem-handbook.html" },
        { title: "A-11. GraphRAG ① 인메모리 지식 그래프 구축과 Local 탐색", path: "/appendix/11-graphrag-knowledge-graph-and-local-search.html" },
        { title: "A-12. GraphRAG ② 인메모리 커뮤니티 요약(Global)과 라우팅", path: "/appendix/12-graphrag-community-summary-and-hybrid-routing.html" },
        { title: "A-13. GraphRAG ③ PostgreSQL pgvector + WITH RECURSIVE", path: "/appendix/13-postgresql-pgvector-recursive-graphrag.html" },
        { title: "A-14. GraphRAG ④ Neo4j Cypher · Text2Cypher와 3단계 비교", path: "/appendix/14-neo4j-cypher-and-text2cypher-graphrag.html" }
      ]
    },
    {
      group: "부록 C · Python 설계 패턴과 Git 심화",
      isAppendix: true,
      items: [
        { title: "C-00. Python 설계와 리팩터링 · Git 심화 개요", path: "/appendix-c/index.html" },
        { title: "C-01. Strategy와 Factory로 처리 방식 바꾸기", path: "/appendix-c/01-strategy-factory.html" },
        { title: "C-02. Adapter와 Decorator로 외부 기능 연결하기", path: "/appendix-c/02-adapter-decorator.html" },
        { title: "C-03. Protocol과 의존성 주입", path: "/appendix-c/03-protocol-injection.html" },
        { title: "C-04. 리팩터링과 계약 테스트", path: "/appendix-c/04-contract-tests.html" },
        { title: "C-05. Git worktree로 두 브랜치 함께 열기", path: "/appendix-c/05-git-worktree.html" }
      ]
    },
    {
      group: "부록 D · 에이전트 심화 확장 실습",
      isAppendix: true,
      items: [
        { title: "D-01. TypeSafe Jev 기초와 LangChain Decisions API", path: "/post-mid/unit-09/01b-typesafe-jev-basics-and-langchain-decisions.html" },
        { title: "D-02. LangGraph Jev 라우팅과 AutoMode · ModelRouter", path: "/post-mid/unit-09/01c-typesafe-jev-langgraph-and-agent-middleware.html" },
        { title: "D-03. 환불 요청을 사람에게 넘기는 분류기(MP-12)", path: "/post-mid/unit-08/mp12-pii-guardrail-and-hitl-approval-desk.html" },
        { title: "D-04. A2A 프로토콜 원격 에이전트 위임 호출", path: "/post-mid/unit-13/04b-a2a-remote-agent-delegation.html" },
        { title: "D-05. 범용 Pandas EDA · 시각화 데이터 분석 에이전트", path: "/post-mid/unit-10/04-pandas-eda-data-analysis-agent.html" },
        { title: "D-06. GEPA 자동 프롬프트 최적화와 Holdout 판정", path: "/post-mid/unit-12/05b-gepa-reflective-prompt-optimization.html" }
      ]
    },
    {
      group: "선택 실습 · 스트리밍 웹 화면 구현",
      isAppendix: true,
      items: [
        { title: "UI-06. 웹 프론트엔드 기초: DOM 이벤트와 ID 상태 렌더링", path: "/post-mid/unit-15/ui-06-web-dom-events-and-state-rendering.html" },
        { title: "UI-07. 브라우저 fetch + ReadableStream SSE 파서와 오류 UI", path: "/post-mid/unit-15/ui-07-fetch-sse-stream-reader-and-error-ui.html" },
        { title: "UI-08. 스트리밍 + HITL 승인 카드 풀스택 웹 콘솔 통합 실습", path: "/post-mid/unit-15/ui-08-hitl-approval-card-and-end-to-end-ui.html" },
        { title: "UI-09. 프로젝트 화면 권장 범위와 스트리밍 보일러플레이트", path: "/post-mid/unit-15/ui-09-frontend-scope-and-project-boilerplate-guide.html" }
      ]
    }
  ];

  function escapeHtmlText(str) {
    if (window.CourseSyntaxHL && window.CourseSyntaxHL.escapeHtmlText) {
      return window.CourseSyntaxHL.escapeHtmlText(str);
    }
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  let syntaxHlPromise = null;
  function ensureSyntaxHighlighterLoaded() {
    if (window.CourseSyntaxHL) {
      return Promise.resolve(window.CourseSyntaxHL);
    }
    if (syntaxHlPromise) return syntaxHlPromise;

    syntaxHlPromise = new Promise((resolve) => {
      let appScriptSrc = "";
      try {
        if (document.currentScript && document.currentScript.getAttribute("src")) {
          appScriptSrc = document.currentScript.getAttribute("src");
        } else {
          const found = document.querySelector('script[src*="app.js"]');
          if (found) appScriptSrc = found.getAttribute("src") || "";
        }
      } catch (_) {}

      const hlSrc = appScriptSrc
        ? appScriptSrc.replace(/app\.js(\?[^#]*)?$/, "syntax-hl.js$1")
        : "assets/js/syntax-hl.js";

      const existing = document.querySelector('script[src*="syntax-hl.js"]');
      if (existing) {
        if (window.CourseSyntaxHL) {
          resolve(window.CourseSyntaxHL);
          return;
        }
        existing.addEventListener("load", () => resolve(window.CourseSyntaxHL || null), { once: true });
        existing.addEventListener("error", () => resolve(null), { once: true });
        return;
      }

      const script = document.createElement("script");
      script.src = hlSrc;
      script.async = false;
      script.onload = () => resolve(window.CourseSyntaxHL || null);
      script.onerror = () => resolve(null);
      (document.head || document.documentElement).appendChild(script);
    });
    return syntaxHlPromise;
  }

  // 즉시 syntax-hl.js 로드 시작 (DOMContentLoaded 이전 프리로드)
  ensureSyntaxHighlighterLoaded();

  let microLabsPromise = null;
  function ensureMicroLabsLoaded() {
    if (window.CourseMicroLabs) {
      return Promise.resolve(window.CourseMicroLabs);
    }
    if (microLabsPromise) return microLabsPromise;

    microLabsPromise = new Promise((resolve) => {
      let appScriptSrc = "";
      try {
        const found = document.querySelector('script[src*="app.js"]');
        if (found) appScriptSrc = found.getAttribute("src") || "";
      } catch (_) {}

      const mlSrc = appScriptSrc
        ? appScriptSrc.replace(/app\.js(\?[^#]*)?$/, "micro-labs.js$1")
        : "assets/js/micro-labs.js";

      const existing = document.querySelector('script[src*="micro-labs.js"]');
      if (existing) {
        if (window.CourseMicroLabs) {
          resolve(window.CourseMicroLabs);
          return;
        }
        existing.addEventListener("load", () => resolve(window.CourseMicroLabs || null), { once: true });
        existing.addEventListener("error", () => resolve(null), { once: true });
        return;
      }

      const script = document.createElement("script");
      script.src = mlSrc;
      script.async = false;
      script.onload = () => resolve(window.CourseMicroLabs || null);
      script.onerror = () => resolve(null);
      (document.head || document.documentElement).appendChild(script);
    });
    return microLabsPromise;
  }

  function initMicroLabs() {
    if (!document.querySelector(".micro-lab")) return;
    ensureMicroLabsLoaded().then((ml) => {
      if (ml && typeof ml.initAll === "function") {
        ml.initAll(document);
      }
    });
  }

  let lgFlowPromise = null;
  function ensureLgFlowLoaded() {
    if (window.CourseLgFlow) {
      return Promise.resolve(window.CourseLgFlow);
    }
    if (lgFlowPromise) return lgFlowPromise;

    lgFlowPromise = new Promise((resolve) => {
      let appScriptSrc = "";
      try {
        const found = document.querySelector('script[src*="app.js"]');
        if (found) appScriptSrc = found.getAttribute("src") || "";
      } catch (_) {}

      const lfSrc = appScriptSrc
        ? appScriptSrc.replace(/app\.js(\?[^#]*)?$/, "lg-flow.js$1")
        : "assets/js/lg-flow.js";

      const existing = document.querySelector('script[src*="lg-flow.js"]');
      if (existing) {
        if (window.CourseLgFlow) {
          resolve(window.CourseLgFlow);
          return;
        }
        existing.addEventListener("load", () => resolve(window.CourseLgFlow || null), { once: true });
        existing.addEventListener("error", () => resolve(null), { once: true });
        return;
      }

      const script = document.createElement("script");
      script.src = lfSrc;
      script.async = false;
      script.onload = () => resolve(window.CourseLgFlow || null);
      script.onerror = () => resolve(null);
      (document.head || document.documentElement).appendChild(script);
    });
    return lgFlowPromise;
  }

  function initLgFlows() {
    if (!document.querySelector(".lg-flow")) return;
    ensureLgFlowLoaded().then((lf) => {
      if (lf && typeof lf.initAll === "function") {
        lf.initAll(document);
      }
    });
  }

  function detectCodeMode(pre, text) {
    if (pre.classList.contains("nb-output-pre") || pre.closest(".nb-output")) {
      return null;
    }
    const header = pre.previousElementSibling;
    if (header && header.classList.contains("code-block-header")) {
      const label = (header.textContent || "").toLowerCase();
      if (label.includes("cypher") || label.includes("neo4j")) {
        return "cypher";
      }
      if (label.includes("yaml") || label.includes("yml") || label.includes("compose") || label.includes("github actions")) {
        return "yaml";
      }
      if (
        label.includes("shell") ||
        label.includes("bash") ||
        label.includes("terminal") ||
        label.includes("powershell") ||
        label.includes("dockerfile")
      ) {
        return "shell";
      }
      if (label.includes("json") && !label.includes("bash") && !label.includes("python")) {
        return "json";
      }
      if (label.includes("typescript") || label.includes("javascript") || label.includes("tsx") || label.includes("jsx")) {
        return "jsts";
      }
      if (label.includes("sql") && !label.includes("python")) {
        return "sql";
      }
      if (label.includes("traceback")) {
        return "traceback";
      }
      return "python";
    }
    const ioPanel = pre.closest(".io-panel");
    if (ioPanel) {
      const panelHdr = ioPanel.querySelector(".io-panel-header");
      if (panelHdr && panelHdr.classList.contains("output")) {
        return null;
      }
      if (
        /(?:^|\n)\s*(?:from\s+\w+|import\s+\w+|def\s+\w+|class\s+\w+|@\w+|#\s|[A-Za-z_]\w*\s*(?:=|\(|\.|\[))/.test(text)
      ) {
        return "python";
      }
    }
    return null;
  }

  function applyVsCodeSyntaxHighlighting() {
    const hl = window.CourseSyntaxHL;
    if (!hl) return;
    document.querySelectorAll("pre > code").forEach((codeEl) => {
      if (codeEl.dataset.vscodeHighlighted === "1") return;
      const pre = codeEl.parentElement;
      if (!pre) return;
      const { fullText } = hl.extractTextAndHighlights(codeEl);
      if (!fullText) return;

      const mode = detectCodeMode(pre, fullText);
      if (!mode) {
        hl.normalizePlainCodeHighlights(codeEl);
        return;
      }
      hl.highlightCodeElement(codeEl, mode);
    });
  }

  function formatTipBodyHtml(rawTip) {
    const safe = escapeHtmlText(String(rawTip || ""));
    return safe
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  }

  function initCodeHighlightPopovers() {
    const interactiveSpans = document.querySelectorAll("span.code-hl.code-hl-interactive[data-tip]");
    if (!interactiveSpans.length) return;

    const popover = document.createElement("div");
    popover.className = "code-hl-popover";
    popover.id = "code-hl-popover";
    popover.setAttribute("role", "dialog");
    popover.setAttribute("aria-label", "핵심 코드 해설");
    popover.setAttribute("data-placement", "bottom");
    popover.innerHTML = `
      <div class="code-hl-popover-arrow"></div>
      <div class="code-hl-popover-head">
        <span class="code-hl-popover-badge" id="code-hl-popover-title">💡 핵심 코드 해설</span>
        <div class="code-hl-popover-controls">
          <span class="code-hl-popover-step" id="code-hl-popover-step"></span>
          <button type="button" class="code-hl-popover-btn" id="code-hl-prev-btn" aria-label="이전 강조 코드" title="이전 강조 코드">‹</button>
          <button type="button" class="code-hl-popover-btn" id="code-hl-next-btn" aria-label="다음 강조 코드" title="다음 강조 코드">›</button>
          <button type="button" class="code-hl-popover-btn" id="code-hl-close-btn" aria-label="해설 닫기" title="닫기 (Esc)">✕</button>
        </div>
      </div>
      <code class="code-hl-popover-snippet" id="code-hl-popover-snippet"></code>
      <div class="code-hl-popover-body" id="code-hl-popover-body"></div>
    `;
    document.body.appendChild(popover);

    const titleEl = popover.querySelector("#code-hl-popover-title");
    const stepEl = popover.querySelector("#code-hl-popover-step");
    const prevBtn = popover.querySelector("#code-hl-prev-btn");
    const nextBtn = popover.querySelector("#code-hl-next-btn");
    const closeBtn = popover.querySelector("#code-hl-close-btn");
    const snippetEl = popover.querySelector("#code-hl-popover-snippet");
    const bodyEl = popover.querySelector("#code-hl-popover-body");

    let activePre = null;
    let activeGroupId = null;

    function getGroupsInPre(pre) {
      const order = [];
      const map = new Map();
      pre.querySelectorAll("span.code-hl.code-hl-interactive[data-tip]").forEach((sp) => {
        const gid = sp.getAttribute("data-hl-group") || "default";
        if (!map.has(gid)) {
          const entry = { groupId: gid, spans: [], tip: sp.getAttribute("data-tip") || "", title: sp.getAttribute("data-tip-title") || "" };
          map.set(gid, entry);
          order.push(entry);
        }
        map.get(gid).spans.push(sp);
      });
      return order;
    }

    function clearOpenHighlight() {
      document.querySelectorAll("span.code-hl.is-popover-open").forEach((el) => {
        el.classList.remove("is-popover-open");
      });
    }

    function closePopover() {
      clearOpenHighlight();
      popover.classList.remove("open");
      activePre = null;
      activeGroupId = null;
    }

    function positionPopoverForSpans(spans) {
      if (!spans || !spans.length) return;
      let topEdge = Infinity;
      let bottomEdge = -Infinity;
      let leftEdge = Infinity;
      let rightEdge = -Infinity;

      spans.forEach((sp) => {
        const r = sp.getBoundingClientRect();
        if (r.width === 0 && r.height === 0) return;
        if (r.top < topEdge) topEdge = r.top;
        if (r.bottom > bottomEdge) bottomEdge = r.bottom;
        if (r.left < leftEdge) leftEdge = r.left;
        if (r.right > rightEdge) rightEdge = r.right;
      });

      if (!isFinite(topEdge)) return;
      if (bottomEdge < 56 || topEdge > window.innerHeight - 24) {
        closePopover();
        return;
      }

      const popRect = popover.getBoundingClientRect();
      const popW = popRect.width || Math.min(430, window.innerWidth - 24);
      const popH = popRect.height || 150;
      const margin = 12;
      const gap = 10;

      let placement = "bottom";
      let top = bottomEdge + gap;
      if (top + popH > window.innerHeight - margin && topEdge - gap - popH >= 64) {
        placement = "top";
        top = topEdge - gap - popH;
      } else if (top + popH > window.innerHeight - margin) {
        top = Math.max(68, window.innerHeight - popH - margin);
      }

      const anchorCenterX = Math.min(leftEdge + 90, (leftEdge + rightEdge) / 2);
      let left = anchorCenterX - 36;
      left = Math.max(margin, Math.min(left, window.innerWidth - popW - margin));

      const arrowLeft = Math.max(18, Math.min(popW - 28, anchorCenterX - left - 5));
      popover.setAttribute("data-placement", placement);
      popover.style.top = `${Math.round(top)}px`;
      popover.style.left = `${Math.round(left)}px`;
      popover.style.setProperty("--arrow-left", `${Math.round(arrowLeft)}px`);
    }

    function openGroup(pre, groupId) {
      const groups = getGroupsInPre(pre);
      const idx = groups.findIndex((g) => g.groupId === groupId);
      if (idx === -1) return;
      const target = groups[idx];

      clearOpenHighlight();
      target.spans.forEach((sp) => sp.classList.add("is-popover-open"));
      activePre = pre;
      activeGroupId = groupId;

      titleEl.textContent = target.title ? `💡 ${target.title}` : "💡 핵심 코드 해설";
      if (groups.length > 1) {
        stepEl.textContent = `${idx + 1} / ${groups.length}`;
        stepEl.style.display = "";
        prevBtn.style.display = "";
        nextBtn.style.display = "";
        prevBtn.disabled = idx === 0;
        nextBtn.disabled = idx === groups.length - 1;
      } else {
        stepEl.textContent = "";
        stepEl.style.display = "none";
        prevBtn.style.display = "none";
        nextBtn.style.display = "none";
      }

      const snippetLines = target.spans.map((s) => (s.textContent || "").trim()).filter(Boolean);
      snippetEl.textContent = snippetLines.slice(0, 3).join("\n") + (snippetLines.length > 3 ? "\n..." : "");
      bodyEl.innerHTML = formatTipBodyHtml(target.tip);

      popover.classList.add("open");
      positionPopoverForSpans(target.spans);
    }

    function stepGroup(delta) {
      if (!activePre || !activeGroupId) return;
      const groups = getGroupsInPre(activePre);
      const idx = groups.findIndex((g) => g.groupId === activeGroupId);
      const nextIdx = idx + delta;
      if (nextIdx < 0 || nextIdx >= groups.length) return;
      const nextEntry = groups[nextIdx];
      const firstSpan = nextEntry.spans[0];
      if (firstSpan) {
        const r = firstSpan.getBoundingClientRect();
        if (r.top < 80 || r.bottom > window.innerHeight - 80) {
          firstSpan.scrollIntoView({ block: "center", behavior: "smooth" });
        }
      }
      openGroup(activePre, nextEntry.groupId);
    }

    prevBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      stepGroup(-1);
    });
    nextBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      stepGroup(1);
    });
    closeBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      closePopover();
    });

    document.addEventListener("mouseover", (e) => {
      const sp = e.target.closest && e.target.closest("span.code-hl.code-hl-interactive[data-tip]");
      document.querySelectorAll("span.code-hl.is-group-hover").forEach((el) => el.classList.remove("is-group-hover"));
      if (!sp) return;
      const pre = sp.closest("pre");
      const gid = sp.getAttribute("data-hl-group");
      if (pre && gid) {
        pre.querySelectorAll(`span.code-hl[data-hl-group="${CSS.escape(gid)}"]`).forEach((el) => {
          el.classList.add("is-group-hover");
        });
      }
    });

    document.addEventListener("click", (e) => {
      const sp = e.target.closest && e.target.closest("span.code-hl.code-hl-interactive[data-tip]");
      if (sp) {
        const sel = window.getSelection && window.getSelection();
        if (sel && sel.toString().trim().length > 0) return;
        const pre = sp.closest("pre");
        const gid = sp.getAttribute("data-hl-group") || "default";
        if (activePre === pre && activeGroupId === gid && popover.classList.contains("open")) {
          closePopover();
        } else if (pre) {
          openGroup(pre, gid);
        }
        return;
      }
      if (popover.classList.contains("open") && !popover.contains(e.target)) {
        closePopover();
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && popover.classList.contains("open")) {
        closePopover();
        return;
      }
      if (popover.classList.contains("open") && (e.key === "ArrowLeft" || e.key === "ArrowRight")) {
        const tag = (document.activeElement && document.activeElement.tagName) || "";
        if (tag !== "INPUT" && tag !== "TEXTAREA") {
          if (e.key === "ArrowLeft") stepGroup(-1);
          if (e.key === "ArrowRight") stepGroup(1);
        }
      }
      if (e.key === "Enter" || e.key === " ") {
        const sp = e.target.closest && e.target.closest("span.code-hl.code-hl-interactive[data-tip]");
        if (sp) {
          e.preventDefault();
          const pre = sp.closest("pre");
          const gid = sp.getAttribute("data-hl-group") || "default";
          if (pre) openGroup(pre, gid);
        }
      }
    });

    window.addEventListener(
      "scroll",
      () => {
        if (!activePre || !activeGroupId || !popover.classList.contains("open")) return;
        const groups = getGroupsInPre(activePre);
        const cur = groups.find((g) => g.groupId === activeGroupId);
        if (cur) positionPopoverForSpans(cur.spans);
      },
      { passive: true }
    );

    window.addEventListener("resize", () => {
      if (!activePre || !activeGroupId || !popover.classList.contains("open")) return;
      const groups = getGroupsInPre(activePre);
      const cur = groups.find((g) => g.groupId === activeGroupId);
      if (cur) positionPopoverForSpans(cur.spans);
    });

    document.querySelectorAll(".agent-tab-btn").forEach((btn) => {
      btn.addEventListener("click", closePopover);
    });
  }
  function getCurrentLogicalPath() {
    const meta = document.body.getAttribute("data-page");
    if (meta) return meta;
    let p = window.location.pathname;
    if (p === "/" || p === "") return "/index.html";
    if (p.endsWith("/")) return p + "index.html";
    return p;
  }

  function resolveRelativeHref(fromLogical, toLogical) {
    const fromParts = fromLogical.split("/").filter(Boolean);
    fromParts.pop();
    const toParts = toLogical.split("/").filter(Boolean);
    let i = 0;
    while (i < fromParts.length && i < toParts.length && fromParts[i] === toParts[i]) {
      i++;
    }
    const up = new Array(fromParts.length - i).fill("..");
    const down = toParts.slice(i);
    const rel = up.concat(down).join("/");
    return rel || "./index.html";
  }

  function getCompletedSet() {
    try {
      // 기존 수강생의 완료 표시를 개편된 강의 경로로 이어 줍니다.
      const moved = {
        "/post-mid/unit-10b/01-deep-agents-virtual-fs-and-composite-backend.html": "/post-mid/unit-10/01-deep-agents-virtual-fs-and-composite-backend.html",
        "/post-mid/unit-10b/04-pandas-eda-data-analysis-agent.html": "/post-mid/unit-10/04-pandas-eda-data-analysis-agent.html",
        "/post-mid/unit-10b/index.html": "/post-mid/unit-10/index.html",
        "/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html": "/post-mid/unit-10/02-coding-and-analysis-harness-skills-subagents.html",
        "/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html": "/post-mid/unit-10/03-harness-guardrails-hitl-and-deterministic-testing.html",
        "/post-mid/unit-09/01-deep-agents-virtual-fs-and-composite-backend.html": "/post-mid/unit-10/01-deep-agents-virtual-fs-and-composite-backend.html",
        "/post-mid/unit-09/02-coding-and-analysis-harness-skills-subagents.html": "/post-mid/unit-10/02-coding-and-analysis-harness-skills-subagents.html",
        "/post-mid/unit-09/03-harness-guardrails-hitl-and-deterministic-testing.html": "/post-mid/unit-10/03-harness-guardrails-hitl-and-deterministic-testing.html",
        "/post-mid/unit-09/04-pandas-eda-data-analysis-agent.html": "/post-mid/unit-10/04-pandas-eda-data-analysis-agent.html",
        "/post-mid/unit-07/03a2-middleware-lifecycle-and-prebuilt.html": "/post-mid/unit-07/04-middleware-lifecycle-and-prebuilt.html",
        "/post-mid/unit-07/03b-agentic-workflows-5stages-with-create-agent.html": "/post-mid/unit-07/05-agentic-workflows-5stages-with-create-agent.html",
        "/post-mid/unit-10/04-skill-progressive-disclosure-basics.html": "/post-mid/unit-08/02-skill-progressive-disclosure-basics.html",
        "/post-mid/unit-10/05-skill-routing-and-token-budget.html": "/post-mid/unit-08/03-skill-routing-and-token-budget.html",
        "/post-mid/unit-10/06-short-term-compaction-trim-and-summary.html": "/post-mid/unit-08/04-short-term-compaction-trim-and-summary.html",
        "/post-mid/unit-10/07-long-term-memory-store-and-namespaces.html": "/post-mid/unit-08/05-long-term-memory-store-and-namespaces.html",
        "/post-mid/unit-10/08-runtime-context-and-3step-isolation-test.html": "/post-mid/unit-08/06-runtime-context-and-3step-isolation-test.html",
        "/post-mid/unit-10/mp10-vip-concierge-skill-and-semantic-memory.html": "/post-mid/unit-08/mp10-vip-concierge-skill-and-semantic-memory.html",
        "/post-mid/unit-10/09-mcp-architecture-and-fastmcp-server.html": "/post-mid/unit-07/06-mcp-architecture-and-fastmcp-server.html",
        "/post-mid/unit-10/09b-commercial-mcp-servers-with-langgraph.html": "/post-mid/unit-07/07-commercial-mcp-servers-with-langgraph.html",
        "/post-mid/unit-10/10-mcp-client-and-tool-exposure-control.html": "/post-mid/unit-08/01-mcp-client-and-tool-exposure-control.html",
        "/post-mid/unit-10/11-subagent-delegation-and-context-isolation.html": "/post-mid/unit-09/03-subagent-delegation-and-context-isolation.html",
        "/post-mid/unit-10/12-single-vs-subagent-token-and-trace-audit.html": "/post-mid/unit-09/04-single-vs-subagent-token-and-trace-audit.html",
        "/post-mid/unit-10/12b-parallel-and-orchestrator-workflows.html": "/post-mid/unit-09/05-parallel-and-orchestrator-workflows.html",
        "/post-mid/unit-10/12c-multi-agent-handoffs-and-swarm.html": "/post-mid/unit-09/06-multi-agent-handoffs-and-swarm.html",
        "/post-mid/unit-10/12d-supervisor-and-hierarchical-agent-teams.html": "/post-mid/unit-09/07-supervisor-and-hierarchical-agent-teams.html",
        "/post-mid/unit-10/mp11-mcp-multi-agent-research-team.html": "/post-mid/unit-09/mp11-mcp-multi-agent-research-team.html",
        "/post-mid/unit-10/13-read-write-separation-and-hitl-interrupt.html": "/post-mid/unit-08/07-read-write-separation-and-hitl-interrupt.html",
        "/post-mid/unit-10/13b-hitl-streamlit-approval-chatbot.html": "/post-mid/unit-08/08-hitl-streamlit-approval-chatbot.html",
        "/post-mid/unit-10/14-indirect-prompt-injection-and-pii-guardrails.html": "/post-mid/unit-08/09-indirect-prompt-injection-and-pii-guardrails.html",
        "/post-mid/unit-10/mp12-pii-guardrail-and-hitl-approval-desk.html": "/post-mid/unit-08/mp12-pii-guardrail-and-hitl-approval-desk.html",
        "/post-mid/unit-10/15-gev-verification-and-typesafe-contracts.html": "/post-mid/unit-09/01-gev-verification-and-typesafe-contracts.html",
        "/post-mid/unit-10/15b-typesafe-jev-basics-and-langchain-decisions.html": "/post-mid/unit-09/01b-typesafe-jev-basics-and-langchain-decisions.html",
        "/post-mid/unit-10/15c-typesafe-jev-langgraph-and-agent-middleware.html": "/post-mid/unit-09/01c-typesafe-jev-langgraph-and-agent-middleware.html",
        "/post-mid/unit-10/16-agent-trajectory-and-state-assertion-intro.html": "/post-mid/unit-09/02-agent-trajectory-and-state-assertion-intro.html",
        "/post-mid/unit-11/06-ci-regression-gate-and-deploy-blocker.html": "/post-mid/unit-14/10-ci-regression-gate-and-deploy-blocker.html",
        "/post-mid/unit-11/index.html": "/post-mid/unit-12/index.html",
        "/post-mid/unit-11/08-production-incident-to-regression-loop.html": "/post-mid/unit-14/09-production-incident-to-regression-loop.html",
        "/post-mid/unit-11/01-service-end-to-end-trace-and-version-manifest.html": "/post-mid/unit-12/01-service-end-to-end-trace-and-version-manifest.html",
        "/post-mid/unit-11/07-canary-monitoring-and-feedback-collection.html": "/post-mid/unit-14/08-canary-monitoring-and-feedback-collection.html",
        "/post-mid/unit-11/05b-gepa-reflective-prompt-optimization.html": "/post-mid/unit-12/05b-gepa-reflective-prompt-optimization.html",
        "/post-mid/unit-11/05-cost-latency-quality-pareto-comparison.html": "/post-mid/unit-12/05-cost-latency-quality-pareto-comparison.html",
        "/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html": "/post-mid/unit-12/04-approval-order-and-db-side-effect-audit.html",
        "/post-mid/unit-11/04b-multiturn-user-simulation-openevals.html": "/post-mid/unit-12/04b-multiturn-user-simulation-openevals.html",
        "/post-mid/unit-11/03-agentevals-trajectory-match-modes.html": "/post-mid/unit-12/03-agentevals-trajectory-match-modes.html",
        "/post-mid/unit-11/02-production-rag-temporal-and-citation-eval.html": "/post-mid/unit-12/02-production-rag-temporal-and-citation-eval.html",
        "/post-mid/unit-11/mp14-csv-eda-deep-agent-and-ci-deploy-gate.html": "/post-mid/unit-12/mp14-csv-eda-deep-agent-and-ci-deploy-gate.html",
        "/post-mid/unit-10/07-pytest-api-and-agent-smoke-suite.html": "/post-mid/unit-14/07-pytest-api-and-agent-smoke-suite.html",
        "/post-mid/unit-10/index.html": "/post-mid/unit-14/index.html",
        "/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html": "/post-mid/unit-14/06-aws-ec2-deploy-reverse-proxy-and-runbook.html",
        "/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html": "/post-mid/unit-14/11-github-actions-cicd-and-deploy-gate.html",
        "/post-mid/unit-10/02-dockerfile-layer-caching-and-api-image.html": "/post-mid/unit-14/02-dockerfile-layer-caching-and-api-image.html",
        "/post-mid/unit-10/01-linux-process-port-and-env-basics.html": "/post-mid/unit-14/01-linux-process-port-and-env-basics.html",
        "/post-mid/unit-10/03-docker-compose-api-postgres-and-volumes.html": "/post-mid/unit-14/03-docker-compose-api-postgres-and-volumes.html",
        "/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html": "/post-mid/unit-14/04-db-backup-restore-and-restart-drill.html",
        "/post-mid/unit-10/05-aws-iam-security-group-and-billing-alarm.html": "/post-mid/unit-14/05-aws-iam-security-group-and-billing-alarm.html",
        "/post-mid/unit-07/10-mcp-client-and-tool-exposure-control.html": "/post-mid/unit-08/01-mcp-client-and-tool-exposure-control.html",
        "/post-mid/unit-07/07-long-term-memory-store-and-namespaces.html": "/post-mid/unit-08/05-long-term-memory-store-and-namespaces.html",
        "/post-mid/unit-07/16-agent-trajectory-and-state-assertion-intro.html": "/post-mid/unit-09/02-agent-trajectory-and-state-assertion-intro.html",
        "/post-mid/unit-07/13-read-write-separation-and-hitl-interrupt.html": "/post-mid/unit-08/07-read-write-separation-and-hitl-interrupt.html",
        "/post-mid/unit-07/15b-typesafe-jev-basics-and-langchain-decisions.html": "/post-mid/unit-09/01b-typesafe-jev-basics-and-langchain-decisions.html",
        "/post-mid/unit-07/12-single-vs-subagent-token-and-trace-audit.html": "/post-mid/unit-09/04-single-vs-subagent-token-and-trace-audit.html",
        "/post-mid/unit-07/11-subagent-delegation-and-context-isolation.html": "/post-mid/unit-09/03-subagent-delegation-and-context-isolation.html",
        "/post-mid/unit-07/15-gev-verification-and-typesafe-contracts.html": "/post-mid/unit-09/01-gev-verification-and-typesafe-contracts.html",
        "/post-mid/unit-07/08-runtime-context-and-3step-isolation-test.html": "/post-mid/unit-08/06-runtime-context-and-3step-isolation-test.html",
        "/post-mid/unit-07/09b-commercial-mcp-servers-with-langgraph.html": "/post-mid/unit-07/07-commercial-mcp-servers-with-langgraph.html",
        "/post-mid/unit-07/12b-parallel-and-orchestrator-workflows.html": "/post-mid/unit-09/05-parallel-and-orchestrator-workflows.html",
        "/post-mid/unit-07/mp12-pii-guardrail-and-hitl-approval-desk.html": "/post-mid/unit-08/mp12-pii-guardrail-and-hitl-approval-desk.html",
        "/post-mid/unit-07/15c-typesafe-jev-langgraph-and-agent-middleware.html": "/post-mid/unit-09/01c-typesafe-jev-langgraph-and-agent-middleware.html",
        "/post-mid/unit-07/mp11-mcp-multi-agent-research-team.html": "/post-mid/unit-09/mp11-mcp-multi-agent-research-team.html",
        "/post-mid/unit-07/09-mcp-architecture-and-fastmcp-server.html": "/post-mid/unit-07/06-mcp-architecture-and-fastmcp-server.html",
        "/post-mid/unit-07/04-skill-progressive-disclosure-basics.html": "/post-mid/unit-08/02-skill-progressive-disclosure-basics.html",
        "/post-mid/unit-07/mp10-vip-concierge-skill-and-semantic-memory.html": "/post-mid/unit-08/mp10-vip-concierge-skill-and-semantic-memory.html",
        "/post-mid/unit-07/14-indirect-prompt-injection-and-pii-guardrails.html": "/post-mid/unit-08/09-indirect-prompt-injection-and-pii-guardrails.html",
        "/post-mid/unit-07/06-short-term-compaction-trim-and-summary.html": "/post-mid/unit-08/04-short-term-compaction-trim-and-summary.html",
        "/post-mid/unit-07/12d-supervisor-and-hierarchical-agent-teams.html": "/post-mid/unit-09/07-supervisor-and-hierarchical-agent-teams.html",
        "/post-mid/unit-07/12c-multi-agent-handoffs-and-swarm.html": "/post-mid/unit-09/06-multi-agent-handoffs-and-swarm.html",
        "/post-mid/unit-07/05-skill-routing-and-token-budget.html": "/post-mid/unit-08/03-skill-routing-and-token-budget.html",
        "/post-mid/unit-07/13b-hitl-streamlit-approval-chatbot.html": "/post-mid/unit-08/08-hitl-streamlit-approval-chatbot.html",
        "/post-mid/unit-09/03a-json-model-service.html": "/post-mid/unit-13/03a-json-model-service.html",
        "/post-mid/unit-09/index.html": "/post-mid/unit-13/index.html",
        "/post-mid/unit-09/01-pgvector-migration-and-chroma-comparison.html": "/post-mid/unit-13/01-pgvector-migration-and-chroma-comparison.html",
        "/post-mid/unit-09/06-service-auth-and-errors.html": "/post-mid/unit-13/06-service-auth-and-errors.html",
        "/post-mid/unit-09/mp13-sales-text2sql-and-fastapi-sse-console.html": "/post-mid/unit-13/mp13-sales-text2sql-and-fastapi-sse-console.html",
        "/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html": "/post-mid/unit-13/03-fastapi-async-lifespan-and-pydantic-contracts.html",
        "/post-mid/unit-09/07-api-contract-handoff.html": "/post-mid/unit-13/07-api-contract-handoff.html",
        "/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html": "/post-mid/unit-13/05-session-auth-and-thread-ownership-guard.html",
        "/post-mid/unit-09/04-sse-streaming-and-hitl-resume-endpoints.html": "/post-mid/unit-13/04-sse-streaming-and-hitl-resume-endpoints.html",
        "/post-mid/unit-09/04b-a2a-remote-agent-delegation.html": "/post-mid/unit-13/04b-a2a-remote-agent-delegation.html",
        "/post-mid/unit-09/02-postgressaver-and-postgresstore-persistence.html": "/post-mid/unit-13/02-postgressaver-and-postgresstore-persistence.html",
        "/post-mid/unit-08/03-sql-join-and-group-by.html": "/post-mid/unit-11/03-sql-join-and-group-by.html",
        "/post-mid/unit-08/02-sql-select-where-order.html": "/post-mid/unit-11/02-sql-select-where-order.html",
        "/post-mid/unit-08/index.html": "/post-mid/unit-11/index.html",
        "/post-mid/unit-08/04-dml-parameter-binding-and-sql-injection.html": "/post-mid/unit-11/04-dml-parameter-binding-and-sql-injection.html",
        "/post-mid/unit-08/06-async-psycopg-pool-and-session-lifecycle.html": "/post-mid/unit-11/06-async-psycopg-pool-and-session-lifecycle.html",
        "/post-mid/unit-08/01-postgres-setup-and-relational-schema.html": "/post-mid/unit-11/01-postgres-setup-and-relational-schema.html",
        "/post-mid/unit-08/07-text-to-sql-agent-and-guardrails.html": "/post-mid/unit-11/07-text-to-sql-agent-and-guardrails.html",
        "/post-mid/unit-08/05-transactions-commit-rollback-isolation.html": "/post-mid/unit-11/05-transactions-commit-rollback-isolation.html",
        "/post-mid/unit-12/04-spec-driven-development-pipeline.html": "/post-mid/unit-15/04-spec-driven-development-pipeline.html",
        "/post-mid/unit-12/index.html": "/post-mid/unit-15/index.html",
        "/post-mid/unit-12/ui-06-web-dom-events-and-state-rendering.html": "/post-mid/unit-15/ui-06-web-dom-events-and-state-rendering.html",
        "/post-mid/unit-12/08-harness-mcp-ecosystem-and-fastmcp.html": "/post-mid/unit-15/08-harness-mcp-ecosystem-and-fastmcp.html",
        "/post-mid/unit-12/09-harness-hooks-security-and-quality-gate.html": "/post-mid/unit-15/09-harness-hooks-security-and-quality-gate.html",
        "/post-mid/unit-12/ui-07-fetch-sse-stream-reader-and-error-ui.html": "/post-mid/unit-15/ui-07-fetch-sse-stream-reader-and-error-ui.html",
        "/post-mid/unit-12/01-vibe-coding-overview-and-paradigm.html": "/post-mid/unit-15/01-vibe-coding-overview-and-paradigm.html",
        "/post-mid/unit-12/10-harness-subagents-and-git-worktree.html": "/post-mid/unit-15/10-harness-subagents-and-git-worktree.html",
        "/post-mid/unit-12/06-agentic-tdd-and-anti-tampering.html": "/post-mid/unit-15/06-agentic-tdd-and-anti-tampering.html",
        "/post-mid/unit-12/02-ten-vibe-coding-failure-cases.html": "/post-mid/unit-15/02-ten-vibe-coding-failure-cases.html",
        "/post-mid/unit-12/11-daypilot-fullstack-backend-and-agent.html": "/post-mid/unit-15/11-daypilot-fullstack-backend-and-agent.html",
        "/post-mid/unit-12/05-practical-ddd-and-brownfield-refactoring.html": "/post-mid/unit-15/05-practical-ddd-and-brownfield-refactoring.html",
        "/post-mid/unit-12/ui-09-frontend-scope-and-project-boilerplate-guide.html": "/post-mid/unit-15/ui-09-frontend-scope-and-project-boilerplate-guide.html",
        "/post-mid/unit-12/03-agents-md-and-context-hygiene.html": "/post-mid/unit-15/03-agents-md-and-context-hygiene.html",
        "/post-mid/unit-12/ui-08-hitl-approval-card-and-end-to-end-ui.html": "/post-mid/unit-15/ui-08-hitl-approval-card-and-end-to-end-ui.html",
        "/post-mid/unit-12/12-daypilot-react-frontend-and-browser-e2e.html": "/post-mid/unit-15/12-daypilot-react-frontend-and-browser-e2e.html",
        "/post-mid/unit-12/07-harness-skills-ecosystem-and-custom.html": "/post-mid/unit-15/07-harness-skills-ecosystem-and-custom.html",

        "/post-mid/unit-09/06-web-dom-events-and-state-rendering.html": "/post-mid/unit-15/ui-06-web-dom-events-and-state-rendering.html",
        "/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html": "/post-mid/unit-15/ui-07-fetch-sse-stream-reader-and-error-ui.html",
        "/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html": "/post-mid/unit-15/ui-08-hitl-approval-card-and-end-to-end-ui.html",
        "/post-mid/unit-09/09-frontend-scope-and-project-boilerplate-guide.html": "/post-mid/unit-15/ui-09-frontend-scope-and-project-boilerplate-guide.html",
        "/pre-mid/unit-01/12-track-b-strategy-factory.html": "/appendix-c/01-strategy-factory.html",
        "/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html": "/appendix-c/02-adapter-decorator.html",
        "/pre-mid/unit-01/14-git-basics-branch-worktree.html": "/pre-mid/unit-01/12-git-basics-branch.html",
        "/pre-mid/unit-01/15-github-pr-conflict-repro.html": "/pre-mid/unit-01/13-github-pr-conflict-repro.html",
      };
      const saved = localStorage.getItem("hk_toss_done_v3");
      if (saved !== null) return new Set(JSON.parse(saved));
      const done = JSON.parse(localStorage.getItem("hk_toss_done_v2") || "[]");
      return new Set(done.map(path => moved[path] || path));
    } catch (_) {
      return new Set();
    }
  }

  function saveCompletedSet(set) {
    try {
      localStorage.setItem("hk_toss_done_v3", JSON.stringify(Array.from(set)));
    } catch (_) {}
  }

  const AGENT_STORAGE_KEY = "hk_toss_preferred_agent";
  const VALID_AGENTS = new Set(["claude", "codex", "agy"]);

  function getPreferredAgent() {
    try {
      const saved = localStorage.getItem(AGENT_STORAGE_KEY);
      if (saved && VALID_AGENTS.has(saved)) {
        return saved;
      }
    } catch (_) {}
    return "claude";
  }

  function savePreferredAgent(agent) {
    if (!VALID_AGENTS.has(agent)) return;
    try {
      localStorage.setItem(AGENT_STORAGE_KEY, agent);
    } catch (_) {}
  }

  function applyAgentSelectionToAll(agent) {
    document.querySelectorAll(".agent-tabs").forEach((container) => {
      container.querySelectorAll(".agent-tab-btn").forEach((btn) => {
        const isMatch = btn.getAttribute("data-agent") === agent;
        btn.classList.toggle("active", isMatch);
        btn.setAttribute("aria-selected", isMatch ? "true" : "false");
        btn.setAttribute("tabindex", isMatch ? "0" : "-1");
      });
      container.querySelectorAll(".agent-tab-panel").forEach((panel) => {
        const isMatch = panel.getAttribute("data-agent") === agent;
        panel.classList.toggle("active", isMatch);
      });
    });
  }

  function initSyncedAgentTabs() {
    const tabGroups = document.querySelectorAll(".agent-tabs");
    if (!tabGroups.length) return;

    applyAgentSelectionToAll(getPreferredAgent());

    function switchAgentKeepingViewport(anchorBtn, targetAgent) {
      if (!targetAgent || !VALID_AGENTS.has(targetAgent)) return;
      const prevTop = anchorBtn.getBoundingClientRect().top;
      applyAgentSelectionToAll(targetAgent);
      savePreferredAgent(targetAgent);
      const htmlEl = document.documentElement;
      const prevScrollBehavior = htmlEl.style.scrollBehavior;
      htmlEl.style.scrollBehavior = "auto";
      window.scrollBy(0, anchorBtn.getBoundingClientRect().top - prevTop);
      htmlEl.style.scrollBehavior = prevScrollBehavior;
    }

    tabGroups.forEach((container) => {
      const buttons = Array.from(container.querySelectorAll(".agent-tab-btn"));
      buttons.forEach((btn, idx) => {
        btn.addEventListener("click", function () {
          const targetAgent = btn.getAttribute("data-agent");
          switchAgentKeepingViewport(btn, targetAgent);
        });

        btn.addEventListener("keydown", function (e) {
          if (e.key !== "ArrowLeft" && e.key !== "ArrowRight" && e.key !== "Home" && e.key !== "End") {
            return;
          }
          e.preventDefault();
          let nextIdx = idx;
          if (e.key === "ArrowRight") {
            nextIdx = (idx + 1) % buttons.length;
          } else if (e.key === "ArrowLeft") {
            nextIdx = (idx - 1 + buttons.length) % buttons.length;
          } else if (e.key === "Home") {
            nextIdx = 0;
          } else if (e.key === "End") {
            nextIdx = buttons.length - 1;
          }
          const nextBtn = buttons[nextIdx];
          if (!nextBtn) return;
          const targetAgent = nextBtn.getAttribute("data-agent");
          switchAgentKeepingViewport(nextBtn, targetAgent);
          nextBtn.focus({ preventScroll: true });
        });
      });
    });
  }

  const OS_STORAGE_KEY = "hk_toss_preferred_os";
  const VALID_OS_TABS = new Set(["unix", "win"]);

  function detectDefaultOsTab() {
    try {
      const ua = (navigator.userAgent || "").toLowerCase();
      const plat = (navigator.platform || "").toLowerCase();
      if (ua.includes("windows") || plat.includes("win")) {
        return "win";
      }
    } catch (_) {}
    return "unix";
  }

  function getPreferredOsTab() {
    try {
      const saved = localStorage.getItem(OS_STORAGE_KEY);
      if (saved && VALID_OS_TABS.has(saved)) {
        return saved;
      }
    } catch (_) {}
    return detectDefaultOsTab();
  }

  function savePreferredOsTab(osTab) {
    if (!VALID_OS_TABS.has(osTab)) return;
    try {
      localStorage.setItem(OS_STORAGE_KEY, osTab);
    } catch (_) {}
  }

  function applyOsSelectionToAll(osTab) {
    document.querySelectorAll(".os-tabs").forEach((container) => {
      container.querySelectorAll(".os-tab-btn").forEach((btn) => {
        const isMatch = btn.getAttribute("data-os-tab") === osTab;
        btn.classList.toggle("active", isMatch);
        btn.setAttribute("aria-selected", isMatch ? "true" : "false");
        btn.setAttribute("tabindex", isMatch ? "0" : "-1");
      });
      container.querySelectorAll(".os-tab-panel").forEach((panel) => {
        const isMatch = panel.getAttribute("data-os-tab") === osTab;
        panel.classList.toggle("active", isMatch);
      });
    });
  }

  function initSyncedOsTabs() {
    const tabGroups = document.querySelectorAll(".os-tabs");
    if (!tabGroups.length) return;

    applyOsSelectionToAll(getPreferredOsTab());

    function switchOsKeepingViewport(anchorBtn, targetOs) {
      if (!targetOs || !VALID_OS_TABS.has(targetOs)) return;
      const prevTop = anchorBtn.getBoundingClientRect().top;
      applyOsSelectionToAll(targetOs);
      savePreferredOsTab(targetOs);
      const htmlEl = document.documentElement;
      const prevScrollBehavior = htmlEl.style.scrollBehavior;
      htmlEl.style.scrollBehavior = "auto";
      window.scrollBy(0, anchorBtn.getBoundingClientRect().top - prevTop);
      htmlEl.style.scrollBehavior = prevScrollBehavior;
    }

    tabGroups.forEach((container) => {
      const buttons = Array.from(container.querySelectorAll(".os-tab-btn"));
      buttons.forEach((btn, idx) => {
        btn.addEventListener("click", function () {
          const targetOs = btn.getAttribute("data-os-tab");
          switchOsKeepingViewport(btn, targetOs);
        });

        btn.addEventListener("keydown", function (e) {
          if (e.key !== "ArrowLeft" && e.key !== "ArrowRight" && e.key !== "Home" && e.key !== "End") {
            return;
          }
          e.preventDefault();
          let nextIdx = idx;
          if (e.key === "ArrowRight") {
            nextIdx = (idx + 1) % buttons.length;
          } else if (e.key === "ArrowLeft") {
            nextIdx = (idx - 1 + buttons.length) % buttons.length;
          } else if (e.key === "Home") {
            nextIdx = 0;
          } else if (e.key === "End") {
            nextIdx = buttons.length - 1;
          }
          const nextBtn = buttons[nextIdx];
          if (!nextBtn) return;
          const targetOs = nextBtn.getAttribute("data-os-tab");
          switchOsKeepingViewport(nextBtn, targetOs);
          nextBtn.focus({ preventScroll: true });
        });
      });
    });
  }

  function initDiagramLightbox() {
    const imgs = Array.from(document.querySelectorAll(".diagram-card img, .screenshot-card img"));
    if (!imgs.length) return;

    document.querySelectorAll(".diagram-card .diagram-caption").forEach((cap) => {
      if (!cap.querySelector(".diagram-zoom-hint")) {
        const hint = document.createElement("span");
        hint.className = "diagram-zoom-hint";
        hint.textContent = "🔍 클릭해 확대";
        cap.appendChild(hint);
      }
    });

    const overlay = document.createElement("div");
    overlay.className = "diagram-lightbox";
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.setAttribute("aria-label", "다이어그램 확대 보기");
    overlay.innerHTML = `
      <button type="button" class="diagram-lightbox-close" aria-label="확대 닫기">✕ 닫기 (Esc)</button>
      <img src="" alt="" />
      <div class="diagram-lightbox-caption"></div>
    `;
    document.body.appendChild(overlay);

    const modalImg = overlay.querySelector("img");
    const modalCap = overlay.querySelector(".diagram-lightbox-caption");
    const closeBtn = overlay.querySelector(".diagram-lightbox-close");

    function closeLightbox() {
      overlay.classList.remove("open");
    }

    imgs.forEach((img) => {
      img.addEventListener("click", () => {
        const src = img.getAttribute("src");
        if (!src) return;
        modalImg.setAttribute("src", src);
        modalImg.setAttribute("alt", img.getAttribute("alt") || "");
        const card = img.closest(".diagram-card, .screenshot-card");
        const capEl = card ? card.querySelector(".diagram-caption") : null;
        let capText = capEl ? capEl.textContent || "" : img.getAttribute("alt") || "";
        capText = capText.replace("🔍 클릭해 확대", "").trim();
        modalCap.textContent = capText;
        overlay.classList.add("open");
      });
    });

    closeBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      closeLightbox();
    });
    overlay.addEventListener("click", closeLightbox);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && overlay.classList.contains("open")) {
        closeLightbox();
      }
    });
  }

  function initWorkflowSimulators() {
    const sims = Array.from(document.querySelectorAll(".wf-sim"));
    if (!sims.length) return;

    const prefersReduced =
      typeof window.matchMedia === "function" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    sims.forEach((sim) => {
      const intervalMs = Math.max(1600, parseInt(sim.getAttribute("data-interval") || "2900", 10) || 2900);
      const prevBtn = sim.querySelector(".wf-prev");
      const nextBtn = sim.querySelector(".wf-next");
      const playBtn = sim.querySelector(".wf-play");
      const scenarioTabs = Array.from(sim.querySelectorAll(".wf-scenario-tab"));
      const scenarios = Array.from(sim.querySelectorAll(".wf-scenario"));
      if (!scenarios.length) return;

      let activeScenarioIdx = Math.max(
        0,
        scenarios.findIndex((sc) => sc.classList.contains("active"))
      );
      let stepIdx = 0;
      let isPlaying = false;
      let inViewport = true;
      let hoverPaused = false;
      let timerId = null;

      // 각 시나리오마다 스텝 도트 바 자동 주입 (선언 시 생략 가능)
      scenarios.forEach((sc) => {
        const stepsWrap = sc.querySelector(".wf-steps");
        const steps = Array.from(sc.querySelectorAll(".wf-step"));
        if (stepsWrap && steps.length > 1 && !sc.querySelector(".wf-dots")) {
          const dotsBar = document.createElement("div");
          dotsBar.className = "wf-dots";
          steps.forEach((_, idx) => {
            const dot = document.createElement("button");
            dot.type = "button";
            dot.className = "wf-dot" + (idx === 0 ? " active" : "");
            dot.setAttribute("aria-label", `${idx + 1}단계 보기`);
            dot.addEventListener("click", () => {
              isPlaying = false;
              updatePlayButton();
              renderStep(idx);
            });
            dotsBar.appendChild(dot);
          });
          sc.insertBefore(dotsBar, stepsWrap);
        }
      });

      function getCurrentScenario() {
        return scenarios[activeScenarioIdx] || scenarios[0];
      }

      function renderStep(nextStepIdx) {
        const sc = getCurrentScenario();
        if (!sc) return;
        const steps = Array.from(sc.querySelectorAll(".wf-step"));
        if (!steps.length) return;

        stepIdx = ((nextStepIdx % steps.length) + steps.length) % steps.length;
        steps.forEach((st, i) => st.classList.toggle("active", i === stepIdx));

        const dots = Array.from(sc.querySelectorAll(".wf-dot"));
        dots.forEach((d, i) => d.classList.toggle("active", i === stepIdx));

        const curStep = steps[stepIdx];
        const activeIds = (curStep.getAttribute("data-active") || "")
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean);
        const status = (curStep.getAttribute("data-status") || "flow").trim();
        const visitedAttr = (curStep.getAttribute("data-visited") || "")
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean);

        const nodes = Array.from(sc.querySelectorAll(".wf-track .wf-node"));
        const edges = Array.from(sc.querySelectorAll(".wf-track .wf-edge"));

        let firstActiveDomIdx = -1;
        let lastActiveDomIdx = -1;
        nodes.forEach((nd, nIdx) => {
          const nid = (nd.getAttribute("data-node") || "").trim();
          if (activeIds.includes(nid)) {
            if (firstActiveDomIdx === -1) firstActiveDomIdx = nIdx;
            lastActiveDomIdx = nIdx;
          }
        });

        nodes.forEach((nd, nIdx) => {
          const nid = (nd.getAttribute("data-node") || "").trim();
          nd.classList.remove("is-active", "is-paused", "is-blocked", "is-done", "is-visited", "is-dimmed");
          if (activeIds.includes(nid)) {
            if (status === "pause") nd.classList.add("is-paused");
            else if (status === "block") nd.classList.add("is-blocked");
            else if (status === "done") nd.classList.add("is-done");
            else nd.classList.add("is-active");
          } else if (visitedAttr.length ? visitedAttr.includes(nid) : firstActiveDomIdx > -1 && nIdx < firstActiveDomIdx) {
            nd.classList.add("is-visited");
          }
        });

        edges.forEach((ed, eIdx) => {
          ed.classList.remove("is-passed", "is-flowing");
          if (firstActiveDomIdx > 0 && eIdx === firstActiveDomIdx - 1) {
            ed.classList.add("is-flowing");
          } else if (lastActiveDomIdx > 0 && eIdx < firstActiveDomIdx - 1) {
            ed.classList.add("is-passed");
          } else if (status === "done" && lastActiveDomIdx > -1 && eIdx < lastActiveDomIdx) {
            ed.classList.add("is-passed");
          }
        });
      }

      function updatePlayButton() {
        if (!playBtn) return;
        playBtn.textContent = isPlaying ? "⏸ 자동재생" : "▶ 자동재생";
        playBtn.classList.toggle("is-playing", isPlaying);
      }

      function restartTimer() {
        if (timerId) {
          clearInterval(timerId);
          timerId = null;
        }
        if (isPlaying && inViewport && !hoverPaused) {
          timerId = setInterval(() => {
            renderStep(stepIdx + 1);
          }, intervalMs);
        }
      }

      if (prevBtn) {
        prevBtn.addEventListener("click", () => {
          isPlaying = false;
          updatePlayButton();
          restartTimer();
          renderStep(stepIdx - 1);
        });
      }
      if (nextBtn) {
        nextBtn.addEventListener("click", () => {
          isPlaying = false;
          updatePlayButton();
          restartTimer();
          renderStep(stepIdx + 1);
        });
      }
      if (playBtn) {
        playBtn.addEventListener("click", () => {
          isPlaying = !isPlaying;
          updatePlayButton();
          if (isPlaying) renderStep(stepIdx + 1);
          restartTimer();
        });
      }

      scenarioTabs.forEach((tab, idx) => {
        tab.addEventListener("click", () => {
          const targetAttr = tab.getAttribute("data-target");
          const nextScIdx = targetAttr !== null ? parseInt(targetAttr, 10) : idx;
          if (isNaN(nextScIdx) || nextScIdx < 0 || nextScIdx >= scenarios.length) return;
          activeScenarioIdx = nextScIdx;
          scenarioTabs.forEach((t, ti) => {
            const tIdx = t.getAttribute("data-target") !== null ? parseInt(t.getAttribute("data-target"), 10) : ti;
            t.classList.toggle("active", tIdx === activeScenarioIdx);
          });
          scenarios.forEach((sc, si) => sc.classList.toggle("active", si === activeScenarioIdx));
          renderStep(0);
          restartTimer();
        });
      });

      sim.addEventListener("mouseenter", () => {
        hoverPaused = true;
        restartTimer();
      });
      sim.addEventListener("mouseleave", () => {
        hoverPaused = false;
        restartTimer();
      });

      if ("IntersectionObserver" in window) {
        const io = new IntersectionObserver(
          (entries) => {
            entries.forEach((entry) => {
              inViewport = entry.isIntersecting;
              restartTimer();
            });
          },
          { threshold: 0.2 }
        );
        io.observe(sim);
      }

      scenarios.forEach((sc, si) => sc.classList.toggle("active", si === activeScenarioIdx));
      updatePlayButton();
      renderStep(0);
      restartTimer();
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    const currentPath = getCurrentLogicalPath();
    const completed = getCompletedSet();

    const savedTheme = localStorage.getItem("hk_toss_theme") || "light";
    document.documentElement.setAttribute("data-theme", savedTheme);

    const topbar = document.getElementById("course-topbar");
    if (topbar) {
      const homeHref = resolveRelativeHref(currentPath, "/index.html");
      const isSlideMappedPage =
        (/^\/(pre-mid|post-mid|appendix|appendix-c)\/.+\.html$/.test(currentPath)) &&
        !currentPath.endsWith("/reading-guide.html");
      const topSlideHref = isSlideMappedPage
        ? resolveRelativeHref(currentPath, "/slides" + currentPath)
        : resolveRelativeHref(currentPath, "/slides/index.html");
      const hasLocalDownloads = !!document.getElementById("lesson-downloads");
      const topDownloadHref = hasLocalDownloads ? "#lesson-downloads" : `${homeHref}#source-download`;
      const topDownloadTitle = hasLocalDownloads
        ? "이 강의의 실습 노트북 · .py · 데이터 파일 다운로드로 이동"
        : "개발 환경(uv) 초기 세팅 및 실습 파일 다운로드 안내";
      topbar.innerHTML = `
        <div style="display:flex;align-items:center;gap:10px;">
          <button class="btn-ghost menu-toggle" id="sidebar-toggle" type="button" aria-label="목차 열기">☰ 목차</button>
          <a class="topbar-brand" href="${homeHref}">
            <span class="brand-badge">한경 × 토스뱅크</span>
            <span>LLM 개발자·엔지니어 웹 교재</span>
          </a>
        </div>
        <div class="topbar-actions">
          <a class="btn-ghost" href="${topSlideHref}" aria-label="슬라이드" title="${isSlideMappedPage ? "현재 강의의 16:9 발표용 웹 슬라이드 열기" : "전 단원 강의 슬라이드 포털 열기"}">🎬<span>슬라이드</span></a>
          <a class="btn-ghost" href="${topDownloadHref}" aria-label="실습코드" title="${topDownloadTitle}">📦<span>실습코드</span></a>
          <button class="btn-ghost" id="highlight-focus-btn" type="button" aria-label="하이라이트 집중" title="형광펜 하이라이트 문장만 집중해서 봅니다">🖍️<span>하이라이트 집중</span></button>
          <button class="btn-ghost" id="theme-toggle-btn" type="button">${savedTheme === "dark" ? "☀️ 라이트" : "🌙 다크"}</button>
        </div>
      `;
    }

    const sidebar = document.getElementById("course-sidebar");
    // 정규 과정에서 선택 실습으로 자동 이동하지 않도록 각 목차를 분리합니다.
    const activeGroup = COURSE_NAV.find(g => g.items.some(it => it.path === currentPath));
    const flatItems = activeGroup?.isAppendix
      ? activeGroup.items
      : COURSE_NAV.filter(g => !g.isAppendix).flatMap(g => g.items);

    if (sidebar) {
      const groupsHtml = COURSE_NAV.map((group, gIdx) => {
        const hasCurrent = group.items.some((it) => it.path === currentPath);
        const doneCount = group.items.reduce((acc, it) => acc + (completed.has(it.path) ? 1 : 0), 0);
        const shouldOpen =
          hasCurrent ||
          (!group.isAppendix &&
            (gIdx === 0 ||
              currentPath === "/index.html" ||
              currentPath === "/pre-mid/reading-guide.html" ||
              currentPath === "/post-mid/reading-guide.html"));

        const gParts = String(group.group || "").split(" · ");
        const gPrefix = gParts[0] || "";
        const gTitle = gParts.slice(1).join(" · ") || gPrefix;
        let gKind = "unit";
        if (gIdx === 0) gKind = "intro";
        else if (group.isAppendix) gKind = "appendix";
        else if (!/^Unit\s+\d+/i.test(gPrefix)) gKind = "project";

        const links = group.items
          .map((item) => {
            const href = resolveRelativeHref(currentPath, item.path);
            const isActive = item.path === currentPath ? "active" : "";
            const isDone = completed.has(item.path) ? '<span class="done-dot">✓</span>' : "";
            const codeMatch = String(item.title || "").match(
              /^(\d{2}[a-d]?(?:-\d+)?|MP-\d{2}|A-\d{2}|C-\d{2}|D-\d{2}|UI-\d{2})\.\s+(.+)$/
            );
            let innerHtml = "";
            if (codeMatch) {
              const code = codeMatch[1];
              let rest = codeMatch[2];
              let optChip = "";
              if (rest.startsWith("[선택] ")) {
                optChip = '<span class="sn-opt">선택</span>';
                rest = rest.slice(5);
              }
              const isMp = code.startsWith("MP-");
              innerHtml = `<span class="sn-code${isMp ? " is-mp" : ""}">${escapeHtmlText(code)}</span><span class="sn-text">${optChip}${escapeHtmlText(rest)}</span>${isDone}`;
            } else {
              innerHtml = `<span class="sn-text">${escapeHtmlText(item.title)}</span>${isDone}`;
            }
            return `<li data-title="${escapeHtmlText(item.title.toLowerCase())}"><a href="${href}" class="${isActive}">${innerHtml}</a></li>`;
          })
          .join("");

        const countPill = doneCount > 0 ? `<span class="sg-count">${doneCount}/${group.items.length}</span>` : "";
        const summaryInner =
          gParts.length > 1
            ? `<span class="sg-head-main"><span class="sg-badge" data-kind="${gKind}">${escapeHtmlText(gPrefix)}</span><span class="sg-title" title="${escapeHtmlText(group.group)}">${escapeHtmlText(gTitle)}</span></span>${countPill}`
            : `<span class="sg-head-main"><span class="sg-title">${escapeHtmlText(group.group)}</span></span>${countPill}`;

        return `
          <details class="sidebar-group${hasCurrent ? " has-active" : ""}" ${shouldOpen ? "open" : ""}>
            <summary class="sidebar-group-title">${summaryInner}</summary>
            <ul class="sidebar-nav">${links}</ul>
          </details>
        `;
      }).join("");

      sidebar.innerHTML = `
        <div class="sidebar-search-wrap">
          <input type="search" class="sidebar-search" id="sidebar-search-input" placeholder="🔍 강의 검색 (예: 변수, 위젯, 청킹...)" aria-label="강의 검색" />
        </div>
        <a href="${resolveRelativeHref(currentPath, "/appendix-d/index.html")}" class="btn-ghost sidebar-quick-link">🧭 부록 D · 선택 확장 실습 안내</a>
        <div id="sidebar-groups-container">${groupsHtml}</div>
      `;

      const activeNavLink = sidebar.querySelector(".sidebar-nav a.active");
      if (activeNavLink) {
        const sRect = sidebar.getBoundingClientRect();
        const aRect = activeNavLink.getBoundingClientRect();
        if (aRect.top < sRect.top + 72 || aRect.bottom > sRect.bottom - 36) {
          sidebar.scrollTop += aRect.top - sRect.top - sRect.height * 0.38;
        }
      }

      const searchInput = document.getElementById("sidebar-search-input");
      if (searchInput) {
        searchInput.addEventListener("input", function () {
          const q = searchInput.value.trim().toLowerCase();
          sidebar.querySelectorAll(".sidebar-group").forEach((det) => {
            let visibleCount = 0;
            det.querySelectorAll("li").forEach((li) => {
              const match = !q || (li.getAttribute("data-title") || "").includes(q);
              li.style.display = match ? "" : "none";
              if (match) visibleCount++;
            });
            det.style.display = visibleCount > 0 ? "" : "none";
            if (q && visibleCount > 0) det.open = true;
          });
        });
      }
    }

    const footer = document.getElementById("lesson-footer");
    if (footer && currentPath !== "/appendix-d/index.html") {
      const idx = flatItems.findIndex((it) => it.path === currentPath);
      const prev = idx > 0 ? flatItems[idx - 1] : null;
      const next = footer.dataset.returnTo
        ? COURSE_NAV.flatMap(g => g.items).find(item => item.path === footer.dataset.returnTo)
        : (idx >= 0 ? flatItems[idx + 1] : null);
      const isDone = completed.has(currentPath);

      const completeQuestion = currentPath.includes("/unit-15/")
        ? `이 강의(${idx >= 0 ? idx + 1 : "-"}/${flatItems.length})의 웹 교재 읽기와 핸즈온 실습을 마쳤나요?`
        : `이 강의(${idx >= 0 ? idx + 1 : "-"}/${flatItems.length})의 웹 교재 읽기와 노트북 실습을 마쳤나요?`;

      footer.innerHTML = `
        <div class="complete-bar">
          <span style="font-size:14.5px;color:var(--text-secondary);">${completeQuestion}</span>
          <button class="btn-ghost ${isDone ? "active" : ""}" id="mark-done-btn" type="button">
            ${isDone ? "✅ 학습 완료됨 (클릭 시 해제)" : "⬜ 학습 완료로 표시"}
          </button>
        </div>
        <div class="pager">
          ${
            prev
              ? `<a class="prev" href="${resolveRelativeHref(currentPath, prev.path)}"><span class="pager-label">← 이전 강의</span><span class="pager-title">${prev.title}</span></a>`
              : `<div></div>`
          }
          ${
            next
              ? `<a class="next" href="${resolveRelativeHref(currentPath, next.path)}"><span class="pager-label">${footer.dataset.returnTo ? "정규 수업 복귀" : "다음 강의"} →</span><span class="pager-title">${next.title}</span></a>`
              : `<div></div>`
          }
        </div>
      `;

      const doneBtn = document.getElementById("mark-done-btn");
      if (doneBtn) {
        doneBtn.addEventListener("click", function () {
          if (completed.has(currentPath)) {
            completed.delete(currentPath);
          } else {
            completed.add(currentPath);
          }
          saveCompletedSet(completed);
          window.location.reload();
        });
      }
    }

    initSyncedAgentTabs();
    initSyncedOsTabs();
    ensureSyntaxHighlighterLoaded().then(() => {
      applyVsCodeSyntaxHighlighting();
      initCodeHighlightPopovers();
      // 강조 줄 힌트 배지 보강
      document.querySelectorAll("pre").forEach((pre) => {
        const header = pre.previousElementSibling;
        if (header && header.classList.contains("code-block-header")) {
          const actionsWrap = header.querySelector(".code-header-actions");
          const hasInteractiveHl = !!pre.querySelector("span.code-hl.code-hl-interactive[data-tip]");
          if (actionsWrap && hasInteractiveHl && !actionsWrap.querySelector(".code-hl-hint")) {
            const hint = document.createElement("span");
            hint.className = "code-hl-hint";
            hint.title = "노란색으로 표시된 중요 코드 줄을 클릭하면 상세 해설 팝업이 열립니다";
            hint.textContent = "💡 강조 줄 클릭 시 해설";
            actionsWrap.insertBefore(hint, actionsWrap.firstChild);
          }
        }
      });
    });
    initDiagramLightbox();
    initWorkflowSimulators();
    initMicroLabs();
    initLgFlows();

    // 슬라이드 딥링크(#sec-1, #sec-2 ...) 자동 ID 부여 (강사 모드 ?instructor=1 에서만 섹션별 슬라이드 배지 표시)
    const isSlideMapped =
      /^\/(pre-mid|post-mid|appendix|appendix-c)\/.+\.html$/.test(currentPath) &&
      !currentPath.endsWith("/reading-guide.html");
    const slideBaseHref = isSlideMapped
      ? resolveRelativeHref(currentPath, "/slides" + currentPath)
      : null;
    const urlParams = new URLSearchParams(window.location.search);
    const isInstructorMode = urlParams.get("instructor") === "1";

    const mainHeadings = Array.from(document.querySelectorAll("main.content-wrap h2"));
    mainHeadings.forEach((h2, idx) => {
      const secId = h2.id || ("sec-" + (idx + 1));
      if (!h2.id) h2.id = secId;
      if (isInstructorMode && slideBaseHref && !h2.querySelector(".h2-slide-jump")) {
        const jump = document.createElement("a");
        jump.className = "h2-slide-jump";
        jump.href = slideBaseHref + "#" + secId;
        jump.textContent = "🎬 슬라이드";
        jump.title = "이 섹션에 대응하는 16:9 강의 슬라이드 장표로 바로 이동";
        h2.appendChild(jump);
      }
    });

    // 모든 페이지 내부 목차 카드(.page-toc) + 스크롤 시 스크롤바 옆에 떴다가 멈추면 사라지는 위치 표시기(.scroll-toc-hud)
    (function initPageTocAndScrollHud() {
      if (urlParams.get("sim-modal") === "1") return;
      const mainWrap = document.querySelector("main.content-wrap");
      if (!mainWrap) return;

      // 기존 단순 하이퍼링크 나열식 목차(MP 페이지의 맨몸 <ol> 앵커 목록, Git 실습의 '실습 바로가기' 링크 박스)를 흡수·정리
      Array.from(mainWrap.children).forEach((child) => {
        if (child.tagName === "OL" || child.tagName === "UL") {
          const lis = Array.from(child.children).filter((el) => el.tagName === "LI");
          if (
            lis.length >= 2 &&
            lis.every((li) => {
              const a = li.querySelector("a[href^='#']");
              return a && li.textContent.trim() === a.textContent.trim();
            })
          ) {
            child.remove();
          }
        } else if (child.classList && child.classList.contains("callout")) {
          const ct = child.querySelector(".callout-title");
          const anchors = Array.from(child.querySelectorAll("a[href]"));
          if (
            ct &&
            ct.textContent.trim() === "실습 바로가기" &&
            anchors.length >= 3 &&
            anchors.every((a) => (a.getAttribute("href") || "").startsWith("#"))
          ) {
            child.remove();
          }
        }
      });

      function cleanHeadingText(el) {
        const clone = el.cloneNode(true);
        clone.querySelectorAll(".h2-slide-jump").forEach((n) => n.remove());
        return (clone.textContent || "").replace(/\s+/g, " ").trim();
      }

      function parseTocLabel(raw, idx) {
        const cleaned = raw.replace(/^[📦🧭🗺️💡🧪🔑✍️🏁🚀🎬]+\s*/, "").trim() || raw;
        let m = cleaned.match(/^Unit\s+(\d{2})\s*·\s*(.+)$/i);
        if (m) {
          return {
            badge: "U" + m[1],
            shortBadge: "U" + m[1],
            badgeKind: "is-unit",
            title: m[2].replace(/\s*\([^)]*시간[^)]*\)\s*$/, "").trim(),
          };
        }
        m = cleaned.match(/^준비\s*[·:]\s*(.+)$/);
        if (m) {
          return { badge: "준비", shortBadge: "00", badgeKind: "is-step", title: m[1].trim() };
        }
        m = cleaned.match(/^(\d{1,2})\s*단계\s*[·:]\s*(.+)$/);
        if (m) {
          return {
            badge: m[1] + "단계",
            shortBadge: "S" + m[1],
            badgeKind: "is-step",
            title: m[2].trim(),
          };
        }
        m = cleaned.match(/^([A-D]-\d{2}|MP-\d{2}|UI-\d{2})\s*[.·:]\s*(.+)$/i);
        if (m) {
          return {
            badge: m[1].toUpperCase(),
            shortBadge: m[1].toUpperCase(),
            badgeKind: "is-step",
            title: m[2].trim(),
          };
        }
        m = cleaned.match(/^(\d{1,2})\.\s+(.+)$/);
        if (m) {
          const num = String(m[1]).padStart(2, "0");
          return { badge: num, shortBadge: num, badgeKind: "is-num", title: m[2].trim() };
        }
        const fallbackNum = String(idx + 1).padStart(2, "0");
        return { badge: fallbackNum, shortBadge: fallbackNum, badgeKind: "is-num", title: cleaned };
      }

      const rawTargets = [];
      if (currentPath === "/concept-map.html") {
        const detailSec = mainWrap.querySelector("section.cm-detail");
        if (detailSec) {
          if (!detailSec.id) detailSec.id = "cm-selected-detail";
          rawTargets.push({ el: detailSec, id: detailSec.id, raw: "1. 선택한 개념 의존성 · 연결 강의 상세" });
        }
        Array.from(mainWrap.querySelectorAll(".cm-stage-row")).forEach((row, i) => {
          if (!row.id) row.id = "cm-stage-" + (i + 1);
          const stNum = row.querySelector(".cm-stage-num");
          const stTitle = row.querySelector(".cm-stage-title");
          let label = stTitle ? cleanHeadingText(stTitle) : "단계 " + (i + 1);
          if (stNum) {
            const numTxt = stNum.textContent.trim();
            if (label.startsWith(numTxt)) label = label.slice(numTxt.length).trim();
          }
          rawTargets.push({ el: row, id: row.id, raw: (i + 2) + ". " + label });
        });
      } else if (currentPath === "/post-mid/reading-guide.html") {
        Array.from(mainWrap.querySelectorAll(":scope > h2, :scope > h3")).forEach((hd, i) => {
          if (!hd.id) hd.id = "guide-sec-" + (i + 1);
          rawTargets.push({ el: hd, id: hd.id, raw: cleanHeadingText(hd) });
        });
      } else if (mainHeadings.length > 0) {
        mainHeadings.forEach((h2, i) => {
          const text = cleanHeadingText(h2);
          if (text) {
            rawTargets.push({ el: h2, id: h2.id || "sec-" + (i + 1), raw: text });
          }
        });
      } else {
        Array.from(mainWrap.querySelectorAll(".unit-card, h3")).forEach((node, i) => {
          if (node.classList && node.classList.contains("unit-card")) {
            if (!node.id) node.id = "card-sec-" + (i + 1);
            const b = node.querySelector(".badge-unit");
            const h = node.querySelector("h3");
            const label = (b ? b.textContent.trim() + " · " : "") + (h ? cleanHeadingText(h) : "");
            if (label.trim()) rawTargets.push({ el: node, id: node.id, raw: label.trim() });
          } else if (!node.closest(".unit-card")) {
            if (!node.id) node.id = "sub-sec-" + (i + 1);
            const label = cleanHeadingText(node);
            if (label) rawTargets.push({ el: node, id: node.id, raw: label });
          }
        });
      }

      if (!rawTargets.length) return;

      const sections = rawTargets.map((item, idx) => {
        const parsed = parseTocLabel(item.raw, idx);
        return {
          el: item.el,
          id: item.id,
          badge: parsed.badge,
          shortBadge: parsed.shortBadge,
          badgeKind: parsed.badgeKind,
          title: parsed.title,
        };
      });

      function jumpToSection(secId, ev) {
        const found = sections.find((s) => s.id === secId);
        const targetEl = (found && found.el) || document.getElementById(secId);
        if (!targetEl) return;
        if (ev) ev.preventDefault();
        let det = targetEl.closest("details");
        while (det) {
          det.open = true;
          det = det.parentElement ? det.parentElement.closest("details") : null;
        }
        targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
        if (history && history.replaceState) {
          history.replaceState(null, "", "#" + secId);
        }
      }

      // 1) 본문 상단 카드형 목차 (.page-toc) 생성 및 삽입
      if (!mainWrap.querySelector(".page-toc")) {
        const tocNav = document.createElement("nav");
        tocNav.className = "page-toc";
        tocNav.setAttribute("aria-label", "이 페이지 목차");
        const twoColClass = sections.length >= 4 ? " is-two-col" : "";
        const itemsHtml = sections
          .map(
            (sec) => `
            <li>
              <a class="page-toc-link" href="#${escapeHtmlText(sec.id)}" data-toc-target="${escapeHtmlText(sec.id)}">
                <span class="page-toc-num ${sec.badgeKind}">${escapeHtmlText(sec.badge)}</span>
                <span class="page-toc-label">${escapeHtmlText(sec.title)}</span>
                <span class="page-toc-arrow" aria-hidden="true">›</span>
              </a>
            </li>`
          )
          .join("");

        tocNav.innerHTML = `
          <div class="page-toc-header">
            <div class="page-toc-head-left">
              <span class="page-toc-icon" aria-hidden="true">☰</span>
              <strong class="page-toc-heading">이 페이지 목차</strong>
              <span class="page-toc-count">${sections.length}개 섹션</span>
            </div>
            <button type="button" class="page-toc-toggle" aria-expanded="true">접기 ▴</button>
          </div>
          <div class="page-toc-body">
            <ol class="page-toc-grid${twoColClass}">${itemsHtml}</ol>
          </div>
        `;

        const anchorAfter =
          mainWrap.querySelector(":scope > p.lesson-lead") ||
          mainWrap.querySelector(":scope > .lesson-setup") ||
          mainWrap.querySelector(":scope > h1");
        if (anchorAfter) {
          anchorAfter.insertAdjacentElement("afterend", tocNav);
        } else {
          mainWrap.insertBefore(tocNav, mainWrap.firstChild);
        }

        const toggleBtn = tocNav.querySelector(".page-toc-toggle");
        if (toggleBtn) {
          toggleBtn.addEventListener("click", () => {
            const collapsed = tocNav.classList.toggle("is-collapsed");
            toggleBtn.setAttribute("aria-expanded", collapsed ? "false" : "true");
            toggleBtn.textContent = collapsed ? "펼치기 ▾" : "접기 ▴";
          });
        }

        tocNav.querySelectorAll("a[data-toc-target]").forEach((link) => {
          link.addEventListener("click", (ev) => {
            jumpToSection(link.getAttribute("data-toc-target"), ev);
          });
        });
      }

      // 2) 스크롤 시 스크롤바 옆에 떴다가 멈추면 사라지는 플로팅 위치 목차 (.scroll-toc-hud)
      const hud = document.createElement("aside");
      hud.className = "scroll-toc-hud";
      hud.id = "scroll-toc-hud";
      hud.setAttribute("aria-label", "현재 읽는 섹션 목차");
      const hudItemsHtml = sections
        .map(
          (sec) => `
          <li>
            <a class="scroll-toc-link" href="#${escapeHtmlText(sec.id)}" data-toc-target="${escapeHtmlText(sec.id)}">
              <span class="scroll-toc-dot">${escapeHtmlText(sec.shortBadge)}</span>
              <span class="scroll-toc-text">${escapeHtmlText(sec.title)}</span>
            </a>
          </li>`
        )
        .join("");

      hud.innerHTML = `
        <div class="scroll-toc-head">
          <span class="scroll-toc-live"><span class="scroll-toc-pulse"></span>현재 읽는 위치</span>
          <span class="scroll-toc-meta" id="scroll-toc-meta">1 / ${sections.length} · 0%</span>
        </div>
        <div class="scroll-toc-progress"><span class="scroll-toc-progress-bar" id="scroll-toc-progress-bar"></span></div>
        <ol class="scroll-toc-list" id="scroll-toc-list">${hudItemsHtml}</ol>
      `;
      document.body.appendChild(hud);

      const hudMeta = hud.querySelector("#scroll-toc-meta");
      const hudBar = hud.querySelector("#scroll-toc-progress-bar");
      const hudList = hud.querySelector("#scroll-toc-list");
      const hudLinks = Array.from(hud.querySelectorAll(".scroll-toc-link"));
      const pageTocLinks = Array.from(mainWrap.querySelectorAll(".page-toc-link"));

      hudLinks.forEach((link) => {
        link.addEventListener("click", (ev) => {
          jumpToSection(link.getAttribute("data-toc-target"), ev);
        });
      });

      let hideTimer = null;
      let isHoveringHud = false;
      let readyForHud = false;
      let rafPending = false;
      let lastActiveIdx = -1;
      const mobileHudQuery =
        typeof window.matchMedia === "function"
          ? window.matchMedia("(max-width: 960px), (hover: none) and (pointer: coarse)")
          : null;

      function isHudSuppressed() {
        if (mobileHudQuery) return mobileHudQuery.matches;
        return window.innerWidth <= 960;
      }

      if (mobileHudQuery && typeof mobileHudQuery.addEventListener === "function") {
        mobileHudQuery.addEventListener("change", (ev) => {
          if (ev.matches) {
            if (hideTimer) clearTimeout(hideTimer);
            hud.classList.remove("is-visible");
          }
        });
      }

      setTimeout(() => {
        readyForHud = true;
      }, 220);

      function scheduleHudHide(delayMs) {
        if (hideTimer) clearTimeout(hideTimer);
        hideTimer = setTimeout(() => {
          if (!isHoveringHud) {
            hud.classList.remove("is-visible");
          }
        }, delayMs);
      }

      hud.addEventListener("mouseenter", () => {
        isHoveringHud = true;
        if (hideTimer) clearTimeout(hideTimer);
      });

      hud.addEventListener("mouseleave", () => {
        isHoveringHud = false;
        scheduleHudHide(650);
      });

      hud.addEventListener("focusin", () => {
        isHoveringHud = true;
        if (hideTimer) clearTimeout(hideTimer);
      });

      hud.addEventListener("focusout", () => {
        isHoveringHud = false;
        scheduleHudHide(650);
      });

      function syncActiveSection(showHudNow) {
        const docHeight = document.documentElement.scrollHeight - window.innerHeight;
        const pct = docHeight > 0 ? Math.min(100, Math.max(0, Math.round((window.scrollY / docHeight) * 100))) : 0;
        const triggerY = Math.max(125, window.innerHeight * 0.28);

        let activeIdx = 0;
        const nearBottom = docHeight > 0 && window.scrollY >= docHeight - 24;
        if (nearBottom) {
          for (let i = sections.length - 1; i >= 0; i--) {
            if (sections[i].el.offsetParent !== null) {
              activeIdx = i;
              break;
            }
          }
        } else {
          for (let i = 0; i < sections.length; i++) {
            const el = sections[i].el;
            if (el.offsetParent === null) continue;
            const rect = el.getBoundingClientRect();
            if (rect.top <= triggerY) {
              activeIdx = i;
            } else {
              break;
            }
          }
        }

        if (hudMeta) {
          hudMeta.textContent = `${activeIdx + 1} / ${sections.length} · ${pct}%`;
        }
        if (hudBar) {
          hudBar.style.width = pct + "%";
        }

        if (activeIdx !== lastActiveIdx) {
          lastActiveIdx = activeIdx;
          hudLinks.forEach((lnk, idx) => {
            lnk.classList.toggle("is-active", idx === activeIdx);
            lnk.classList.toggle("is-passed", idx < activeIdx);
          });
          pageTocLinks.forEach((lnk, idx) => {
            lnk.classList.toggle("is-active", idx === activeIdx);
          });
          const activeHudLink = hudLinks[activeIdx];
          if (hudList && activeHudLink) {
            const targetTop =
              activeHudLink.offsetTop - hudList.clientHeight / 2 + activeHudLink.offsetHeight / 2;
            hudList.scrollTop = Math.max(0, targetTop);
          }
        }

        if (isHudSuppressed()) {
          hud.classList.remove("is-visible");
        } else if (showHudNow && readyForHud && docHeight > 120) {
          hud.classList.add("is-visible");
          scheduleHudHide(1150);
        }
      }

      syncActiveSection(false);

      window.addEventListener(
        "scroll",
        () => {
          if (rafPending) return;
          rafPending = true;
          window.requestAnimationFrame(() => {
            rafPending = false;
            syncActiveSection(true);
          });
        },
        { passive: true }
      );
    })();

    // 동적 부여된 #sec-N 앵커로 초기 스크롤 보정
    if (window.location.hash && /^#sec-\d+$/.test(window.location.hash)) {
      const anchorTarget = document.getElementById(window.location.hash.slice(1));
      if (anchorTarget) {
        setTimeout(() => anchorTarget.scrollIntoView({ behavior: "auto", block: "start" }), 40);
      }
    }

    // 슬라이드 시뮬레이터 모달 iframe 모드 (?sim-modal=1) 지원
    if (urlParams.get("sim-modal") === "1") {
      document.body.classList.add("in-sim-modal");
      const scrollToSim = (anchor) => {
        let target = document.querySelector(".micro-lab, .wf-sim");
        if (!target && anchor && /^#/.test(anchor)) {
          target = document.getElementById(anchor.slice(1));
        }
        if (!target) {
          target = document.querySelector(".diagram-card, main.content-wrap h2");
        }
        if (target) {
          target.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      };
      setTimeout(() => scrollToSim(window.location.hash), 80);
      window.addEventListener("message", (ev) => {
        if (ev.data && ev.data.type === "hk_toss_scroll_sim") {
          scrollToSim(ev.data.anchor || "");
        }
      });
      document.addEventListener("keydown", (e) => {
        if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
        if (e.key === "Escape" || e.key === "m" || e.key === "M") {
          e.preventDefault();
          try {
            window.parent.postMessage({ type: "hk_toss_close_sim_modal" }, "*");
          } catch (_) {}
        }
      });
    }

    // 상단 고정 topbar에 이미 '🎬 슬라이드' 버튼이 있으므로 .lesson-meta 중복 슬라이드 배지 자동 주입은 생략합니다.

    // 완성본 노트북(.badge-nb) 옆에 학생용 #TODO 노트북(.badge-nb-student) 배지 자동 쌍 표시
    document.querySelectorAll(".lesson-meta .badge-nb").forEach((nbBadge) => {
      const raw = (nbBadge.textContent || "").trim();
      const cleaned = raw.replace(/^📘\s*완성본:\s*/, "").trim();
      let studentPath = null;
      if (/^notebooks\/.+\.ipynb$/.test(cleaned)) {
        studentPath = cleaned.replace(/^notebooks\//, "notebooks-student/");
      } else if (/^appendix\/notebooks\/.+\.ipynb$/.test(cleaned)) {
        studentPath = cleaned.replace(/^appendix\/notebooks\//, "appendix/notebooks-student/");
      }
      if (studentPath) {
        if (!raw.startsWith("📘")) {
          nbBadge.textContent = "📘 완성본: " + cleaned;
          nbBadge.title = "스터디·복습용 전체 코드 및 실행 결과 포함 완성본 노트북";
        }
        if (!nbBadge.parentElement.querySelector(".badge-nb-student")) {
          const stBadge = document.createElement("span");
          stBadge.className = "badge badge-nb-student";
          stBadge.textContent = "✏️ 학생용 TODO: " + studentPath;
          stBadge.title = "수업 시간 강사 슬라이드를 보며 직접 타이핑하는 # TODO 및 백지 훈련 노트북";
          nbBadge.insertAdjacentElement("afterend", stBadge);
        }
      }
    });

    document.querySelectorAll("pre").forEach((pre) => {
      const header = pre.previousElementSibling;
      if (header && header.classList.contains("code-block-header")) {
        let actionsWrap = header.querySelector(".code-header-actions");
        if (!actionsWrap) {
          actionsWrap = document.createElement("span");
          actionsWrap.className = "code-header-actions";
          header.appendChild(actionsWrap);
        }
        const hasInteractiveHl = !!pre.querySelector("span.code-hl.code-hl-interactive[data-tip]");
        if (hasInteractiveHl && !actionsWrap.querySelector(".code-hl-hint")) {
          const hint = document.createElement("span");
          hint.className = "code-hl-hint";
          hint.title = "노란색으로 표시된 중요 코드 줄을 클릭하면 상세 해설 팝업이 열립니다";
          hint.textContent = "💡 강조 줄 클릭 시 해설";
          actionsWrap.appendChild(hint);
        }
        if (!actionsWrap.querySelector(".copy-btn")) {
          const btn = document.createElement("button");
          btn.className = "copy-btn";
          btn.type = "button";
          btn.textContent = "복사";
          btn.addEventListener("click", () => {
            navigator.clipboard.writeText(pre.textContent || "").then(() => {
              btn.textContent = "복사됨!";
              setTimeout(() => (btn.textContent = "복사"), 1400);
            });
          });
          actionsWrap.appendChild(btn);
        }
      }
    });

    const sidebarBtn = document.getElementById("sidebar-toggle");
    if (sidebarBtn && sidebar) {
      sidebarBtn.addEventListener("click", () => sidebar.classList.toggle("open"));
    }

    const hlBtn = document.getElementById("highlight-focus-btn");
    if (hlBtn) {
      hlBtn.addEventListener("click", () => {
        document.body.classList.toggle("focus-highlights");
        hlBtn.classList.toggle("active");
      });
    }

    const themeBtn = document.getElementById("theme-toggle-btn");
    if (themeBtn) {
      themeBtn.addEventListener("click", () => {
        const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", cur);
        localStorage.setItem("hk_toss_theme", cur);
        themeBtn.textContent = cur === "dark" ? "☀️ 라이트" : "🌙 다크";
      });
    }

    const bar = document.getElementById("reading-progress");
    if (bar) {
      window.addEventListener("scroll", () => {
        const docHeight = document.documentElement.scrollHeight - window.innerHeight;
        const pct = docHeight > 0 ? Math.min(100, Math.max(0, (window.scrollY / docHeight) * 100)) : 0;
        bar.style.width = pct + "%";
      });
    }
  });
})();
