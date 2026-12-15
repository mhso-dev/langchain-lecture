/* 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 — 웹 교재 215페이지(정규·스페셜·미니프로젝트 본선 200페이지 + 선택 심화 부록 15페이지) 네비게이션, 검색 필터, 전역 에이전트 3탭 동기화, 하이라이트 집중, 진도 저장 */
(function () {
  const COURSE_NAV = [
    {
      group: "시작하기 · 전체 가이드",
      items: [
        { title: "과정 홈 · 전·후반부 전체 로드맵", path: "/index.html" },
        { title: "전반부 세분화 목차 · 학습 가이드 (Unit 01~06)", path: "/pre-mid/reading-guide.html" },
        { title: "후반부 세분화 목차 · 학습 가이드 (Unit 07~11)", path: "/post-mid/reading-guide.html" }
      ]
    },
    {
      group: "Unit 01 · Python과 Git 협업 (17강 + 미니PJT 1)",
      items: [
        { title: "00. 왜 Python 기초 체력과 Git부터 배울까?", path: "/pre-mid/unit-01/index.html" },
        { title: "01. 변수와 기본 자료형·타입 변환", path: "/pre-mid/unit-01/01-variables-and-types.html" },
        { title: "02. 문자열 다루기와 f-string 포매팅", path: "/pre-mid/unit-01/02-strings-and-formatting.html" },
        { title: "03. 자료구조 ① 리스트(list)와 튜플(tuple)", path: "/pre-mid/unit-01/03-lists-and-tuples.html" },
        { title: "04. 자료구조 ② 딕셔너리(dict)·집합(set)·JSON", path: "/pre-mid/unit-01/04-dicts-and-sets.html" },
        { title: "05. 참조 공유 vs 얕은 복사·깊은 복사", path: "/pre-mid/unit-01/05-reference-vs-copy.html" },
        { title: "06. 조건문(if/elif/else)과 논리·빈 값 점검", path: "/pre-mid/unit-01/06-conditionals.html" },
        { title: "07. 반복문(for/while)과 컴프리헨션", path: "/pre-mid/unit-01/07-loops-and-comprehension.html" },
        { title: "08. 함수(def)와 가변 기본 인자 함정 해결", path: "/pre-mid/unit-01/08-functions-and-mutable-defaults.html" },
        { title: "09. 예외 처리(try/except)와 안전한 파일 입출력", path: "/pre-mid/unit-01/09-exceptions-and-files.html" },
        { title: "10. 클래스(class)·self와 인스턴스 상태 격리", path: "/pre-mid/unit-01/10-classes-and-instance-state.html" },
        { title: "11. 모듈·패키지·환경변수와 타입 힌트(TypedDict)", path: "/pre-mid/unit-01/11-modules-typing-async-intro.html" },
        { title: "11b. 파이썬 읽기 브리지 (상속 · lambda · 정규식 · with)", path: "/pre-mid/unit-01/11b-python-reading-bridge.html" },
        { title: "12. [과정 B 선택] 코드 진단과 Strategy · Factory", path: "/pre-mid/unit-01/12-track-b-strategy-factory.html" },
        { title: "13. [과정 B 선택] Adapter · Decorator와 리팩터링", path: "/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html" },
        { title: "14. Git 기초부터 브랜치 · 협업 흐름까지", path: "/pre-mid/unit-01/14-git-basics-branch-worktree.html" },
        { title: "15. GitHub PR · 코드 리뷰 · 노트북 충돌과 재현", path: "/pre-mid/unit-01/15-github-pr-conflict-repro.html" },
        { title: "🚀 [미니 프로젝트 01] Python CLI 모임 정산 매니저 & Git 충돌 해결", path: "/pre-mid/unit-01/mp01-cli-expense-splitter-and-git-mission.html" }
      ]
    },
    {
      group: "Unit 02 · LLM·SDK·Streamlit 기초 (14강 + 미니PJT 2)",
      items: [
        { title: "00. 규칙 기반 코드에서 생성형 AI(LLM)로", path: "/pre-mid/unit-02/index.html" },
        { title: "01. 언어 모델의 원리와 토큰(Token)·과금 구조", path: "/pre-mid/unit-02/01-what-is-llm-and-token.html" },
        { title: "02. 트랜스포머와 자기어텐션(Self-Attention)", path: "/pre-mid/unit-02/02-transformer-and-attention.html" },
        { title: "03. API·SDK 개념과 첫 Responses API 호출", path: "/pre-mid/unit-02/03-first-responses-api.html" },
        { title: "04. 프롬프트 5요소 설계와 조건별 통제 비교", path: "/pre-mid/unit-02/04-prompt-5-elements.html" },
        { title: "05. 출력 토큰 한도(max_output_tokens) vs 분량 지시", path: "/pre-mid/unit-02/05-length-limits-and-grounding.html" },
        { title: "06. Zero-shot vs Few-shot 예시 설계", path: "/pre-mid/unit-02/06-fewshot-prompting.html" },
        { title: "07. Pydantic 입문과 구조화 출력(responses.parse)", path: "/pre-mid/unit-02/07-pydantic-structured-output.html" },
        { title: "08. 멀티턴 대화 이력 구성과 정정 처리", path: "/pre-mid/unit-02/08-multiturn-conversation.html" },
        { title: "09. temperature 샘플링과 입출력 토큰 정산", path: "/pre-mid/unit-02/09-temperature-and-token-accounting.html" },
        { title: "🚀 [미니 프로젝트 02] AI 자소서·면접 구조화 채점기 (SDK · Pydantic)", path: "/pre-mid/unit-02/mp02-resume-interview-structured-evaluator.html" },
        { title: "10. Streamlit 기초 ① 첫 실행과 텍스트·표·지표", path: "/pre-mid/unit-02/10-streamlit-basics-text-display.html" },
        { title: "11. Streamlit 기초 ② 입력 위젯과 레이아웃 배치", path: "/pre-mid/unit-02/11-streamlit-widgets-and-layout.html" },
        { title: "12. Streamlit 기초 ③ Rerun 원리와 session_state", path: "/pre-mid/unit-02/12-streamlit-rerun-and-session-state.html" },
        { title: "13. 첫 Streamlit 멀티턴 챗봇과 중복 호출 방지", path: "/pre-mid/unit-02/13-streamlit-first-chatbot.html" },
        { title: "🚀 [미니 프로젝트 03] 페르소나 멀티턴 면접 코치 Streamlit 챗봇", path: "/pre-mid/unit-02/mp03-persona-interview-coach-streamlit.html" }
      ]
    },
    {
      group: "Unit 03 · LangChain과 직선형·멀티모달 RAG (25강 + 미니PJT 2)",
      items: [
        { title: "00. 환각은 왜 생길까? RAG와 LangChain 전체 지도", path: "/pre-mid/unit-03/index.html" },
        { title: "01. ChatOpenAI · init_chat_model 초기화와 메시지 객체", path: "/pre-mid/unit-03/01-langchain-models-and-messages.html" },
        { title: "02. 프롬프트 템플릿(PromptTemplate · Chat)", path: "/pre-mid/unit-03/02-prompt-templates.html" },
        { title: "03. 출력 파서와 LCEL(|) 파이프 조립 원리", path: "/pre-mid/unit-03/03-output-parsers-and-lcel-pipe.html" },
        { title: "04. invoke · batch · stream과 Runnable 기초", path: "/pre-mid/unit-03/04-lcel-execution-interface.html" },
        { title: "04b. RunnableConfig와 런타임 설정 바꾸기 (with_config · configurable)", path: "/pre-mid/unit-03/04b-runnable-config-and-runtime-configure.html" },
        { title: "05. Document 구조와 PDF 로딩 · 메타데이터 보존", path: "/pre-mid/unit-03/05-pdf-loading-and-metadata.html" },
        { title: "05b. 한국형 실무 로더: HWP · HWPX 문서와 웹 페이지(BS4) 수집", path: "/pre-mid/unit-03/05b-hwp-hwpx-and-web-loaders.html" },
        { title: "06. 청킹(Chunking) 기초와 분할기 동작 원리", path: "/pre-mid/unit-03/06-chunking-fundamentals.html" },
        { title: "07. 실전 청킹 실험: 쪽 경계 예외 조항 구출하기", path: "/pre-mid/unit-03/07-page-boundary-chunking-lab.html" },
        { title: "08. 임베딩(Embedding) 원리와 의미 유사도 계산", path: "/pre-mid/unit-03/08-embeddings-and-similarity.html" },
        { title: "09. 벡터 저장소 ① Chroma 저장과 새 커널 재로딩", path: "/pre-mid/unit-03/09-chroma-vectorstore.html" },
        { title: "10. 벡터 저장소 ② 동일 벡터 FAISS 비교와 필터링", path: "/pre-mid/unit-03/10-faiss-comparison-and-filters.html" },
        { title: "🚀 [미니 프로젝트 04] 다형식 문서(HWPX·PDF·웹) 통합 색인 & 필터 검색기", path: "/pre-mid/unit-03/mp04-multiformat-doc-indexer-and-filter-search.html" },
        { title: "11. Retriever 변환과 첫 RAG 문맥 조립 체인", path: "/pre-mid/unit-03/11-retriever-and-rag-context.html" },
        { title: "12. 구판·개정판 출처 인용과 근거 부족 보류(Abstain)", path: "/pre-mid/unit-03/12-version-citation-and-abstain.html" },
        { title: "12b. 근거 문자 구간까지 검수하는 정보 추출: LangExtract", path: "/pre-mid/unit-03/12b-langextract-grounded-span-extraction.html" },
        { title: "13. 검색 품질 평가 지표 (Hit@K · Recall@K · MRR@K)", path: "/pre-mid/unit-03/13-retrieval-metrics-recall-mrr.html" },
        { title: "13b. 하이브리드 검색(BM25 + Vector)과 RRF", path: "/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html" },
        { title: "13b-2. Kiwi 한국어 형태소 BM25와 대체 토크나이저·Sparse 비교", path: "/pre-mid/unit-03/13b2-kiwi-korean-bm25-and-sparse-alternatives.html" },
        { title: "13c. Contextual Retrieval 문맥 부착 청킹과 하이브리드 결합", path: "/pre-mid/unit-03/13c-contextual-retrieval-chunk-enrichment.html" },
        { title: "13d. 고급 검색 패턴: Parent-Child 청킹과 Multi-Query · 구조화 Self-Query", path: "/pre-mid/unit-03/13d-parent-child-and-multiquery-retrievers.html" },
        { title: "14. Reranking(FlashRank) 재정렬 원리와 효과 해석", path: "/pre-mid/unit-03/14-reranking-with-flashrank.html" },
        { title: "14b. 멀티모달 Vision PDF 표 · 차트 RAG (무-GPU)", path: "/pre-mid/unit-03/14b-multimodal-vision-pdf-table-chart-rag.html" },
        { title: "15. 3종 캐시 구분과 첫 LangSmith 실행 기록 열기", path: "/pre-mid/unit-03/15-three-caches-and-first-trace.html" },
        { title: "16. 통합 실습: 출처가 보이는 Streamlit RAG 챗봇", path: "/pre-mid/unit-03/16-streamlit-rag-chatbot.html" },
        { title: "🚀 [미니 프로젝트 05] 사내 취업규칙 하이브리드 RAG 출처·보류 챗봇", path: "/pre-mid/unit-03/mp05-hr-policy-hybrid-rag-citation-chatbot.html" }
      ]
    },
    {
      group: "Unit 04 · OpenAI SDK 워크플로 패턴 (13강 + 미니PJT 2)",
      items: [
        { title: "00. 단일 호출을 넘어: 워크플로 vs 자율 에이전트", path: "/pre-mid/unit-04/index.html" },
        { title: "01. 프롬프트 체이닝 ① 단계 분리의 원리", path: "/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html" },
        { title: "02. 프롬프트 체이닝 ② 중간 출력 검사와 누락 추적", path: "/pre-mid/unit-04/02-chaining-intermediate-debugging.html" },
        { title: "03. 라우팅 ① 구조화 의도 분류기 설계", path: "/pre-mid/unit-04/03-routing-classification.html" },
        { title: "04. 라우팅 ② Python 분기 실행과 누락 정보 재질문", path: "/pre-mid/unit-04/04-routing-clarification-and-dispatch.html" },
        { title: "05. 병렬화 기초: 초보자를 위한 async/await와 AsyncOpenAI", path: "/pre-mid/unit-04/05-python-async-for-llm.html" },
        { title: "06. 병렬화 실전 ① 다관점 동시 호출(asyncio.gather)과 결과 종합", path: "/pre-mid/unit-04/06-parallelization-and-partial-retry.html" },
        { title: "06b. [심화] 병렬화 실전 ② 부분 실패 재시도(지수 백오프)와 Fail-Closed", path: "/pre-mid/unit-04/06b-partial-retry-and-fail-closed.html" },
        { title: "🚀 [미니 프로젝트 06] 문의 의도 라우터 & 3관점 병렬 상품·뉴스 브리핑 봇", path: "/pre-mid/unit-04/mp06-intent-router-and-parallel-product-briefing.html" },
        { title: "07. 오케스트레이터–워커 ① 동적 과제 계획과 상한 통제", path: "/pre-mid/unit-04/07-orchestrator-dynamic-planning.html" },
        { title: "08. 오케스트레이터–워커 ② 워커 실행과 보고서 취합", path: "/pre-mid/unit-04/08-workers-execution-and-synthesis.html" },
        { title: "09. 평가자–최적화 ① 생성·평가·피드백 루프", path: "/pre-mid/unit-04/09-evaluator-optimizer-loop.html" },
        { title: "10. 평가자–최적화 ② 3가지 종료 조건과 안전장치", path: "/pre-mid/unit-04/10-stopping-conditions-and-guardrails.html" },
        { title: "11. 통합 실습: Streamlit 단계별 중간 결과 추적기", path: "/pre-mid/unit-04/11-streamlit-workflow-inspector.html" },
        { title: "🚀 [미니 프로젝트 07] 자동 코드·블로그 리뷰어 & 맞춤 여행 플래너", path: "/pre-mid/unit-04/mp07-code-blog-reviewer-and-travel-planner.html" }
      ]
    },
    {
      group: "Unit 05 · LangGraph와 자기교정 RAG (19강 + 미니PJT 1)",
      items: [
        { title: "00. LangGraph란? 왜 상태 그래프(StateGraph)인가", path: "/pre-mid/unit-05/index.html" },
        { title: "01. 상태(State) 설계와 TypedDict 화이트보드", path: "/pre-mid/unit-05/01-state-schema-and-typeddict.html" },
        { title: "02. Node · Edge · compile() 가장 작은 그래프", path: "/pre-mid/unit-05/02-nodes-edges-first-graph.html" },
        { title: "03. 리듀서(Reducer) 원리: 덮어쓰기 vs 누적하기", path: "/pre-mid/unit-05/03-reducers-overwrite-vs-append.html" },
        { title: "04. 조건부 간선(add_conditional_edges) 분기 제어", path: "/pre-mid/unit-05/04-conditional-edges.html" },
        { title: "05. 순환(Loop) 재작성과 안전한 종료 제어", path: "/pre-mid/unit-05/05-loops-and-termination.html" },
        { title: "05b. Send로 구현하는 동적 병렬 분기(Map-Reduce)", path: "/pre-mid/unit-05/05b-send-dynamic-map-reduce.html" },
        { title: "05c. 서브그래프(Subgraphs): 독립 스키마 변환과 다계층 모듈화", path: "/pre-mid/unit-05/05c-subgraphs-modular-and-nested-schemas.html" },
        { title: "06. 대화 메시지 상태와 add_messages 리듀서", path: "/pre-mid/unit-05/06-messages-state-and-reducer.html" },
        { title: "07. 체크포인터·스레드 격리와 정적 중단(interrupt_before)·타임 트래블", path: "/pre-mid/unit-05/07-checkpointer-and-threads.html" },
        { title: "07b. Functional API(@entrypoint · @task)와 내구 실행", path: "/pre-mid/unit-05/07b-functional-api-entrypoint-and-task.html" },
        { title: "07c. LangGraph 스트리밍 완전 정복 (5대 모드 · stream_writer · astream_events)", path: "/pre-mid/unit-05/07c-langgraph-streaming-modes-and-events.html" },
        { title: "08. RAG 그래프 ① Unit 03 Retriever 노드 연결", path: "/pre-mid/unit-05/08-retriever-node-integration.html" },
        { title: "09. RAG 그래프 ② 대상 모델·판본 시행일 판별", path: "/pre-mid/unit-05/09-target-resolution-and-metadata.html" },
        { title: "10. RAG 그래프 ③ 근거 적합성 및 복합 질문 충분성 판정", path: "/pre-mid/unit-05/10-evidence-grading-node.html" },
        { title: "11. RAG 그래프 ④ 조건 보존 질의 재작성과 재검색", path: "/pre-mid/unit-05/11-query-rewrite-and-retry.html" },
        { title: "12. RAG 그래프 ⑤ 답변 보류 노드와 CRAG 완주", path: "/pre-mid/unit-05/12-abstain-node-and-full-crag.html" },
        { title: "12b. 그래프 RAG 아키텍처 확장: CRAG vs Self-RAG vs Adaptive-RAG", path: "/pre-mid/unit-05/12b-self-rag-and-adaptive-rag.html" },
        { title: "13. 통합 실습: 경로가 보이는 Streamlit LangGraph 챗봇", path: "/pre-mid/unit-05/13-streamlit-graph-path-app.html" },
        { title: "🚀 [미니 프로젝트 08] 환각 자가검증(Self-RAG · CRAG) 법률·약관 상담 그래프", path: "/pre-mid/unit-05/mp08-self-verifying-legal-policy-graph-advisor.html" }
      ]
    },
    {
      group: "Unit 06 · LangSmith RAG LLMOps (12강 + 미니PJT 1)",
      items: [
        { title: "00. LLMOps와 LangSmith 핵심 개념 입문", path: "/pre-mid/unit-06/index.html" },
        { title: "01. LangSmith 추적 기초 (@traceable · Run 트리)", path: "/pre-mid/unit-06/01-langsmith-setup-and-first-trace.html" },
        { title: "02. 메타데이터 · 태그 기록과 실행 조건 필터링", path: "/pre-mid/unit-06/02-tags-metadata-and-filtering.html" },
        { title: "03. 실패 Trace 진단: 검색 누락 vs 생성 오독", path: "/pre-mid/unit-06/03-failure-trace-a-vs-b-diagnosis.html" },
        { title: "04. 골든 데이터셋 설계와 dev / holdout 분리", path: "/pre-mid/unit-06/04-golden-dataset-design.html" },
        { title: "05. 자동 평가자 ① 코드 기반 인용·보류 정밀 채점", path: "/pre-mid/unit-06/05-rule-based-evaluators.html" },
        { title: "06. 자동 평가자 ② LLM-as-Judge 근거성(Groundedness)", path: "/pre-mid/unit-06/06-llm-as-judge-groundedness.html" },
        { title: "06b. RAGAS 프레임워크: 한국어 합성 테스트셋 생성과 4대 지표 평가", path: "/pre-mid/unit-06/06b-ragas-korean-testset-and-metrics.html" },
        { title: "07. 기준선(Baseline) 측정: LCEL vs LangGraph CRAG", path: "/pre-mid/unit-06/07-baseline-lcel-vs-langgraph.html" },
        { title: "08. 단일 변수 통제 실험과 정답 순위·토큰 비교", path: "/pre-mid/unit-06/08-controlled-experiment.html" },
        { title: "09. 채택 판단(SHIP / HOLD) 게이트와 회귀 VETO", path: "/pre-mid/unit-06/09-ship-hold-decision-gate.html" },
        { title: "10. 신규 실패의 회귀 등록과 중간 프로젝트 연결", path: "/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html" },
        { title: "🚀 [미니 프로젝트 09] 중간PJT 리허설: RAG 품질 부검 · RAGAS · SHIP/HOLD 리포트", path: "/pre-mid/unit-06/mp09-rag-audit-ragas-and-ship-hold-report.html" }
      ]
    },
    {
      group: "Unit 07 · 컨텍스트 엔지니어링 4대 축과 에이전트 (53~65일 · 26강 + 미니PJT 3)",
      items: [
        { title: "00. 프롬프트 엔지니어링을 넘어 컨텍스트 엔지니어링으로", path: "/post-mid/unit-07/index.html" },
        { title: "01. Function Calling 원리와 수동 도구 실행 루프", path: "/post-mid/unit-07/01-function-calling-and-tool-loop.html" },
        { title: "02. 매뉴얼 검색(Retriever Tool)과 정형 주문 원장 조회 결합", path: "/post-mid/unit-07/02-retriever-tool-and-db-read-tools.html" },
        { title: "03. 수동 루프 vs ToolNode 그래프 vs create_agent 정책", path: "/post-mid/unit-07/03-toolnode-and-create-agent.html" },
        { title: "03a-2. 미들웨어 기초: 6단계 훅 생명주기와 내장 미들웨어(복원력·예산·Todo)", path: "/post-mid/unit-07/03a2-middleware-lifecycle-and-prebuilt.html" },
        { title: "03b. 미들웨어 체이닝과 5단계 에이전틱 워크플로 구현", path: "/post-mid/unit-07/03b-agentic-workflows-5stages-with-create-agent.html" },
        { title: "04. [축 ① 적시 로딩] SKILL.md 구조와 단계적 공개", path: "/post-mid/unit-07/04-skill-progressive-disclosure-basics.html" },
        { title: "05. [축 ① 적시 로딩] 상시 적재 vs 온디맨드 Skill 토큰·정확도", path: "/post-mid/unit-07/05-skill-routing-and-token-budget.html" },
        { title: "06. [축 ② 수명주기·압축] 단기 메모리 압축(trim · 요약)", path: "/post-mid/unit-07/06-short-term-compaction-trim-and-summary.html" },
        { title: "07. [축 ② 수명주기·압축] 장기 기억 LangGraph Store·시맨틱 검색과 네임스페이스", path: "/post-mid/unit-07/07-long-term-memory-store-and-namespaces.html" },
        { title: "08. [축 ② 수명주기·압축] 런타임 동적 주입과 3단계 기억 격리", path: "/post-mid/unit-07/08-runtime-context-and-3step-isolation-test.html" },
        { title: "🚀 [미니 프로젝트 10] 취향을 기억하는 VIP 컨시어지 에이전트 (Skill · Store)", path: "/post-mid/unit-07/mp10-vip-concierge-skill-and-semantic-memory.html" },
        { title: "09. [축 ③ 표준 연결] MCP 프로토콜 구조와 커스텀 MCP 서버 직접 제작", path: "/post-mid/unit-07/09-mcp-architecture-and-fastmcp-server.html" },
        { title: "09b. [축 ③ 표준 연결] 대표 상용·공식 MCP 4종(Context7·FS·웹·DB)과 LangGraph 연동", path: "/post-mid/unit-07/09b-commercial-mcp-servers-with-langgraph.html" },
        { title: "10. [축 ③ 표준 연결] 다중 MCP 예외 격리와 도구 스키마 과다 노출 제어", path: "/post-mid/unit-07/10-mcp-client-and-tool-exposure-control.html" },
        { title: "11. [축 ④ 컨텍스트 격리] 서브에이전트 위임과 컨텍스트 오염 차단", path: "/post-mid/unit-07/11-subagent-delegation-and-context-isolation.html" },
        { title: "12. [축 ④ 컨텍스트 격리] 단일 vs 서브에이전트 토큰·호출 기록 대조", path: "/post-mid/unit-07/12-single-vs-subagent-token-and-trace-audit.html" },
        { title: "12b. [조합 워크플로] 병렬 조사와 서브에이전트 오케스트레이터", path: "/post-mid/unit-07/12b-parallel-and-orchestrator-workflows.html" },
        { title: "12c. [조합 워크플로] 멀티에이전트 핸드오프와 Swarm 제어권 이양", path: "/post-mid/unit-07/12c-multi-agent-handoffs-and-swarm.html" },
        { title: "12d. [조합 워크플로] Supervisor 패턴과 2팀 계층형(Hierarchical) 멀티에이전트", path: "/post-mid/unit-07/12d-supervisor-and-hierarchical-agent-teams.html" },
        { title: "🚀 [미니 프로젝트 11] 상용·커스텀 MCP 연동 멀티에이전트 리서치 팀", path: "/post-mid/unit-07/mp11-mcp-multi-agent-research-team.html" },
        { title: "13. [거버넌스 ① HITL] 왜 사람 승인이 필요한가와 HumanInTheLoopMiddleware", path: "/post-mid/unit-07/13-read-write-separation-and-hitl-interrupt.html" },
        { title: "13b. [거버넌스 실습] Streamlit 승인·수정·거절 버튼형 HITL 챗봇 구현", path: "/post-mid/unit-07/13b-hitl-streamlit-approval-chatbot.html" },
        { title: "14. [거버넌스 ② 보안] 간접 프롬프트 인젝션 차단과 한국어 PII 마스킹", path: "/post-mid/unit-07/14-indirect-prompt-injection-and-pii-guardrails.html" },
        { title: "15. [거버넌스 ② 검증] GEV 루프와 타입 안전 도구 계약", path: "/post-mid/unit-07/15-gev-verification-and-typesafe-contracts.html" },
        { title: "15b. [의사결정 모델 ① 기초] TypeSafe Jev란 무엇인가와 LangChain Decisions API", path: "/post-mid/unit-07/15b-typesafe-jev-basics-and-langchain-decisions.html" },
        { title: "15c. [의사결정 모델 ② 실전] LangGraph Jev 라우팅과 AutoMode · ModelRouter 미들웨어", path: "/post-mid/unit-07/15c-typesafe-jev-langgraph-and-agent-middleware.html" },
        { title: "16. 에이전트 실행 경로(Trajectory) 점검과 외부 상태 단언 기초", path: "/post-mid/unit-07/16-agent-trajectory-and-state-assertion-intro.html" },
        { title: "🚀 [미니 프로젝트 12] 한국어 PII 가드레일 & 고액 승인 HITL 상담 데스크", path: "/post-mid/unit-07/mp12-pii-guardrail-and-hitl-approval-desk.html" }
      ]
    },
    {
      group: "Unit 08 · PostgreSQL·트랜잭션과 비동기 DB (66~68일 · 8강)",
      items: [
        { title: "00. 왜 에이전트에 관계형 DB와 트랜잭션이 필요할까?", path: "/post-mid/unit-08/index.html" },
        { title: "01. 로컬 PostgreSQL 연결과 관계형 스키마(PK · FK · CHECK)", path: "/post-mid/unit-08/01-postgres-setup-and-relational-schema.html" },
        { title: "02. SELECT · WHERE · 정렬과 NULL 안전 조건 필터링", path: "/post-mid/unit-08/02-sql-select-where-order.html" },
        { title: "03. JOIN 테이블 결합과 GROUP BY · HAVING 고객별 집계", path: "/post-mid/unit-08/03-sql-join-and-group-by.html" },
        { title: "04. INSERT · UPDATE · DELETE 바인딩과 SQL 인젝션 차단", path: "/post-mid/unit-08/04-dml-parameter-binding-and-sql-injection.html" },
        { title: "05. 트랜잭션 원자성(COMMIT vs ROLLBACK)과 부분 변경 복구", path: "/post-mid/unit-08/05-transactions-commit-rollback-isolation.html" },
        { title: "06. 비동기 DB 커넥션 풀(AsyncConnectionPool)과 세션 수명주기", path: "/post-mid/unit-08/06-async-psycopg-pool-and-session-lifecycle.html" },
        { title: "07. Text-to-SQL 에이전트: 스키마 탐색 · 쿼리 자가 교정 · 읽기 전용 안전장치", path: "/post-mid/unit-08/07-text-to-sql-agent-and-guardrails.html" }
      ]
    },
    {
      group: "Unit 09 · 영속 메모리 · FastAPI · 스트리밍 웹 UI (11강 + 미니PJT 1)",
      items: [
        { title: "00. 영속 메모리 · FastAPI 백엔드 · 스트리밍 웹 UI 한눈에 보기", path: "/post-mid/unit-09/index.html" },
        { title: "01. 전반부 매뉴얼의 pgvector 이관과 Chroma 기준선 대조", path: "/post-mid/unit-09/01-pgvector-migration-and-chroma-comparison.html" },
        { title: "02. PostgresSaver · PostgresStore 영속 전환과 재연결 복원", path: "/post-mid/unit-09/02-postgressaver-and-postgresstore-persistence.html" },
        { title: "03. FastAPI 비동기 lifespan 커넥션 풀 공유와 Pydantic 계약", path: "/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html" },
        { title: "04. 에이전트 SSE 스트리밍과 /resume 승인 재개 엔드포인트", path: "/post-mid/unit-09/04-sse-streaming-and-hitl-resume-endpoints.html" },
        { title: "04b. 팀 경계를 넘는 위임: A2A 프로토콜 원격 에이전트 호출", path: "/post-mid/unit-09/04b-a2a-remote-agent-delegation.html" },
        { title: "05. 인증 세션(user_id)↔thread_id 소유권 검증과 403 차단", path: "/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html" },
        { title: "06. 웹 프론트엔드 기초: HTML·CSS·JS 이벤트와 ID 상태 렌더링", path: "/post-mid/unit-09/06-web-dom-events-and-state-rendering.html" },
        { title: "07. 브라우저 fetch + ReadableStream SSE 파서와 오류 처리", path: "/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html" },
        { title: "08. 통합 실습: 스트리밍 + HITL 승인 카드 풀스택 웹 콘솔", path: "/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html" },
        { title: "09. 최종 프로젝트 프론트엔드 범위와 스트리밍 보일러플레이트 가이드", path: "/post-mid/unit-09/09-frontend-scope-and-project-boilerplate-guide.html" },
        { title: "🚀 [미니 프로젝트 13] 매출 분석 Text-to-SQL & FastAPI 실시간 SSE 콘솔", path: "/post-mid/unit-09/mp13-sales-text2sql-and-fastapi-sse-console.html" }
      ]
    },
    {
      group: "Unit 10 · 리눅스 · Docker · AWS · CI/CD (9강)",
      items: [
        { title: "00. 로컬 풀스택에서 컨테이너 · AWS · CI/CD 자동 배포로", path: "/post-mid/unit-10/index.html" },
        { title: "01. Docker 진입 전 리눅스·네트워크·환경변수 기초 체력", path: "/post-mid/unit-10/01-linux-process-port-and-env-basics.html" },
        { title: "02. 레이어 캐시와 보안을 지키는 FastAPI Dockerfile 설계", path: "/post-mid/unit-10/02-dockerfile-layer-caching-and-api-image.html" },
        { title: "03. Docker Compose 멀티 컨테이너 · 내부 DNS · 영속 볼륨", path: "/post-mid/unit-10/03-docker-compose-api-postgres-and-volumes.html" },
        { title: "04. 컨테이너 장애 대비 훈련: PostgreSQL 스냅샷 백업과 복원", path: "/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html" },
        { title: "05. AWS 배포 선행 가드레일: IAM · 보안 그룹 · 과금 알림", path: "/post-mid/unit-10/05-aws-iam-security-group-and-billing-alarm.html" },
        { title: "06. AWS EC2 배포 절차 · 리버스 프록시(Nginx) · 복구 런북", path: "/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html" },
        { title: "07. CI 자동화를 위한 pytest 비동기 API · 권한 · 트랜잭션 스위트", path: "/post-mid/unit-10/07-pytest-api-and-agent-smoke-suite.html" },
        { title: "08. GitHub Actions CI/CD 파이프라인과 실패 변경 배포 자동 차단", path: "/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html" }
      ]
    },
    {
      group: "Unit 10B · Deep Agents와 에이전트 하네스 (5강)",
      items: [
        { title: "00. 프롬프트 의존('바이브 코딩')을 넘어 에이전트 하네스로", path: "/post-mid/unit-10b/index.html" },
        { title: "01. Deep Agents 아키텍처와 가상 파일시스템 무손실 오프로딩", path: "/post-mid/unit-10b/01-deep-agents-virtual-fs-and-composite-backend.html" },
        { title: "02. 코딩·데이터 분석 하네스: AGENTS.md · SKILL.md · 멀티모달 검수", path: "/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html" },
        { title: "03. 하네스 보안 경계(HITL · 샌드박스)와 비용 $0 결정론적 테스팅", path: "/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html" },
        { title: "04. 범용 Pandas EDA · 시각화 데이터 분석 에이전트 파이프라인", path: "/post-mid/unit-10b/04-pandas-eda-data-analysis-agent.html" }
      ]
    },
    {
      group: "Unit 11 · 서비스 LLMOps와 AgentEvals 게이트 (11강 + 미니PJT 1)",
      items: [
        { title: "00. 왜 에이전트 서비스에는 AgentEvals와 배포 게이트가 필요할까?", path: "/post-mid/unit-11/index.html" },
        { title: "01. 실서비스 End-to-End 단일 Trace와 5대 버전 매니페스트", path: "/post-mid/unit-11/01-service-end-to-end-trace-and-version-manifest.html" },
        { title: "02. 운영 RAG 심화 평가: 기준일·개정판 분기 3분리 채점", path: "/post-mid/unit-11/02-production-rag-temporal-and-citation-eval.html" },
        { title: "03. AgentEvals ① 도구 호출 궤적 4모드와 인자 정합성", path: "/post-mid/unit-11/03-agentevals-trajectory-match-modes.html" },
        { title: "04. AgentEvals ② 조회·HITL 선행과 PostgreSQL 부작용 감사", path: "/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html" },
        { title: "04b. AgentEvals 멀티턴 사용자 시뮬레이션과 페르소나 회귀 검증", path: "/post-mid/unit-11/04b-multiturn-user-simulation-openevals.html" },
        { title: "05. 기준선 vs 후보 버전 품질·지연·토큰·비용(USD) 파레토 비교", path: "/post-mid/unit-11/05-cost-latency-quality-pareto-comparison.html" },
        { title: "05b. 평가에서 자동 개선으로: GEPA 프롬프트 최적화와 Holdout 판정", path: "/post-mid/unit-11/05b-gepa-reflective-prompt-optimization.html" },
        { title: "06. GitHub Actions 연동 CI 회귀 검사기와 배포 차단 게이트", path: "/post-mid/unit-11/06-ci-regression-gate-and-deploy-blocker.html" },
        { title: "07. 시험 배포(Canary) 모니터링: 지연·오류율·피드백 집계", path: "/post-mid/unit-11/07-canary-monitoring-and-feedback-collection.html" },
        { title: "08. 운영 실패 Trace 재현·수리·회귀 편입과 Holdout 최종 승인", path: "/post-mid/unit-11/08-production-incident-to-regression-loop.html" },
        { title: "🚀 [미니 프로젝트 14] 최종PJT 리허설: CSV 분석 Deep Agent & AgentEvals 배포 게이트", path: "/post-mid/unit-11/mp14-csv-eda-deep-agent-and-ci-deploy-gate.html" }
      ]
    },
    {
      group: "Unit 12 (Special) · 실전 바이브코딩 & 에이전틱 공학 (13강)",
      items: [
        { title: "00. 프롬프트 요행을 넘어 에이전틱 소프트웨어 공학으로", path: "/post-mid/unit-12/index.html" },
        { title: "01. 바이브코딩 개요와 유료 플랜 모델 · Effort 전략", path: "/post-mid/unit-12/01-vibe-coding-overview-and-paradigm.html" },
        { title: "02. 실패하는 바이브코딩 10대 케이스북", path: "/post-mid/unit-12/02-ten-vibe-coding-failure-cases.html" },
        { title: "03. 기본 지침(AGENTS.md · CLAUDE.md)과 컨텍스트 위생", path: "/post-mid/unit-12/03-agents-md-and-context-hygiene.html" },
        { title: "04. SDD 명세 주도 개발 (EARS · specs/ · /plan)", path: "/post-mid/unit-12/04-spec-driven-development-pipeline.html" },
        { title: "05. 실용 DDD와 브라운필드 레거시 리팩터링", path: "/post-mid/unit-12/05-practical-ddd-and-brownfield-refactoring.html" },
        { title: "06. 에이전틱 TDD와 테스트 변조 원천 차단", path: "/post-mid/unit-12/06-agentic-tdd-and-anti-tampering.html" },
        { title: "07. 하네스 ① Skills 생태계 활용과 커스텀 제작", path: "/post-mid/unit-12/07-harness-skills-ecosystem-and-custom.html" },
        { title: "08. 하네스 ② 필수 외부 MCP와 커스텀 MCPServer", path: "/post-mid/unit-12/08-harness-mcp-ecosystem-and-fastmcp.html" },
        { title: "09. 하네스 ③ Hooks 보안 차단과 자동 품질 게이트", path: "/post-mid/unit-12/09-harness-hooks-security-and-quality-gate.html" },
        { title: "10. 하네스 ④ Subagents & git worktree 적대적 감사", path: "/post-mid/unit-12/10-harness-subagents-and-git-worktree.html" },
        { title: "11. DayPilot 실전 ① PostgreSQL · FastAPI · 에이전트 구축", path: "/post-mid/unit-12/11-daypilot-fullstack-backend-and-agent.html" },
        { title: "12. DayPilot 실전 ② React(TS+Tailwind) 프론트 & E2E 완주", path: "/post-mid/unit-12/12-daypilot-react-frontend-and-browser-e2e.html" }
      ]
    },
    {
      group: "부록 (선택 심화) · 실무/금융/취업 (14강 + 전체 지도)",
      isAppendix: true,
      items: [
        { title: "A-00. 부록 전체 지도 · 상황별 발췌 가이드", path: "/appendix/index.html" },
        { title: "A-01. [선택] LLM 서빙(KV Cache·양자화)·오픈웨이트·파인튜닝", path: "/appendix/01-llm-inference-openweights-and-finetuning.html" },
        { title: "A-02. [선택] uv·pytest 실전 · LCEL 복원력 · st.write_stream", path: "/appendix/02-uv-pytest-lcel-resilience-and-streaming.html" },
        { title: "A-03. [선택] 증분 색인(RecordManager) · 문서 ACL · pgvector 튜닝", path: "/appendix/03-incremental-indexing-and-document-acl-rag.html" },
        { title: "A-04. [선택] AI 기본법·금소법 · mcp 2.x OAuth · Store 삭제권", path: "/appendix/04-fintech-regulation-mcp2-oauth-and-store-governance.html" },
        { title: "A-05. [선택] 상용 FastAPI: JWT·Argon2 · 429 쿼터 · RFC 9457", path: "/appendix/05-production-jwt-auth-rate-limit-and-rfc9457.html" },
        { title: "A-06. [선택] Alembic 무중단 마이그레이션 · 443 TLS · SAST 게이트", path: "/appendix/06-alembic-migrations-tls-docker-and-sast-gate.html" },
        { title: "A-07. [선택] 휴먼 평가(Cohen's κ · Bootstrap CI) · 합성셋 · FinOps", path: "/appendix/07-human-eval-alignment-synthetic-data-and-finops.html" },
        { title: "A-08. [워크숍] 다형식 오피스(MarkItDown) RAG & 음성 AI(STT/TTS)", path: "/appendix/08-multiformat-markitdown-and-voice-agent-workshop.html" },
        { title: "A-09. [워크숍] 자동 레드팀(Red Teaming)과 ASR 정량 보안 리포트", path: "/appendix/09-automated-red-teaming-and-asr-security-report.html" },
        { title: "A-10. [커리어] 취업·프로젝트 마감 핸드북 (루브릭·ADR·면접 15선)", path: "/appendix/10-career-interview-adr-postmortem-handbook.html" },
        { title: "A-11. [선택] GraphRAG ① (1단계: 인메모리) 지식 그래프 구축과 Local 탐색", path: "/appendix/11-graphrag-knowledge-graph-and-local-search.html" },
        { title: "A-12. [선택] GraphRAG ② (1단계: 인메모리) 커뮤니티 요약(Global)과 라우팅", path: "/appendix/12-graphrag-community-summary-and-hybrid-routing.html" },
        { title: "A-13. [선택] GraphRAG ③ (2단계: PostgreSQL) pgvector + WITH RECURSIVE 실무 그래프", path: "/appendix/13-postgresql-pgvector-recursive-graphrag.html" },
        { title: "A-14. [선택] GraphRAG ④ (3단계: Neo4j 컨테이너) Cypher · Text2Cypher와 3단계 비교", path: "/appendix/14-neo4j-cypher-and-text2cypher-graphrag.html" }
      ]
    }
  ];

  const PY_CTRL_KEYWORDS = new Set([
    "if", "elif", "else", "for", "while", "try", "except", "finally", "with",
    "return", "yield", "raise", "break", "continue", "pass", "import", "from",
    "as", "async", "await", "assert", "match", "case", "del"
  ]);

  const PY_DECL_KEYWORDS = new Set([
    "def", "class", "lambda", "and", "or", "not", "in", "is",
    "global", "nonlocal", "True", "False", "None"
  ]);

  const PY_BUILTIN_TYPES = new Set([
    "str", "int", "float", "bool", "dict", "list", "tuple", "set", "bytes",
    "frozenset", "object", "type", "complex", "slice", "range",
    "Exception", "BaseException", "ValueError", "KeyError", "TypeError",
    "RuntimeError", "IndexError", "AttributeError", "ZeroDivisionError",
    "FileNotFoundError", "AssertionError", "StopIteration"
  ]);

  const SHELL_COMMANDS = new Set([
    "uv", "git", "python", "python3", "py", "pip", "jupyter", "streamlit", "pytest",
    "cd", "mkdir", "cp", "mv", "rm", "ls", "echo", "export", "cat", "gh",
    "node", "npx", "curl", "source", "lsof",
    "claude", "codex", "agy", "npm", "tsc", "docker", "uvicorn",
    "Copy-Item", "Get-NetTCPConnection", "Start-Process"
  ]);

  const SHELL_SUBCOMMANDS = new Set([
    "run", "sync", "add", "status", "diff", "log", "branch", "switch",
    "checkout", "worktree", "commit", "push", "pull", "merge", "pr",
    "nbconvert", "clone", "init", "restore", "stash",
    "install", "build", "dev", "test", "compose", "up", "down", "exec", "mcp"
  ]);

  function escapeHtmlText(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function escapeHtmlAttr(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/"/g, "&quot;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function extractTextAndHighlights(codeEl) {
    let fullText = "";
    const rawRanges = [];
    function walk(node) {
      if (node.nodeType === Node.TEXT_NODE) {
        fullText += node.nodeValue || "";
      } else if (node.nodeType === Node.ELEMENT_NODE) {
        const isHl = node.classList && node.classList.contains("code-hl");
        const start = fullText.length;
        for (let i = 0; i < node.childNodes.length; i++) {
          walk(node.childNodes[i]);
        }
        const end = fullText.length;
        if (isHl && end > start) {
          rawRanges.push({
            start: start,
            end: end,
            tip: (node.getAttribute("data-tip") || "").trim(),
            title: (node.getAttribute("data-tip-title") || "").trim(),
            explicitGroup: (node.getAttribute("data-hl-group") || "").trim()
          });
        }
      }
    }
    walk(codeEl);

    let autoGroupSeq = 0;
    const hlRanges = [];
    for (let i = 0; i < rawRanges.length; i++) {
      const cur = rawRanges[i];
      const prev = i > 0 ? hlRanges[i - 1] : null;
      let groupId = cur.explicitGroup || "";
      let tip = cur.tip;
      let title = cur.title;

      if (!groupId && prev) {
        const gap = fullText.slice(prev[1], cur.start);
        const isAdjacentLine = /^[ \t]*\r?\n[ \t]*$/.test(gap);
        if (isAdjacentLine && ((tip && tip === prev[2]) || (!tip && prev[2]))) {
          groupId = prev[3];
          if (!tip) tip = prev[2];
          if (!title) title = prev[4];
        }
      }
      if (!groupId) {
        autoGroupSeq += 1;
        groupId = "hlg-" + autoGroupSeq;
      }
      hlRanges.push([cur.start, cur.end, tip, groupId, title]);
    }
    return { fullText, hlRanges };
  }

  function scanPythonStringEnd(text, quoteStart, quote) {
    const qLen = quote.length;
    let j = quoteStart + qLen;
    if (qLen === 3) {
      while (j < text.length) {
        if (text[j] === "\\") {
          j += 2;
          continue;
        }
        if (text.startsWith(quote, j)) {
          return j + 3;
        }
        j++;
      }
      return text.length;
    }
    while (j < text.length && text[j] !== "\n") {
      if (text[j] === "\\") {
        j += 2;
        continue;
      }
      if (text[j] === quote) {
        return j + 1;
      }
      j++;
    }
    return j;
  }

  function tokenizeFStringBody(text, bodyStart, bodyEnd, baseOffset, outTokens) {
    let segStart = bodyStart;
    let k = bodyStart;
    while (k < bodyEnd) {
      if (text[k] === "{" && k + 1 < bodyEnd && text[k + 1] === "{") {
        k += 2;
        continue;
      }
      if (text[k] === "}" && k + 1 < bodyEnd && text[k + 1] === "}") {
        k += 2;
        continue;
      }
      if (text[k] === "{") {
        if (k > segStart) {
          outTokens.push([baseOffset + segStart, baseOffset + k, "tok-str"]);
        }
        outTokens.push([baseOffset + k, baseOffset + k + 1, "tok-interp"]);
        let m = k + 1;
        let depth = 1;
        let fmtStart = -1;
        while (m < bodyEnd && depth > 0) {
          const ch = text[m];
          if (ch === "'" || ch === '"') {
            const q = text.startsWith(ch.repeat(3), m) ? ch.repeat(3) : ch;
            m = scanPythonStringEnd(text, m, q);
            continue;
          }
          if (ch === "{" || ch === "(" || ch === "[") {
            depth++;
          } else if (ch === "}" || ch === ")" || ch === "]") {
            depth--;
            if (depth === 0) break;
          } else if (depth === 1 && fmtStart === -1 && ch === ":" && text[m + 1] !== "=") {
            fmtStart = m;
          }
          m++;
        }
        const exprEnd = fmtStart !== -1 ? fmtStart : m;
        if (exprEnd > k + 1) {
          const inner = tokenizePython(text.slice(k + 1, exprEnd), baseOffset + k + 1);
          for (let t = 0; t < inner.length; t++) outTokens.push(inner[t]);
        }
        if (fmtStart !== -1 && m > fmtStart) {
          outTokens.push([baseOffset + fmtStart, baseOffset + m, "tok-str-pfx"]);
        }
        if (m < bodyEnd && text[m] === "}") {
          outTokens.push([baseOffset + m, baseOffset + m + 1, "tok-interp"]);
          k = m + 1;
        } else {
          k = m;
        }
        segStart = k;
        continue;
      }
      k++;
    }
    if (bodyEnd > segStart) {
      outTokens.push([baseOffset + segStart, baseOffset + bodyEnd, "tok-str"]);
    }
  }

  function tokenizePython(text, baseOffset) {
    const off = baseOffset || 0;
    const tokens = [];
    const n = text.length;
    let i = 0;
    let prevSigWord = "";
    let prevSigChar = "";

    while (i < n) {
      const ch = text[i];

      // 1. 주석 (# ...)
      if (ch === "#") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([off + i, off + end, "tok-cmt"]);
        i = end;
        continue;
      }

      // 2. 데코레이터 (@traceable, @st.cache_resource 등 줄 첫 비공백 토큰)
      if (ch === "@") {
        const lineStart = text.lastIndexOf("\n", i - 1) + 1;
        if (/^[ \t]*$/.test(text.slice(lineStart, i))) {
          const dm = /^@[A-Za-z_][A-Za-z0-9_.]*/.exec(text.slice(i));
          if (dm) {
            tokens.push([off + i, off + i + dm[0].length, "tok-dec"]);
            i += dm[0].length;
            prevSigWord = "";
            prevSigChar = "@";
            continue;
          }
        }
      }

      // 3. 문자열 리터럴 (접두사 f/r/b/u + 단일/삼중 따옴표)
      const prevChar = i > 0 ? text[i - 1] : "";
      if (!/[A-Za-z0-9_]/.test(prevChar)) {
        const pm = /^([fFrRbBuU]{1,2})?(?:("""|''')|("|'))/.exec(text.slice(i));
        if (pm) {
          const pfx = pm[1] || "";
          const quote = pm[2] || pm[3];
          const quoteStart = i + pfx.length;
          const strEnd = scanPythonStringEnd(text, quoteStart, quote);
          if (pfx.length > 0) {
            tokens.push([off + i, off + quoteStart, "tok-str-pfx"]);
          }
          if (pfx.toLowerCase().indexOf("f") !== -1) {
            const qLen = quote.length;
            const hasClosing = strEnd >= quoteStart + qLen * 2 && text.slice(strEnd - qLen, strEnd) === quote;
            const bodyStart = quoteStart + qLen;
            const bodyEnd = hasClosing ? strEnd - qLen : strEnd;
            tokens.push([off + quoteStart, off + bodyStart, "tok-str"]);
            tokenizeFStringBody(text, bodyStart, bodyEnd, off, tokens);
            if (hasClosing) {
              tokens.push([off + bodyEnd, off + strEnd, "tok-str"]);
            }
          } else {
            tokens.push([off + quoteStart, off + strEnd, "tok-str"]);
          }
          i = strEnd;
          prevSigWord = "";
          prevSigChar = '"';
          continue;
        }
      }

      // 4. 숫자 리터럴
      if (/[0-9]/.test(ch) && !/[A-Za-z0-9_]/.test(prevChar)) {
        const nm = /^(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|\d[\d_]*(?:\.[\d_]+)?(?:[eE][+-]?\d[\d_]*)?)/.exec(text.slice(i));
        if (nm) {
          tokens.push([off + i, off + i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          prevSigWord = "";
          prevSigChar = "0";
          continue;
        }
      }

      // 5. 식별자 · 키워드 · 함수 · 클래스/타입 · 변수
      if (/[A-Za-z_]/.test(ch)) {
        const im = /^[A-Za-z_][A-Za-z0-9_]*/.exec(text.slice(i));
        if (im) {
          const word = im[0];
          const end = i + word.length;
          let look = end;
          while (look < n && (text[look] === " " || text[look] === "\t")) look++;
          const nextCh = look < n ? text[look] : "";

          let cls = "tok-var";
          if (prevSigWord === "def" && prevSigChar !== ".") {
            cls = "tok-fn";
          } else if (prevSigWord === "class" && prevSigChar !== ".") {
            cls = "tok-type";
          } else if (prevSigChar !== "." && PY_CTRL_KEYWORDS.has(word)) {
            cls = "tok-kw-ctrl";
          } else if (prevSigChar !== "." && PY_DECL_KEYWORDS.has(word)) {
            cls = "tok-kw";
          } else if (prevSigChar !== "." && (word === "self" || word === "cls")) {
            cls = "tok-self";
          } else if (PY_BUILTIN_TYPES.has(word) || (/^[A-Z][A-Za-z0-9_]*$/.test(word) && /[a-z]/.test(word))) {
            cls = "tok-type";
          } else if (nextCh === "(") {
            cls = "tok-fn";
          } else if (/^[A-Z][A-Z0-9_]+$/.test(word) && word.length >= 2) {
            cls = "tok-const";
          }

          tokens.push([off + i, off + end, cls]);
          prevSigWord = word;
          prevSigChar = "";
          i = end;
          continue;
        }
      }

      if (ch !== " " && ch !== "\t" && ch !== "\n" && ch !== "\r") {
        prevSigChar = ch;
        prevSigWord = "";
      }
      i++;
    }
    return tokens;
  }

  function tokenizeShell(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    let atCmdStart = true;

    while (i < n) {
      const ch = text[i];
      if (ch === "\n") {
        atCmdStart = true;
        i++;
        continue;
      }
      if (ch === " " || ch === "\t") {
        i++;
        continue;
      }
      if (ch === "#") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === '"' || ch === "'") {
        const end = scanPythonStringEnd(text, i, ch);
        tokens.push([i, end, "tok-str"]);
        atCmdStart = false;
        i = end;
        continue;
      }
      if (ch === "-" && (i === 0 || /\s/.test(text[i - 1]))) {
        const fm = /^--?[A-Za-z0-9_-]+/.exec(text.slice(i));
        if (fm) {
          tokens.push([i, i + fm[0].length, "tok-var"]);
          atCmdStart = false;
          i += fm[0].length;
          continue;
        }
      }
      if (ch === "|" || ch === ";" || (ch === "&" && text[i + 1] === "&")) {
        atCmdStart = true;
        i += ch === "&" ? 2 : 1;
        continue;
      }
      const wm = /^[A-Za-z0-9_./:-]+/.exec(text.slice(i));
      if (wm) {
        const w = wm[0];
        if (atCmdStart && SHELL_COMMANDS.has(w)) {
          tokens.push([i, i + w.length, "tok-fn"]);
          atCmdStart = false;
        } else if (SHELL_SUBCOMMANDS.has(w)) {
          tokens.push([i, i + w.length, "tok-kw"]);
          atCmdStart = false;
        } else if (/^[A-Z_][A-Z0-9_]*=/.test(text.slice(i))) {
          const eqIdx = text.indexOf("=", i);
          tokens.push([i, eqIdx, "tok-var"]);
          i = eqIdx + 1;
          continue;
        } else {
          atCmdStart = false;
        }
        i += w.length;
        continue;
      }
      i++;
    }
    return tokens;
  }

  function tokenizeJson(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if ((ch === "<" || ch === "=" || ch === ">") && (i === 0 || text[i - 1] === "\n")) {
        const cm = /^(?:<<<<<<<|=======|>>>>>>>)[^\n]*/.exec(text.slice(i));
        if (cm) {
          tokens.push([i, i + cm[0].length, "tok-conflict"]);
          i += cm[0].length;
          continue;
        }
      }
      if (ch === '"') {
        const end = scanPythonStringEnd(text, i, '"');
        let look = end;
        while (look < n && (text[look] === " " || text[look] === "\t")) look++;
        tokens.push([i, end, text[look] === ":" ? "tok-var" : "tok-str"]);
        i = end;
        continue;
      }
      if (/[0-9-]/.test(ch)) {
        const nm = /^-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/.exec(text.slice(i));
        if (nm) {
          tokens.push([i, i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          continue;
        }
      }
      if (/[tfn]/.test(ch)) {
        const bm = /^(?:true|false|null)\b/.exec(text.slice(i));
        if (bm) {
          tokens.push([i, i + bm[0].length, "tok-kw"]);
          i += bm[0].length;
          continue;
        }
      }
      i++;
    }
    return tokens;
  }

  function tokenizeTraceback(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if (ch === "#") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (i === 0 || text[i - 1] === "\n") {
        const tm = /^Traceback \(most recent call last\):/.exec(text.slice(i));
        if (tm) {
          tokens.push([i, i + tm[0].length, "tok-kw-ctrl"]);
          i += tm[0].length;
          continue;
        }
        const em = /^[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception):/.exec(text.slice(i));
        if (em) {
          tokens.push([i, i + em[0].length, "tok-conflict"]);
          i += em[0].length;
          continue;
        }
      }
      if (ch === '"') {
        const end = scanPythonStringEnd(text, i, '"');
        tokens.push([i, end, "tok-str"]);
        i = end;
        continue;
      }
      const lm = /^line \d+/.exec(text.slice(i));
      if (lm) {
        tokens.push([i, i + lm[0].length, "tok-num"]);
        i += lm[0].length;
        continue;
      }
      i++;
    }
    return tokens;
  }

  const JS_TS_KEYWORDS = new Set([
    "import", "from", "export", "default", "const", "let", "var", "function",
    "async", "await", "return", "if", "else", "for", "while", "try", "catch",
    "finally", "throw", "new", "typeof", "instanceof", "in", "of", "switch",
    "case", "break", "continue", "interface", "type", "enum", "implements",
    "extends", "class", "true", "false", "null", "undefined", "void"
  ]);

  const SQL_KEYWORDS = new Set([
    "SELECT", "FROM", "WHERE", "JOIN", "INNER", "LEFT", "RIGHT", "ON", "GROUP",
    "BY", "HAVING", "ORDER", "ASC", "DESC", "LIMIT", "OFFSET", "INSERT", "INTO",
    "VALUES", "UPDATE", "SET", "DELETE", "CREATE", "TABLE", "SCHEMA", "INDEX",
    "DROP", "ALTER", "IF", "NOT", "EXISTS", "PRIMARY", "KEY", "FOREIGN",
    "REFERENCES", "CHECK", "DEFAULT", "NULL", "AND", "OR", "IN", "IS", "AS",
    "RETURNING", "BEGIN", "COMMIT", "ROLLBACK", "TRANSACTION", "FOR", "CASCADE",
    "COUNT", "SUM", "AVG", "MIN", "MAX", "COALESCE", "NOW", "TRUE", "FALSE"
  ]);

  function tokenizeJsTs(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if (ch === "/" && text[i + 1] === "/") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === "/" && text[i + 1] === "*") {
        const closeIdx = text.indexOf("*/", i + 2);
        const end = closeIdx === -1 ? n : closeIdx + 2;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === '"' || ch === "'" || ch === "`") {
        let j = i + 1;
        while (j < n) {
          if (text[j] === "\\") {
            j += 2;
            continue;
          }
          if (ch !== "`" && text[j] === "\n") break;
          if (text[j] === ch) {
            j++;
            break;
          }
          j++;
        }
        tokens.push([i, j, "tok-str"]);
        i = j;
        continue;
      }
      const prevChar = i > 0 ? text[i - 1] : "";
      if (/[0-9]/.test(ch) && !/[A-Za-z0-9_$]/.test(prevChar)) {
        const nm = /^\d[\d_]*(?:\.[\d_]+)?/.exec(text.slice(i));
        if (nm) {
          tokens.push([i, i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          continue;
        }
      }
      if (/[A-Za-z_$]/.test(ch)) {
        const im = /^[A-Za-z_$][A-Za-z0-9_$]*/.exec(text.slice(i));
        if (im) {
          const word = im[0];
          const end = i + word.length;
          let look = end;
          while (look < n && (text[look] === " " || text[look] === "\t")) look++;
          const nextCh = look < n ? text[look] : "";
          let cls = "tok-var";
          if (JS_TS_KEYWORDS.has(word)) {
            cls = /^(?:if|else|for|while|try|catch|finally|return|throw|await|async|switch|case|break|continue)$/.test(word)
              ? "tok-kw-ctrl"
              : "tok-kw";
          } else if (/^[A-Z][A-Za-z0-9_]*$/.test(word)) {
            cls = "tok-type";
          } else if (nextCh === "(") {
            cls = "tok-fn";
          }
          tokens.push([i, end, cls]);
          i = end;
          continue;
        }
      }
      i++;
    }
    return tokens;
  }

  function tokenizeSql(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if (ch === "-" && text[i + 1] === "-") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === "/" && text[i + 1] === "*") {
        const closeIdx = text.indexOf("*/", i + 2);
        const end = closeIdx === -1 ? n : closeIdx + 2;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === "'") {
        let j = i + 1;
        while (j < n) {
          if (text[j] === "'" && text[j + 1] === "'") {
            j += 2;
            continue;
          }
          if (text[j] === "'") {
            j++;
            break;
          }
          j++;
        }
        tokens.push([i, j, "tok-str"]);
        i = j;
        continue;
      }
      const prevChar = i > 0 ? text[i - 1] : "";
      if (/[0-9]/.test(ch) && !/[A-Za-z0-9_]/.test(prevChar)) {
        const nm = /^\d+(?:\.\d+)?/.exec(text.slice(i));
        if (nm) {
          tokens.push([i, i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          continue;
        }
      }
      if (/[A-Za-z_]/.test(ch)) {
        const im = /^[A-Za-z_][A-Za-z0-9_]*/.exec(text.slice(i));
        if (im) {
          const word = im[0];
          if (SQL_KEYWORDS.has(word.toUpperCase())) {
            tokens.push([i, i + word.length, "tok-kw"]);
          }
          i += word.length;
          continue;
        }
      }
      i++;
    }
    return tokens;
  }

  function buildCodeHlOpenTag(hlTuple) {
    const tip = hlTuple[2] || "";
    const groupId = hlTuple[3] || "";
    const title = hlTuple[4] || "";
    let attrs = tip ? ' class="code-hl code-hl-interactive"' : ' class="code-hl"';
    if (groupId) {
      attrs += ` data-hl-group="${escapeHtmlAttr(groupId)}"`;
    }
    if (tip) {
      attrs += ` data-tip="${escapeHtmlAttr(tip)}" tabindex="0" role="button" aria-haspopup="dialog"`;
    }
    if (title) {
      attrs += ` data-tip-title="${escapeHtmlAttr(title)}"`;
    }
    return `<span${attrs}>`;
  }

  function renderTokensWithHighlights(text, tokens, hlRanges) {
    const ptsSet = new Set([0, text.length]);
    for (let i = 0; i < tokens.length; i++) {
      ptsSet.add(tokens[i][0]);
      ptsSet.add(tokens[i][1]);
    }
    for (let i = 0; i < hlRanges.length; i++) {
      ptsSet.add(hlRanges[i][0]);
      ptsSet.add(hlRanges[i][1]);
    }
    const pts = Array.from(ptsSet).sort((a, b) => a - b);

    let htmlOut = "";
    let openHlIdx = -1;
    let tokIdx = 0;
    let hlIdx = 0;

    for (let p = 0; p < pts.length - 1; p++) {
      const a = pts[p];
      const b = pts[p + 1];
      if (a >= b) continue;

      while (hlIdx < hlRanges.length && hlRanges[hlIdx][1] <= a) hlIdx++;
      const activeIdx = hlIdx < hlRanges.length && hlRanges[hlIdx][0] <= a && b <= hlRanges[hlIdx][1] ? hlIdx : -1;

      if (openHlIdx !== activeIdx) {
        if (openHlIdx !== -1) {
          htmlOut += "</span>";
        }
        if (activeIdx !== -1) {
          htmlOut += buildCodeHlOpenTag(hlRanges[activeIdx]);
        }
        openHlIdx = activeIdx;
      }

      while (tokIdx < tokens.length && tokens[tokIdx][1] <= a) tokIdx++;
      const tokCls =
        tokIdx < tokens.length && tokens[tokIdx][0] <= a && b <= tokens[tokIdx][1]
          ? tokens[tokIdx][2]
          : null;

      const escaped = escapeHtmlText(text.slice(a, b));
      if (tokCls) {
        htmlOut += `<span class="${tokCls}">${escaped}</span>`;
      } else {
        htmlOut += escaped;
      }
    }

    if (openHlIdx !== -1) {
      htmlOut += "</span>";
    }
    return htmlOut;
  }

  function detectCodeMode(pre, text) {
    if (pre.classList.contains("nb-output-pre") || pre.closest(".nb-output")) {
      return null;
    }
    const header = pre.previousElementSibling;
    if (header && header.classList.contains("code-block-header")) {
      const label = (header.textContent || "").toLowerCase();
      if (
        label.includes("shell") ||
        label.includes("bash") ||
        label.includes("terminal") ||
        label.includes("powershell") ||
        label.includes("dockerfile")
      ) {
        return "shell";
      }
      if (label.includes("json") && !label.includes("bash")) {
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

  function normalizePlainCodeHighlights(codeEl) {
    let seq = 0;
    const spans = Array.from(codeEl.querySelectorAll("span.code-hl"));
    for (let i = 0; i < spans.length; i++) {
      const el = spans[i];
      const tip = (el.getAttribute("data-tip") || "").trim();
      const prev = i > 0 ? spans[i - 1] : null;
      let groupId = (el.getAttribute("data-hl-group") || "").trim();
      if (!groupId && prev) {
        const prevTip = (prev.getAttribute("data-tip") || "").trim();
        let between = "";
        let curNode = prev.nextSibling;
        while (curNode && curNode !== el) {
          between += curNode.textContent || "";
          curNode = curNode.nextSibling;
        }
        if (/^[ \t]*\r?\n[ \t]*$/.test(between) && ((tip && tip === prevTip) || (!tip && prevTip))) {
          groupId = prev.getAttribute("data-hl-group") || "";
          if (!tip && prevTip) {
            el.setAttribute("data-tip", prevTip);
          }
        }
      }
      if (!groupId) {
        seq += 1;
        groupId = "hlg-plain-" + seq;
      }
      el.setAttribute("data-hl-group", groupId);
      if ((el.getAttribute("data-tip") || "").trim()) {
        el.classList.add("code-hl-interactive");
        el.setAttribute("tabindex", "0");
        el.setAttribute("role", "button");
        el.setAttribute("aria-haspopup", "dialog");
      }
    }
  }

  function applyVsCodeSyntaxHighlighting() {
    document.querySelectorAll("pre > code").forEach((codeEl) => {
      if (codeEl.dataset.vscodeHighlighted === "1") return;
      const pre = codeEl.parentElement;
      if (!pre) return;
      const { fullText, hlRanges } = extractTextAndHighlights(codeEl);
      if (!fullText) return;

      const mode = detectCodeMode(pre, fullText);
      if (!mode) {
        normalizePlainCodeHighlights(codeEl);
        return;
      }

      let tokens = [];
      if (mode === "python") {
        tokens = tokenizePython(fullText, 0);
      } else if (mode === "shell") {
        tokens = tokenizeShell(fullText);
      } else if (mode === "json") {
        tokens = tokenizeJson(fullText);
      } else if (mode === "jsts") {
        tokens = tokenizeJsTs(fullText);
      } else if (mode === "sql") {
        tokens = tokenizeSql(fullText);
      } else if (mode === "traceback") {
        tokens = tokenizeTraceback(fullText);
      }

      const rendered = renderTokensWithHighlights(fullText, tokens, hlRanges);
      const probe = document.createElement("code");
      probe.innerHTML = rendered;
      if (probe.textContent === fullText) {
        codeEl.innerHTML = rendered;
        codeEl.dataset.vscodeHighlighted = "1";
      } else {
        normalizePlainCodeHighlights(codeEl);
      }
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
      return new Set(JSON.parse(localStorage.getItem("hk_toss_done_v2") || "[]"));
    } catch (_) {
      return new Set();
    }
  }

  function saveCompletedSet(set) {
    try {
      localStorage.setItem("hk_toss_done_v2", JSON.stringify(Array.from(set)));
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
      let isPlaying = !prefersReduced;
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
        (/^\/(pre-mid|post-mid|appendix)\/.+\.html$/.test(currentPath)) &&
        !currentPath.endsWith("/reading-guide.html");
      const topSlideHref = isSlideMappedPage
        ? resolveRelativeHref(currentPath, "/slides" + currentPath)
        : resolveRelativeHref(currentPath, "/slides/index.html");
      topbar.innerHTML = `
        <div style="display:flex;align-items:center;gap:10px;">
          <button class="btn-ghost menu-toggle" id="sidebar-toggle" type="button" aria-label="목차 열기">☰ 목차</button>
          <a class="topbar-brand" href="${homeHref}">
            <span class="brand-badge">한경 × 토스뱅크</span>
            <span>LLM 개발자·엔지니어 웹 교재 (본선·미니PJT 200p + 심화 부록 15p · 총 215페이지)</span>
          </a>
        </div>
        <div class="topbar-actions">
          <a class="btn-ghost" href="${topSlideHref}" title="${isSlideMappedPage ? "현재 강의의 16:9 발표용 웹 슬라이드 열기" : "전 단원 강의 슬라이드 포털 열기"}">🎬 슬라이드</a>
          <a class="btn-ghost" href="${homeHref}#source-download" title="전체 주피터 노트북·앱·데이터셋 ZIP 다운로드">📦 실습코드</a>
          <button class="btn-ghost" id="highlight-focus-btn" type="button" title="형광펜 하이라이트 문장만 집중해서 봅니다">🖍️ 하이라이트 집중</button>
          <button class="btn-ghost" id="theme-toggle-btn" type="button">${savedTheme === "dark" ? "☀️ 라이트" : "🌙 다크"}</button>
        </div>
      `;
    }

    const sidebar = document.getElementById("course-sidebar");
    const flatItems = [];
    COURSE_NAV.forEach((g) => g.items.forEach((it) => flatItems.push(it)));

    if (sidebar) {
      const groupsHtml = COURSE_NAV.map((group, gIdx) => {
        const hasCurrent = group.items.some((it) => it.path === currentPath);
        const shouldOpen =
          hasCurrent ||
          (!group.isAppendix &&
            (gIdx === 0 ||
              currentPath === "/index.html" ||
              currentPath === "/pre-mid/reading-guide.html" ||
              currentPath === "/post-mid/reading-guide.html"));
        const links = group.items
          .map((item) => {
            const href = resolveRelativeHref(currentPath, item.path);
            const isActive = item.path === currentPath ? "active" : "";
            const isDone = completed.has(item.path) ? '<span class="done-dot">✓</span>' : "";
            return `<li data-title="${item.title.toLowerCase()}"><a href="${href}" class="${isActive}">${item.title}${isDone}</a></li>`;
          })
          .join("");
        return `
          <details class="sidebar-group" ${shouldOpen ? "open" : ""}>
            <summary class="sidebar-group-title">${group.group}</summary>
            <ul class="sidebar-nav">${links}</ul>
          </details>
        `;
      }).join("");

      sidebar.innerHTML = `
        <div class="sidebar-search-wrap">
          <input type="search" class="sidebar-search" id="sidebar-search-input" placeholder="🔍 강의 검색 (예: 변수, 위젯, 청킹...)" aria-label="강의 검색" />
        </div>
        <div id="sidebar-groups-container">${groupsHtml}</div>
      `;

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
    if (footer) {
      const idx = flatItems.findIndex((it) => it.path === currentPath);
      const prev = idx > 0 ? flatItems[idx - 1] : null;
      const next = idx >= 0 && idx < flatItems.length - 1 ? flatItems[idx + 1] : null;
      const isDone = completed.has(currentPath);

      const completeQuestion = currentPath.includes("/unit-12/")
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
              ? `<a class="next" href="${resolveRelativeHref(currentPath, next.path)}"><span class="pager-label">다음 강의 →</span><span class="pager-title">${next.title}</span></a>`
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
    applyVsCodeSyntaxHighlighting();
    initCodeHighlightPopovers();
    initDiagramLightbox();
    initWorkflowSimulators();

    // 각 강의·단원 개요 상단(.lesson-meta)에 1:1 강의 슬라이드 바로가기 배지 자동 주입
    if (
      /^\/(pre-mid|post-mid|appendix)\/.+\.html$/.test(currentPath) &&
      !currentPath.endsWith("/reading-guide.html")
    ) {
      const metaEl = document.querySelector(".lesson-meta");
      if (metaEl && !metaEl.querySelector(".badge-slide-link")) {
        const slideLink = document.createElement("a");
        slideLink.className = "badge badge-slide-link";
        slideLink.href = resolveRelativeHref(currentPath, "/slides" + currentPath);
        slideLink.textContent = "🎬 강의 슬라이드 열기";
        slideLink.title = "이 강의의 16:9 SVG 애니메이션·핵심 코드·#TODO 실습 전환 웹 슬라이드 열기";
        metaEl.appendChild(slideLink);
      }
    }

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
