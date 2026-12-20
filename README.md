# 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 (전·후반부 통합 교재 및 실습 저장소)

- **개강 오리엔테이션**　[24주 학습 로드맵](web/roadmap.html) · [학생용 PDF](web/roadmap.pdf) · [강사용 진행 원고](https://hankyung-tossbank-llm-textbook.vercel.app/roadmap.html?guide) · 수업일 5일을 한 주로 환산한 별도 40장입니다. Python 기초부터 문서 검색, 에이전트 개발, 서비스 배포까지 주차별 학습 내용과 실습을 설명합니다. 강사용 원고에서 주차를 고르면 심화 문답과 교재 링크가 나옵니다. 심화 문답을 제외하고 질문 2분 30초를 포함한 진행 시간은 23분 37초입니다. 방향키로 이동하고 `F`로 전체화면을 엽니다. 12장에서 `R`로 해설을 공개합니다. `N`은 같은 화면에 노트를 표시하므로 진행 원고는 별도 기기에서 열어 두면 편합니다.
- **Git 실습**　[12강 로컬 Git](web/pre-mid/unit-01/12-git-basics-branch.html#cli-lab) → [13강 GitHub CLI와 웹](web/pre-mid/unit-01/13-github-pr-conflict-repro.html#cli-lab). ZIP에서는 전반부 또는 전체 묶음의 `notebooks-student/unit-01`에서 12·13강 노트북 끝의 터미널 실습을 엽니다. 연습 폴더를 13강까지 보관하세요. 계정이 없으면 노트북의 임시 원격에서 연습할 수 있습니다.
- **라이브 웹 교재 (Vercel 프로덕션 · 총 220페이지: 본선·미니 프로젝트·개념지도 199p + 부록 A·C 21p)**: [https://hankyung-tossbank-llm-textbook.vercel.app/](https://hankyung-tossbank-llm-textbook.vercel.app/)
- **16:9 인터랙티브 강의 슬라이드 포털 (`web/slides/index.html` · 전 구간 216개 덱 · 2,363장 · SVG 애니메이션 실시간 재생 & `# TODO` 타이머 & 발표자 노트)**: [https://hankyung-tossbank-llm-textbook.vercel.app/slides/index.html](https://hankyung-tossbank-llm-textbook.vercel.app/slides/index.html)
- **전 과정 개념 의존성 지도 (`web/concept-map.html` · 핵심 개념 선수/후속 경로 탐색 · 레슨/슬라이드/미니 프로젝트 바로가기)**: [https://hankyung-tossbank-llm-textbook.vercel.app/concept-map.html](https://hankyung-tossbank-llm-textbook.vercel.app/concept-map.html)
- **전반부 개정 목차 · 학습 가이드 (`1~42일 · Unit 01~06`)**: [https://hankyung-tossbank-llm-textbook.vercel.app/pre-mid/reading-guide.html](https://hankyung-tossbank-llm-textbook.vercel.app/pre-mid/reading-guide.html)
- **후반부 개정 목차 · 학습 가이드 (`53~85일 · Unit 07~11 + Unit 12 Special`)**: [https://hankyung-tossbank-llm-textbook.vercel.app/post-mid/reading-guide.html](https://hankyung-tossbank-llm-textbook.vercel.app/post-mid/reading-guide.html)
- **스페셜 단원 · 3대 에이전트 실전 바이브 코딩 & DayPilot 풀스택 (`Unit 12 · 13강`)**: [https://hankyung-tossbank-llm-textbook.vercel.app/post-mid/unit-12/index.html](https://hankyung-tossbank-llm-textbook.vercel.app/post-mid/unit-12/index.html)
- **선택 심화 부록 · 프로덕션 · 금융 규제 · 보안 · 3단계 GraphRAG(인메모리 → PostgreSQL → Neo4j) · 취업 완결 핸드북 (`Appendix · 15p · 격리 appendix/ uv 워크스페이스`)**: `web/appendix/index.html` (`appendix/` 독립 실행: 완성본 노트북 14개 · 학생용 TODO 노트북 14개 · 실행 앱 2개 추가 수록)

전반부 일반 수업(`1~42일 · 336시간`, `Unit 01~06`), 후반부 일반 수업(`53~85일 · 264시간`, `Unit 07~11` · `80일차 Unit 10B deepagents` 포함 전 구간 완결), 주간 마일스톤 미니 프로젝트(`MP-01 ~ MP-14` · 14편), 그리고 중간·최종 프로젝트 킥오프 브리지 스페셜 단원(`Unit 12 · 43일차 기초 + 86~87일차 심화 워크숍`)을 아우르는 **초보자 맞춤형 인터랙티브 웹 교재(`web/`, 총 220페이지: 본선·미니 프로젝트·개념지도 199p + 부록 A·C 21p, 백지 훈련과 도전 실습 수록)**, **완성본 Jupyter Notebook(`notebooks/`, 본선 171개 + 부록 C 5개 + `appendix/notebooks/`, 14개 = 총 190개)**, **수업 직접 타이핑용 학생용 `# TODO` Notebook(`notebooks-student/`, 본선 171개 + 부록 C 5개 + `appendix/notebooks-student/`, 14개 = 총 190개 · `# TODO` 1,300개 · 총 380개)**, **슬라이드 연계용 한국어 애니메이션·개념 SVG 다이어그램 326종(`web/assets/images/`)** 및 **풀스택/실행형 애플리케이션·스타터 앱(`apps/` 28개 + `apps-student/mini-projects/` 학생용 스타터 4개)** 통합 저장소입니다.

## 주요 특징

1. **중복 없는 전·후반부 단방향 누적 설계 + 프로젝트 브리지 스페셜 단원(`Unit 12`)**:
   - **전반부(`Unit 01~06`)**: 친숙한 일상 다중 시나리오 기초(Python/Git → OpenAI `Responses API` · Streamlit 입문)에서 출발해, 새벽배송·라이프스타일 마켓 **`프레시마켓(FreshMarket)`** 도메인 위에서 LangChain LCEL 직선형·멀티모달 RAG(한국어 표 마크다운 보존 파싱 · `BM25 + Vector` 하이브리드 검색(`RRF`) · `Contextual Retrieval`(`13c`) · FlashRank 리랭킹 · Vision 표/차트 RAG(`14b`) 포함) → OpenAI SDK 5대 워크플로 패턴 → LangGraph 검색 교정 RAG(`StateGraph` · 단일 스레드 체크포인트 기초) → LangSmith RAG LLMOps까지 단계적으로 완성합니다.
   - **후반부(`Unit 07~11`)**: 전반부의 프레시마켓(`FreshMarket`) 이용가이드·약관 RAG 자산을 그대로 계승한 **`프레시마켓 × TossPay 고객행복 에이전트 서비스`** 도메인 위에서, 컨텍스트 엔지니어링 4대 축·거버넌스 에이전트(`Unit 07, 53~65일` · 전 노트북 무-DB 인메모리 즉시 실행) → Docker PostgreSQL·트랜잭션·비동기 풀(`Unit 08, 66~68일`) → `pgvector` 이관 검증 및 `AsyncPostgresSaver`·`AsyncPostgresStore`·원자적 승인 트랜잭션 기반 FastAPI·실시간 SSE 스트리밍/승인(HITL) 웹 UI 풀스택 통합(`Unit 09, 69~73일`) → Docker Compose·AWS EC2·GitHub Actions CI/CD 배포 자동화(`Unit 10, 74~79일`) → `Deep Agents` 하네스(`Unit 10B, 80일`) → 프로덕션 LLMOps·`AgentEvals` 배포 차단 게이트(`Unit 11, 81~85일`)로 직결합니다.
   - **스페셜 단원(`Unit 12 · 실전 바이브 코딩 & 에이전틱 공학`)**: `43일차` 중간 프로젝트와 `86~87일차` 최종 프로젝트 킥오프에 맞춰 **`🟣 Claude Code` · `🟢 OpenAI Codex` · `🔵 Google Antigravity` 전역 동기화 3탭**으로 벤더 중립 SSOT(`AGENTS.md` · `specs/` EARS SDD · 5계층 실용 DDD · 변조 방지 에이전틱 TDD · 4대 하네스 `Skills/MCPServer/Hooks/Subagents`)와 **`DayPilot` 풀스택 앱(`apps/daypilot/`: PostgreSQL 16 + FastAPI + LangChain v1 `create_agent` + React 19/TS/Tailwind)**을 완주합니다.
2. **초보자를 위한 '개념 먼저 잡기(Concept Primer)' & 한국어 SVG 다이어그램 326종**: 토큰·자기어텐션, Streamlit Rerun, 하이브리드 검색(`BM25+RRF`), 상태 그래프부터 컨텍스트 엔지니어링 4대 축(`Skill` · `Compaction & Store` · `MCP` · `Subagent`), HITL 체크포인트 복원, TypeSafe `Jev`(System 1) 의사결정 모델 라우팅·위험 판정, PostgreSQL 트랜잭션·비동기 커넥션 풀, SSE 풀스택 시퀀스, `Deep Agents` 하네스, `AgentEvals`, 그리고 3대 코딩 에이전트 SSOT 바인딩 및 `DayPilot` 결정론적 검증 루프까지 326종의 한국어 SVG 다이어그램과 전 과정 개념 의존성 지도(`web/concept-map.html`)로 먼저 설명합니다.
3. **웹 교재 형광펜 하이라이트 · 전역 에이전트 3탭 동기화 · 실제 실행 결과 내장**:
   - 4색 형광펜 하이라이트(핵심 개념·API 파라미터·실무 판단 기준·초보자 단골 실수) 및 상단 **🖍️ 하이라이트 집중 모드** 제공
   - 시선 고정 스크롤 보정과 `localStorage` 영속화가 적용된 **전역 동기화 3탭(`.agent-tabs`)** 및 **📥 입력 조건 ↔ 📤 실제 출력 결과** 비교 카드 내장

## 전체 과정(120일 · 960시간) 편성 및 교재 산출물 요약

| 구간 | 편성 및 시수 | 핵심 패러다임 및 실무 엔지니어링 흐름 | 교재 산출물 규모 |
|---|---|---|---|
| **전반부** (`1~52일`) | 일반 수업 `336h`(`1~42일`) + 중간 프로젝트 `80h`(`43~52일`, `43일차` Unit 12 기초 연계) | **프롬프트 · 한국형(HWP/Kiwi) 멀티모달/문맥 부착 하이브리드 RAG · 고정 제어 흐름 · 상태 그래프 · RAGAS 평가**: 단일/추론(`gpt-6-luna`) 지시문·스트리밍·`web_search`, HWP/HWPX/웹 로더(`05b`)·`Kiwi + BM25 + Vector(RRF)`(`13b-2`)·`Parent-Child/Multi-Query`(`13d`)·`Contextual Retrieval`(`13c`)·리랭킹·Vision 표/차트 RAG(`14b`), LangExtract(`12b`), OpenAI SDK 5대 워크플로 패턴, LangGraph `StateGraph`·`Send`(`05b`)·Subgraphs(`05c`)·Functional API(`07b`)·Streaming(`07c`)·Self/Adaptive-RAG(`12b`), LangSmith·RAGAS(`06b`) 평가 및 `MP-01~09` | 웹 교재 **108페이지**(개요 6 + 강의 92 + MP 9 + 가이드 1) · 완성/학생 노트북 **각 101개(총 202개)** · Streamlit/MP 앱 **13개(+스타터 2개)** |
| **후반부** (`53~120일`) | 일반 수업 `264h`(`53~85일`) + 최종 프로젝트 `248h`(`86~116일`, `86~87일차` Unit 12 심화 연계) + 특강·현장실습 `32h`(`117~120일`) | **컨텍스트 4대 축 · 내장 미들웨어/Jev · 상용/커스텀 MCP · 계층형 에이전트 · 비동기 PostgreSQL/Text-to-SQL · 듀얼모드 풀스택 웹/API · 클라우드 배포 · `Deep Agents`/Pandas EDA · OpenTelemetry/`AgentEvals` + 스페셜 바이브 코딩(`Unit 12`)**: 컨텍스트 4대 축·미들웨어(`03a2`)·상용 MCP(`09b`)·계층형 Supervisor(`12d`)·TypeSafe `Jev`(`Unit 07 · 53~65일`) → PostgreSQL·비동기 풀·Text-to-SQL(`Unit 08 · 66~68일`) → `pgvector`·FastAPI SSE·승인 웹 UI(`Unit 09 · 69~73일`) → Docker·AWS·CI/CD(`Unit 10 · 74~79일`) → `Deep Agents`·Pandas EDA(`80일 · Unit 10B`) → OpenTelemetry·`AgentEvals`(`Unit 11 · 81~85일`) → 3대 코딩 에이전트 & `DayPilot` 풀스택(`Unit 12`) + `MP-10~14` | 웹 교재 **89페이지**(개요 6 + 강의 64 + MP 5 + Unit 12 13 + 가이드 1, 포털 홈 1 별도) + 심화 부록 **15페이지** · 완성/학생 노트북 **각 84개(정규·MP 70 + 부록 14 = 총 168개)** · 실행 앱 **17개(+스타터 2개)** |
| **합계** (`1~120일`) | **총 960시간** (`일반 수업 600h 완결` · `프로젝트 328h` · `특강 32h`) | 결정론적 RAG·워크플로 기준선에서 자율 하네스·통제·배포·회귀 검증·3단계 GraphRAG 및 에이전틱 소프트웨어 공학까지 완주 | **웹 교재 총 220페이지** · **슬라이드 216개 덱 · 2,363장** · **노트북 총 380개(완성본 190 + 학생용 `# TODO` 190 · `# TODO` 1,300개)** · **SVG 326종** · **실행 앱 28개(+부록 2 · 스타터 4)** |

## 폴더 구조

```text
.
├── .github/workflows/
│   └── care-agent-ci.yml             # PR/푸시마다 pgvector 서비스 · 스모크 스위트 · 배포 게이트 CLI · Docker 빌드 자동 실행
├── .dockerignore                     # 로컬 .env 비밀 키·가상환경·노트북/교재 아티팩트의 Docker 이미지 유입 원천 차단
├── web/                              # Vercel 정적 배포용 HTML 웹 교재 루트 (총 220페이지: 본선·MP·개념지도 199편 + 부록 A·C 21편)
│   ├── index.html                    # 과정 통합 포털 홈
│   ├── concept-map.html              # 전 과정 개념 의존성 지도 (선수/후속 경로 탐색 · 레슨/슬라이드/MP 연결)
│   ├── assets/                       # 공통 CSS(하이라이트·3탭·반응형), JS(아코디언·검색·3탭 동기화·진도), 한국어 애니메이션·개념 SVG 326종
│   ├── pre-mid/
│   │   ├── reading-guide.html        # 전반부 세분화 목차 및 실습 가이드 (43일차 Unit 12 Part 1 브리지 포함)
│   │   └── unit-01 ~ unit-06/        # 전반부 단원별 웹 교재 레슨 (단원 개요 6 + 세분화 강의 92 + 마일스톤 MP 9 = 107편)
│   ├── post-mid/
│   │   ├── reading-guide.html        # 후반부 세분화 목차 및 실습 가이드 (Unit 07~11 + Unit 12 Special 매핑)
│   │   ├── unit-07 ~ unit-11/        # 후반부 정규 단원별 웹 교재 레슨 (단원 개요 6 + 세분화 강의 64 + 마일스톤 MP 5 = 75편)
│   │   └── unit-12/                  # 스페셜 단원: 3대 에이전트 실전 바이브 코딩 & 에이전틱 공학 (3탭 동기화 13편)
│   ├── appendix-c/                   # Python 설계와 리팩터링 · Git 심화 (C-01~05와 개요)
│   └── appendix/                     # 선택 심화 부록: 프로덕션 · 금융 규제 · 보안 · 3단계 GraphRAG(A-01~14 + 개요 = 15편)
├── notebooks/appendix-c/             # 부록 C 완성본 5개 · 학생용은 notebooks-student/appendix-c/
├── notebooks/                        # 스터디·복습·CI 검증용 완성본 Jupyter Notebook (본선+미니 프로젝트 171개 .ipynb, 실행 결과 및 백지 훈련 참고 풀이 포함)
│   ├── unit-01 ~ unit-06/            # 전반부 완성본 노트북 (101개: 정규 92 + 마일스톤 미니 프로젝트 MP-01~09 9개) + unit-02~05/streamlit-example/
│   └── unit-07 ~ unit-11/            # 후반부 완성본 노트북 (70개: 정규 65 + 마일스톤 미니 프로젝트 MP-10~14 5개) + unit-07/streamlit-example/
├── notebooks-student/                # 수업 시간 직접 타이핑·과제용 학생용 # TODO 빈칸 Notebook (본선+미니 프로젝트 171개 1:1 미러링, outputs 비움)
│   ├── unit-01 ~ unit-06/            # 전반부 학생용 TODO 및 미니 프로젝트 스타터 노트북 (101개)
│   └── unit-07 ~ unit-11/            # 후반부 학생용 TODO 및 미니 프로젝트 스타터 노트북 (70개)
├── apps-student/mini-projects/       # UI·API 마일스톤 미니 프로젝트(MP-03·05·12·13) 학생용 # TODO 스타터 .py 앱 4종
├── apps/                             # 풀스택 및 실행형 실습 애플리케이션 (총 24개: Streamlit 19 · FastAPI·MCPServer·A2A 서버 4 · DayPilot 1)
│   ├── unit-02 ~ unit-06/            # 전반부 단원별 Streamlit 기초·챗봇·RAG·워크플로·HITL·평가 게이트 앱 (11개 .py: U02 4 · U03 3(02_langextract_span_highlighter.py 포함) · U04 1 · U05 2 · U06 1)
│   ├── unit-07/                      # Streamlit 도구·메모리 챗봇 · HITL 승인 챗봇(02_hitl_approval_chatbot.py) · TypeSafe Jev 의사결정 놀이터(03_jev_decision_playground.py) · 핸드오프 상담 데스크(04_handoff_desk_chatbot.py) + 로컬 MCP 서버(MCPServer) (mcp_care_server.py)
│   ├── unit-09/                      # 영속 FastAPI 백엔드(care_agent_api.py) · DB 없는 축소판(care_agent_api_lite.py) · Streamlit SSE 클라이언트 · A2A 원격 배송 에이전트 서버(a2a_shipping_server.py) · A2A 에이전트 디렉터리(02_a2a_agent_directory.py) · static/ SSE·HITL 웹 콘솔과 HTML/JS 실습(lab06 · lab07_sse)
│   ├── unit-10b/                     # Deep Agents Streamlit 스튜디오(01_deep_agent_streamlit_studio.py)
│   ├── unit-11/                      # 멀티턴 사용자 시뮬레이션 · GEPA 프롬프트 최적화 스튜디오(01_multiturn_sim_and_gepa_studio.py)
│   └── daypilot/                     # 스페셜 Unit 12 관통 풀스택 프로젝트 (AGENTS.md · specs/ · 3대 하네스 · FastAPI + React 19)
├── deploy/unit-10/                   # 후반부 Unit 10 비루트 Dockerfile, pgvector 멀티 컨테이너 Compose, 워크플로 참조본
├── scripts/
│   ├── doctor.py                     # 100% 읽기 전용 원커맨드 환경 자가진단기 (--stage all --offline)
│   ├── validate_student_notebooks.py # 완성본 190 ↔ 학생용 190(총 380개) 1:1 대칭·문법·클린 출력·TODO 규격 검증기
│   ├── build_course_stats.py         # 전 과정 실측 통계 docs/course-manifest.json 생성 및 SSOT·내부 링크·고아 SVG 검증기
│   ├── validate_slides.py            # 216개 슬라이드 덱 무결성·SVG 매핑·코드 심볼 교차 검증기
│   ├── check_schedule_budget.py      # 336h + 264h 시수 예산 및 일일 8.0h 상한 검증기
│   └── run_deploy_gate.py            # 실제 FastAPI 후보 구동 · 재시작 복원 · 동시 승인 원자성 · 비유한 수치 차단 CI 배포 게이트 CLI
├── data/
│   ├── docs/                         # 판본·등급·표/차트 실습용 프레시마켓(P100 v1/v2, B200 v2, 수수료·차트)·SPRI 한국어 PDF 5종
│   ├── eval/                         # RAG·에이전트 평가 골든 데이터셋 및 기준선 매니페스트
│   └── skills/                       # 후반부 점진적 공개(Progressive Disclosure) 실습용 한국어 SKILL.md SOP 3종
├── src/langchain_lecture/            # 루트 .env 로더, 공통 RAG·엄격 평가 유틸, 후반부 Unit 08~11 PostgreSQL 풀·스키마·PII/인젝션 가드레일(post_mid_db.py), Unit 07-15b·15c TypeSafe Jev 실습 도우미(jev_lab.py)
├── tests/test_care_service_smoke.py  # 후반부 비동기 세션 격리(401/403) · 재시작 복원 · 동시 승인(409) · 가드레일 pytest 스모크 스위트
├── tests/test_jev_lab.py             # 07-15b·15c Jev 교육용 응답기 확률 보정(합계 1.0) · AutoMode 차단 · Streamlit AppTest (DB·네트워크 불필요)
└── docs/
    ├── course-manifest.json          # 전 과정 실측 통계 SSOT 매니페스트 (scripts/build_course_stats.py 자동 검증)
    ├── curriculum.md                 # 공식 과정 커리큘럼 (120일 · 960시간 · 정규 600h 보존 및 Unit 12 프로젝트 브리지 반영)
    ├── pre-mid-textbook-plan.md      # 전반부(Unit 01~06) 교재 집필 계획서
    └── post-mid-textbook-plan.md     # 후반부(Unit 07~11) 커리큘럼 재정렬 근거 및 세분화 교재 집필 계획서
```

## 빠른 실행 방법

### 1) 환경 변수 · 패키지 설치 · 원커맨드 읽기 전용 자가진단 (`scripts/doctor.py`)
첫날은 전체 또는 전반부 ZIP에서 `pyproject.toml`이 있는 폴더를 엽니다. API 키 없이 `uv sync --locked` 후 `uv run jupyter lab`을 실행합니다. 학생용 `notebooks-student/unit-01/01_variables_and_types.ipynb`의 첫 코드 셀을 직접 실행해 프로젝트 경로와 **데이터 폴더 존재 여부: True**를 확인합니다. 커널을 기다리는 동안에도 1,199 · 1,200 · 1,201이 예산 1,200을 초과하는지 종이로 풀고, 환경 확인과 따로 기록합니다.

Unit 01은 01~11강과 11b, Git 12~13강, MP-01까지 7일 56시간을 함께 진행합니다. 먼저 마치면 같은 과제의 경계 입력을 확장합니다. [부록 C](web/appendix-c/index.html)의 설계 패턴, Protocol, 계약 테스트, Git worktree는 루트 환경에서 선택 실행합니다.

본 교재 Unit 02부터는 루트에 `.env`가 없을 때만 `.env.example`을 복사하고 `OPENAI_API_KEY`를 설정합니다. 별책은 Unit 01 미션 5에서 처음으로 실제 API를 호출합니다. `Unit 07`(`53~65일차`) 전 노트북(23개)은 DB 컨테이너 없이 `.env`만으로 즉시 실행되며, `Unit 07-15b·15c`의 TypeSafe `Jev` 실습은 `TYPESAFE_API_KEY`가 있으면 실제 API(`LIVE_API`)를, 없으면 같은 `TypeSafeClassifier`에 교육용 응답기를 꽂은 `EDU_MOCK`으로 실행됩니다(선택).

```bash
# macOS / Linux / Windows PowerShell
uv sync --locked
uv run python scripts/doctor.py --stage day1 --offline
uv run jupyter lab
```
> 🩺 `scripts/doctor.py`는 **100% 읽기 전용 자가진단기**입니다(파일·환경 변수·Docker 컨테이너를 절대 수정/중지하지 않으며 API 키·비밀번호는 마스킹만 출력합니다). 단계별 점검은 `--stage day1|unit02|unit08|unit09|unit10|unit12|appendix`와 `--json` 옵션을 지원합니다.

### 2) 웹 교재 로컬 미리보기 (`총 220페이지` · 포트 `4000`)
Unit 09/10 FastAPI(`8000`)와의 포트 충돌을 원천 차단하기 위해 정적 웹 교재는 **`4000`번 포트**를 사용합니다.
```bash
# macOS / Linux
python3 -m http.server -d web 4000
# Windows (PowerShell)
py -3 -m http.server -d web 4000
# 브라우저에서 http://localhost:4000 접속
```

### 3) Jupyter Notebook 실습 실행 (`완성본 190개 + 학생용 #TODO 190개 = 총 380개`)
```bash
uv run jupyter lab
```

### 4) 전반부 Streamlit 기초·챗봇·워크플로·평가 앱 실행 (`Unit 02 ~ 06` · 11개)
> 💡 아래 `apps/unit-XX/` 완성형 앱과 별도로 각 단원 `notebooks/unit-XX/streamlit-example/`(및 `appendix/notebooks/streamlit-example/`) 폴더에 단계별 `.py` 실습 예제가 수록되어 있습니다(`uv run streamlit run notebooks/unit-XX/streamlit-example/<파일명>.py`).

```bash
uv run streamlit run apps/unit-02/01_streamlit_text_and_data.py
uv run streamlit run apps/unit-02/02_streamlit_widgets_layout.py
uv run streamlit run apps/unit-02/02b_streamlit_rerun_state.py
uv run streamlit run apps/unit-02/03_first_chatbot.py
uv run streamlit run apps/unit-03/00_rag_retriever_playground.py
uv run streamlit run apps/unit-03/01_rag_chatbot.py
uv run streamlit run apps/unit-03/02_langextract_span_highlighter.py   # 03-12b LangExtract 근거 형광펜 검수기 (fixture 재생 $0)
uv run streamlit run apps/unit-04/01_workflow_inspector.py
uv run streamlit run apps/unit-05/00_hitl_time_travel_demo.py
uv run streamlit run apps/unit-05/01_langgraph_rag_app.py
uv run streamlit run apps/unit-06/01_eval_gate_dashboard.py
```

### 4-B) 후반부 Streamlit 핸즈온 앱 실행 (`Unit 07 · 09 · 10B · 11` · 8개)
```bash
uv run streamlit run apps/unit-07/01_agent_tool_memory_chat.py
uv run streamlit run apps/unit-07/02_hitl_approval_chatbot.py        # 07-13b HITL 승인 챗봇 (DB 없음)
uv run streamlit run apps/unit-07/03_jev_decision_playground.py     # 07-15c TypeSafe Jev 의사결정 놀이터 (DB·생성형 LLM 없음, TYPESAFE_API_KEY 없으면 EDU_MOCK)
uv run streamlit run apps/unit-07/04_handoff_desk_chatbot.py        # 07-12c 멀티에이전트 핸드오프 상담 데스크 (프리셋 $0)
uv run streamlit run apps/unit-09/01_streamlit_sse_care_client.py    # FastAPI(care_agent_api_lite 또는 본판) 실행 후
uv run streamlit run apps/unit-09/02_a2a_agent_directory.py          # 09-04b A2A 에이전트 디렉터리 (a2a_shipping_server 실행 후)
uv run streamlit run apps/unit-10b/01_deep_agent_streamlit_studio.py
uv run streamlit run apps/unit-11/01_multiturn_sim_and_gepa_studio.py # 11-04b·05b 멀티턴 시뮬레이션 · GEPA 스튜디오
```

### 5) 후반부 MCPServer(`Unit 07`) · PostgreSQL(`pgvector`) · FastAPI 풀스택 콘솔 · CI 배포 게이트 실행 (`Unit 07 ~ 11`)
```bash
# 1. Unit 07(53~65일차) 로컬 MCPServer 도구 서버 실행 점검 (DB 컨테이너 불필요)
uv run python apps/unit-07/mcp_care_server.py

# 2. Unit 08(66일차) ~ Unit 11 로컬 실습용 Docker PostgreSQL(pgvector:pg16) 컨테이너 기동 및 스모크 테스트 (reading-guide.html과 100% 동일)
docker run -d --name hk-toss-pgvector \
  -e POSTGRES_USER=llm_student \
  -e POSTGRES_PASSWORD=llm_pass_local \
  -e POSTGRES_DB=tossbank_llm \
  -p 127.0.0.1:15432:5432 pgvector/pgvector:pg16

export COURSE_POSTGRES_URI="postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"
uv sync
uv run pytest tests/test_care_service_smoke.py -v

# 3. Unit 09 영속 FastAPI 백엔드 + 실시간 SSE 스트리밍·사람 승인(HITL) 웹 콘솔 실행 (http://localhost:8000)
uv run uvicorn care_agent_api:app --app-dir apps/unit-09 --reload --port 8000
#    (DB 없는 축소판: uv run uvicorn care_agent_api_lite:app --app-dir apps/unit-09 --reload --port 8000
#  HTML/JS 실습 2종 apps/unit-09/static/lab06.html · lab07_sse.html은 서버 없이 더블 클릭으로도 열립니다)

# 3-B. Unit 09-04b A2A 원격 배송 에이전트 서버 (DB 없음, http://localhost:9999/.well-known/agent-card.json)
uv run uvicorn a2a_shipping_server:app --app-dir apps/unit-09 --port 9999

# 4. Unit 10~11 실전 배포 차단 게이트 CLI 및 비루트 Docker 이미지 빌드 (.dockerignore · .github/workflows/care-agent-ci.yml 동일 경로)
uv run python scripts/run_deploy_gate.py --schema care_ci_gate_cli
docker build -f deploy/unit-10/Dockerfile -t care-agent-api:local .
```

### 6) 스페셜 단원 DayPilot 풀스택 에이전트 워크스페이스 (`Unit 12 · apps/daypilot`)
`web/post-mid/unit-12/index.html`의 전역 동기화 3탭(`Claude Code` · `OpenAI Codex` · `Google Antigravity`) 안내에 따라 `apps/daypilot/` 내 `AGENTS.md`, `specs/`, 3대 에이전트 하네스 설정, FastAPI 백엔드(`pytest` 검증) 및 React 19 + TypeScript + Tailwind 프론트엔드(`tsc --noEmit` 및 브라우저 E2E 검증)를 실행합니다.
- **로컬 터미널 단독 개발 트랙**: 공유 `hk-toss-pgvector`(`127.0.0.1:15432`, `DAYPILOT_DB_SCHEMA=daypilot_dev`) + 로컬 `uvicorn`(`:8000`) + Vite(`:5173`)
- **Docker Compose 올인원 트랙 (`cd apps/daypilot && docker compose up --build`)**: Compose API(`:8020`) + 격리 PostgreSQL(`127.0.0.1:15434`) + React UI(`:5173`) — 기존 `hk-toss-pgvector(:15432)`와 `Care Agent(:8000)`를 중지하지 않고 즉시 공존 가능!

### 7) 선택 심화 부록 프로덕션 · 금융 · 3단계 GraphRAG · 취업 완결 워크스페이스 (`V15 · appendix/` · 루트 `.venv` 완전 격리)
정규 본선(`Unit 01~12`, 198페이지 · 완성/학생 노트북 각 171개 · 600시간)의 초보자 학습 호흡과 루트 `.venv` 안정성을 100% 보존하기 위해, 프로덕션·보안·3단계 GraphRAG(인메모리 Python → Docker PostgreSQL `pgvector`+`WITH RECURSIVE` → 로컬 Docker Neo4j `Cypher`) 심화 14강(`web/appendix/index.html` + `01~14강` 총 15페이지 · 완성/학생 노트북 각 14개 · 하드닝 FastAPI/다형식·음성 Streamlit 앱 2종)은 독립된 `appendix/` `uv` 환경(`langchain-neo4j` · `neo4j` · `mcp 2.3` · `markitdown` · `alembic` · `ruff` · `pyjwt` · `argon2-cffi`)에서 선택 실행합니다.

```bash
cd appendix
uv sync --locked
uv run --locked pytest -v
uv run uvicorn hardened_care_api:app --app-dir apps --port 8010 --reload
uv run streamlit run apps/multimodal_office_voice_studio.py
```

## 한눈에 보는 표준 포트 할당표 (다중 충돌 방지 기준)

| 포트 | 서비스 / 용도 | 사용 구간 | 비고 |
|---:|---|---|---|
| **`4000`** | 웹 교재 로컬 정적 미리보기 (`http.server -d web 4000`) | 전 구간 | FastAPI(`8000`)와의 충돌 원천 제거 |
| **`5173`** | DayPilot React 19 + Vite 프론트엔드 UI | Unit 12 | 로컬(`:8000`) 또는 Compose(`:8020`) API 연동 |
| **`7474 / 7687`** | Neo4j HTTP Browser(`7474`) · Bolt(`7687`) | 부록 A-14 | 3단계 GraphRAG 선택 실습(`NEO4J_PASSWORD=llm_graph_2027`) |
| **`8000`** | Care Agent FastAPI (및 DayPilot 로컬 단독 개발 API) | Unit 09~11 · Unit 12(로컬) | `care_agent_api.py` · `care_agent_api_lite.py` |
| **`8010`** | Appendix Hardened Care API (`hardened_care_api.py`) | 부록 A-05~06 | 격리 `appendix/` 워크스페이스 전용 |
| **`8020`** | DayPilot Docker Compose API (`daypilot-backend`) | Unit 12 (Compose) | Care Agent(`8000`)와 동시 실행 공존 |
| **`8501`** | Streamlit 실습·미니 프로젝트 앱 | Unit 02~11 · 부록 | `uv run streamlit run ...` 기본 포트 |
| **`9999`** | A2A 원격 배송 에이전트 서버 (`a2a_shipping_server.py`) | Unit 09-04b | `/.well-known/agent-card.json` |
| **`15432`** | 공유 PostgreSQL 16 + `pgvector` (`hk-toss-pgvector` / `care-pgvector-db`) | Unit 08~11 · 부록 A-13 | `127.0.0.1:15432` 로컬 보안 바인딩 · 단원별 스키마 격리 |
| **`15434`** | DayPilot Docker Compose 격리 DB (`daypilot-postgres`) | Unit 12 (Compose) | `127.0.0.1:15434` · 공유 `15432`와 중지 없이 공존 |
