# 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 — 전반부(1~42일) 교재 집필 계획서

## 1. 레퍼런스(`@reference/`) 진단 요약

### 1.1 강사용 교재 vs 학생용 교재 구분 결과
작년 강의 자료를 전수 대조한 결과, 강사용 원본과 학생용 빈칸/실습본이 다음과 같이 혼재되어 있음을 확인했습니다. **본 웹 교재와 노트북은 반드시 아래 '강사용 교재'를 기준으로 재설계**합니다.

| 레퍼런스 경로 | 강사용 교재 (기준 원본) | 학생용 교재 (배제 대상) | 코드·설명 수준 특징 |
|---|---|---|---|
| `01_LLM_Agent_패턴/` | 루트 `01_test_openai.ipynb` ~ `06_optimizer.ipynb` 및 `미니실습/솔루션/` | `미니실습/문제/` | 일상 비유(카카오톡, 병원 접수처, 여러 번역가, 팀장-팀원, 초안-퇴고)가 매우 훌륭함. 단, 구형 `chat.completions` 위주이므로 커리큘럼 기준 `Responses API`로 현대화 필요. |
| `02_LangChain_v0/` | **`강의교재/01_Basics` ~ `08_Evaluation`** (실행 결과 포함, `07_LangSmith` 11개·`08_Evaluation` 8개는 강사용에만 존재) | 루트 `01_Basics` ~ `06_RAG` (출력 제거 및 일부 빈칸), `실습/` | 친근한 `~해요` 체와 단계별 설명이 우수함. 단, 레거시 `ConversationBufferMemory` 14종 등 불필요한 백과사전식 나열은 과감히 덜어내야 함. |
| `03_LangChain_v1/` | **`01_LangGraph/강의자료/`**, **`02_Agent/강의자료/`** (완성 코드 + 실행 출력 + `08_RAG/utils/` 평가·청킹 유틸 포함) | 루트 `01_LangGraph/01~04`, `02_Agent/05~09` (`# TODO: 수업 시간에 직접 작성하세요` 빈칸 다수) | `StateGraph`, `MemorySaver`/`InMemorySaver`, CRAG(`GradeDocuments` → `Rewrite` → `Generate`) 구조가 체계적임. |
| `Streamlit/` | `01_text_element.py` ~ `chatbot/chatbot_sample.py` | - | `st.session_state`, `@st.cache_resource`, `st.chat_message`, 스트리밍 패턴 포함. |

### 1.2 작년 교재의 핵심 문제점(중복 학습)과 해결 원칙
작년 과정에서는 **① 기본 모델 호출·메시지·구조화 출력(3회 중복)**, **② 라우팅·병렬화(SDK / LCEL / LangGraph 3회 중복)**, **③ 메모리(v0 14개 노트북 / LangGraph Checkpointer / v1 Memory 3회 중복)**, **④ RAG 기초(v0 RAG에서 배우고 v1 Graph-RAG에서 PDF 로딩·청킹부터 재설명)** 문제가 있었습니다.

이를 해결하기 위해 **단원 간 단방향 누적 구조(Zero-Duplication Progression)**를 엄격히 적용합니다.
1. **Unit 01 (Python & Git)**: LLM 멀티턴·상태 관리에서 사고가 나는 파이썬 참조·가변 상태(과정 A 필수 / 과정 B 경험자 선택 심화)와 협업용 Git 기초·브랜치·PR(`git worktree` 미리보기 포함)을 집중 학습합니다.
2. **Unit 02 (LLM 원리 & OpenAI SDK)**: 토큰·트랜스포머 기초와 `Responses API`, 프롬프트 설계, 구조화 출력, 멀티턴, 첫 Streamlit 챗봇을 여기서 **한 번에 끝냅니다**. 이후 단원에서 기본 API 호출법을 다시 기초부터 설명하지 않습니다.
3. **Unit 03 (LangChain LCEL & 직선형·멀티모달 RAG)**: 레거시 Memory나 LCEL 분기(`RunnableBranch`)를 가르치지 않고, **기본 직선형 RAG(PDF 로딩·한국어 표 보존 파싱·청킹 → 임베딩·Chroma/FAISS → 출처 인용·보류, `01~12강`)를 먼저 완주한 뒤, `Recall@K`/`MRR@K` 평가(`13강`) → `BM25 + Vector` 하이브리드 검색(`RRF`, `13b강`) → `Contextual Retrieval` 문맥 부착 청킹(`13c강`) → FlashRank Reranking(`14강`) → 멀티모달 Vision PDF 표·차트 RAG(`14b강`) → 캐시·챗봇(`15~16강`)** 순서로 선수지식 역전 없이 완성합니다.
4. **Unit 04 (OpenAI SDK 워크플로 5패턴)**: 프레임워크 없이 순수 Python + OpenAI SDK로 **체이닝·라우팅·비동기 병렬화·오케스트레이터-워커·평가자-최적화** 제어 흐름과 중간 결과 디버깅을 익힙니다.
5. **Unit 05 (LangGraph & 검색 교정 RAG)**: PDF 로딩·임베딩을 다시 설명하지 않고 **Unit 03에서 만든 Chroma 색인을 그대로 불러와** 노드에 연결합니다. LCEL로는 표현하기 어려운 **상태(State)·조건부 순환(Loop)·`InMemorySaver`와 `thread_id` 단일 스레드 상태 스냅샷/시간 여행(`get_state_history`) 기초·근거 판정 후 재검색/보류**에만 집중합니다. (도구 자율 선택 `ToolNode`/`create_agent`와 스레드 내 토큰 압축·장기 기억 `Store`는 후반부 `Unit 07 · 53~65일`, 비동기 PostgreSQL 데이터 계층은 `Unit 08 · 66~68일`, DB 영속화 `PostgresSaver`는 `Unit 09 · 69~73일` 범위이므로 전반부에 섞지 않습니다.)
6. **Unit 06 (LangSmith RAG LLMOps)**: Unit 03(LCEL RAG)과 Unit 05(LangGraph RAG)를 같은 질문셋(`data/eval/rag_golden_dataset.json`) 위에서 비교·추적·통제 실험하고 회귀 테스트를 등록하며 중간 프로젝트의 평가 기준선을 완성합니다.

### 1.3 전체 120일(960시간) 설계 철학: 전반부(프롬프트·RAG·상태 그래프) → 후반부(컨텍스트 엔지니어링 4대 축)
- **전반부(1~52일 · 일반 수업 336시간 + 중간 프로젝트 80시간)**: 단일·다중 호출의 지시문을 다듬는 **프롬프트 엔지니어링**, 한국어 기업 문서의 표 구조 보존 파싱과 `BM25 + Vector(RRF)` 하이브리드 검색·`Contextual Retrieval`(`13c`)·리랭킹·멀티모달 Vision 표/차트 RAG(`14b`)를 결합한 **근거 중심 RAG**, 개발자가 고정한 제어 흐름인 **5대 워크플로 패턴과 LangGraph 상태 그래프(`StateGraph`)**, 그리고 **LangSmith 기반 평가 기준선**을 완성합니다. 전반부 교재 산출물은 **단원 87편(포털·가이드 포함 89편) 웹 교재(`web/`) · 13종 한국어 SVG 다이어그램(`web/assets/images/`) · 81개 실행 검증 노트북(`notebooks/unit-01~06/`) · 7개 Streamlit 앱(`apps/`)**으로 구성됩니다(후반부 정규 57편·노트북 51개 및 스페셜 `Unit 12` 13편 포함 전 과정 합계: **웹 교재 총 160페이지 · 노트북 132개 · 한국어 SVG 24종 · 실행 앱 10개**).
- **후반부(53~120일 · 일반 수업 264시간 + 최종 프로젝트 248시간 + 특강·현장실습 32시간)**: 중간 프로젝트 검색 함수를 바로 다음 날 도구로 연결해 모델에게 도구 선택권을 부여하되, 한정된 컨텍스트 창에 매 순간 무엇을 적재·압축·연결·격리할지 설계하는 **컨텍스트 엔지니어링(Context Engineering) 4대 축(`Unit 07 · 53~65일`, 104h · 전 노트북 무-DB 즉시 실행)**을 먼저 완성하고, 직후 **PostgreSQL·트랜잭션과 비동기 Python 데이터 계층(`Unit 08 · 66~68일`, 24h)**을 확립해 다음 날(`69일차`) 영속 풀스택 서비스(`Unit 09`)로 공백 없이 확장합니다:
  1. **축 ① 적시 로딩 (`Skill` · Progressive Disclosure)**: 상시 요약 메타데이터만 노출하고 조건 부합 시 상세 수행 절차(`SKILL.md`)를 온디맨드 로드
  2. **축 ② 수명 주기·압축 (`Memory & Compaction`)**: `trim_messages`·요약 압축과 스레드 간 유지되는 LangGraph `Store` 장기 기억
  3. **축 ③ 표준 연결·노출 제어 (`MCP`)**: MCPServer 도구 연결 및 동적 도구 필터링·Skill 결합을 통한 스키마 비대화 제어
  4. **축 ④ 컨텍스트 격리 & 거버넌스 (`Subagent` · HITL · 보안 가드레일)**: 서브에이전트 컨텍스트 오염 차단, `interrupt`/`Command(resume=...)` 사람 승인, 간접 프롬프트 인젝션·PII 마스킹, `GEV` 검증 패턴
- 이 **컨텍스트 엔지니어링 4대 축**은 서비스 내부 에이전트(`Unit 07 · 53~65일`, 104h)와 비동기 PostgreSQL 데이터 계층(`Unit 08 · 66~68일`, 24h) · 프로덕션 풀스택/배포(`FastAPI`·`pgvector`·`PostgresSaver`/`PostgresStore`·Docker·AWS·CI/CD, `Unit 09~10 · 69~79일`, 88h)뿐 아니라 상위 에이전트 하네스 `deepagents`(`Unit 10B · 80일`, 8h), 프로덕션 LLMOps·`AgentEvals`(`Unit 11 · 81~85일`, 40h), 그리고 3대 개발자 코딩 에이전트 하네스(`AGENTS.md` · `Skill` · `MCP` · `Subagent` · `Hook`, `Unit 12 Special`)까지 완전히 동일한 원리로 관통합니다.

---

## 2. 초보자 맞춤형 집필 원칙 & 도입부 개념 보강 규칙 (필수 준수)

1. **도입부 '개념 먼저 잡기(Concept Primer)' 필수 포함**:
   - 기술 이름만 던지고 바로 코드로 들어가는 것을 절대 금지합니다.
   - 모든 단원 첫 페이지(`index.html`)와 각 레슨 서두에 **"이게 무엇인가요? 왜 필요한가요? 기존 방식의 어떤 한계를 해결하나요?"**를 비유 + 시각 다이어그램(`web/assets/images/*.svg`)으로 먼저 설명합니다.
   - 특히 **LLM·트랜스포머·자기어텐션(Unit 02)**, **Streamlit Rerun 원리(Unit 02)**, **LangChain·LCEL·RAG·표 보존 파싱·임베딩·하이브리드 검색(BM25+RRF)·리랭커(Unit 03)**, **워크플로 vs 에이전트(Unit 04)**, **LangGraph와 상태 기계(Unit 05)**, **LLMOps와 LangSmith(Unit 06)**는 초보자가 고개를 끄덕일 수 있도록 친절하게 풀어 씁니다.
2. **시각적 하이라이트 시스템 적극 활용**:
   - `<mark class="hl-yellow">핵심 개념·정의</mark>`
   - `<mark class="hl-blue">핵심 코드·API 파라미터</mark>`
   - `<mark class="hl-green">실무 베스트 프랙티스·판단 기준</mark>`
   - `<mark class="hl-red">초보자 단골 실수·환각/버그 주의점</mark>`
   - 코드 블록 내 중요 라인 강조(`.code-hl`) 및 **[입력 조건] ↔ [출력 결과]** 나란히 보기(`.io-compare`) 적용
3. **웹 교재와 `.ipynb` 노트북의 역할 분담**:
   - **웹 교재(`.html`)**: 개념 설명, 다이어그램, 핵심 코드 하이라이트, 실행 전후 입출력 비교 표, "노트북에서 이 값을 바꿔 실험해 보세요" 가이드 제공
   - **실습 노트북(`.ipynb`)**: 저장소 루트 `.env` 자동 로드(`load_course_env()`), 처음부터 끝까지 에러 없이 실행 완료된 출력 포함, 마지막에 학생이 직접 조건/파라미터를 바꿔 실행해 보는 `[직접 해보기 실험 셀]` 수록

---

## 3. 공통 실습 시나리오 및 데이터셋(`data/`) 명세

기초 문법·LCEL·워크플로·상태 그래프 입문 구간(`Unit 01~02`, `Unit 03 01~04`, `Unit 04`, `Unit 05 01~07`)은 요리 레시피·여행 회화·북카페 추천·독서 요약·식단 코칭 등 친숙한 일상 다중 시나리오로 구성하고, RAG·검색 교정 그래프·정량 평가(`Unit 03 05~16`, `Unit 05 08~13`, `Unit 06`)부터 후반부 풀스택 고객행복 에이전트(`Unit 07~11`)까지는 **새벽배송·라이프스타일 마켓 ‘프레시마켓(FreshMarket)’** 문서를 공통 사용합니다.
- `data/docs/freshmarket_p100_guide_v1.pdf`: **프레시마켓 프레시패스 P100 이용가이드 (구약관 v1.0, 2025.03)** — 단순 변심 반품 기한 **7일**(밀봉 개봉 시 초기 불량 확인서 필수), 무료 새벽배송 20,000원 이상, 다회용 알루미늄 보냉백 미지원, 반복 머리글 포함, 사양 비교표, 2쪽 하단 100% 신선도 보장 무상 반품·교환 본문 + **3쪽 상단 6시간 이상 상온 방치 해동·밀봉 개봉 예외 조항**(쪽 경계 청킹 및 표 보존 파싱 실습용).
- `data/docs/freshmarket_p100_guide_v2.pdf`: **프레시마켓 프레시패스 P100 이용가이드 (개정약관 v2.0, 2026.09)** — 반품 기한 **14일**로 연장(외포장 박스 개봉 미사용 가능), 무료 새벽배송 15,000원으로 완화, 에코백 v2.4 규격 다회용 알루미늄 보냉백 자동 회수 도입, 동일한 쪽 경계 해동·밀봉 개봉 예외 조항 유지(구약관 vs 개정약관 인용 및 문서번호·규격 하이브리드 검색 실습용).
- `data/docs/freshmarket_b200_guide_v2.pdf`: **프레시마켓 일반택배 베이직 B200 이용가이드 (일반택배 v2.0, 2026.09)** — 주간 일반택배 등급으로 새벽배송·다회용 알루미늄 보냉백 미지원, 무료 배송 30,000원 이상, 일반 생활용품 품질보증 6개월·소모성 주방용품 3개월(P형 질문에 B형 가이드가 검색되어 오답을 내는 실패 추적·근거 판정 실습용).
- `data/docs/freshmarket_p100_fee_and_chart_v2.pdf`: **프레시마켓 회수·재포장 수수료 단가표 및 CS 접수 통계 (개정약관 v2.0, 2026.09)** — 제4조의2 2단 병합 헤더 유상 회수·재포장 단가표(냉장·냉동 밀키트 해동 회수·폐기 일반 합계 9,000원 / P100 특례가 6,000원) + 2026년 하반기 CS 클레임 사유별 비중 RGB PNG 막대 차트(상온 방치 해동 64%, 포장 박스 눌림 21%, 공동현관 출입 지연 10%, 배송지 오기재 5% — 14b강 멀티모달 Vision RAG 실습용).
- `data/docs/spri_ai_brief_2023_12.pdf`: 레퍼런스의 SPRI AI Brief 실제 보고서 PDF (청킹 비교 및 Streamlit 문서 전환 실습용).
- `data/eval/rag_golden_dataset.json`: 개발용(`dev` 8문항) + 최종 확인용(`holdout` 4문항) 평가셋 (질문, 대상 등급 `P100`/`B200`, 적용 판본 `v1.0`/`v2.0`, 정답 쪽수, 필수 키워드, 답변 보류 여부 `should_abstain` 포함).

---

## 4. 단원별 파일 매핑 및 오케스트레이션 분담표 (Gemini 집필 통일 + Codex·Gemini 합동 검수)

문체·설명 깊이·하이라이트 톤의 일관성을 위해 **전 단원(Unit 01~06) 본문 및 노트북 초안 집필은 모두 Gemini(`antigravity`)가 전담**하고, **Codex(`codex`)는 시각 다이어그램 제작 및 전 단원 정밀 검수(코드·커리큘럼 정합성·도입부 개념 설명·하이라이트·재현성 QA)**를 맡아 Gemini와 함께 교차 보완합니다.

| 담당 워커 | 에이전트 | 역할 및 산출물 경로 |
|---|---|---|
| **Coordinator** | Gemini | 공통 환경(`pyproject.toml`), 실습 PDF·평가셋(`data/`), 웹 프레임(`vercel.json`, `style.css`, `app.js`, 홈·가이드) |
| **Worker-Diagrams** | `codex` | `web/assets/images/*.svg` (전 단원 핵심 개념 다이어그램 제작) |
| **Worker-Unit01~06** | `antigravity` (Gemini) | Unit 01~06 전체 웹 교재(`web/pre-mid/unit-01~06/*.html`, 단원 87편 · 포털/가이드 포함 89페이지), 실행 노트북(`notebooks/unit-01~06/*.ipynb`, 총 81개), Streamlit 앱(`apps/unit-02~05/*.py`, 총 7개) 일관된 톤으로 집필 |
| **Reviewer-Part1** | `codex` | Unit 01~03 코드·노트북 재실행 검증, 도입부 개념 해설·초보자 눈높이·하이라이트 누락·중복 여부 정밀 검수 리포트(`docs/reviews/review-part1.md`) 작성 |
| **Reviewer-Part2** | `codex` | Unit 04~06 코드·노트북 재실행 검증, LangGraph·LangSmith 도입 해설·커리큘럼 정합성·링크/렌더링 정밀 검수 리포트(`docs/reviews/review-part2.md`) 작성 |
| **Refiner-Final** | `antigravity` (Gemini) + `codex` | Codex 검수 지적사항 전량 반영·보강 및 최종 통합 검증 |
