# 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 (전·후반부 통합 교재 및 실습 저장소)

- **개강 오리엔테이션**　[24주 학습 로드맵](web/roadmap.html) · [학생용 PDF](web/roadmap.pdf) · [강사용 진행 원고](https://hankyung-tossbank-llm-textbook.vercel.app/roadmap.html?guide) · 표지와 전체 일정에 이어 1~24주차를 한 장씩 설명하고 질의응답으로 마치는 27장입니다. 수업일 5일을 한 주로 환산했습니다. 질문 2분 30초를 포함한 권장 진행 시간은 22분 42초입니다. 하단 숫자로 주차를 선택하고 주제를 눌러 강조합니다. `A`는 재생과 일시 정지, 방향키는 슬라이드 이동, `F`는 전체화면, `N`은 화면에 강사 노트를 표시합니다.
- **Git 실습**　[12. hello.txt로 배우는 Git 기록과 브랜치](web/pre-mid/unit-01/12-git-basics-branch.html) → [13. GitHub에서 Fork부터 PR 병합과 Issue 자동 종료까지](web/pre-mid/unit-01/13-github-pr-conflict-repro.html)
  - 12강은 Windows의 Git Bash 또는 macOS·Linux 터미널에 직접 입력합니다. 새 폴더에서 `hello.txt`에 `Hello`를 기록하고 브랜치에서 `Welcome`을 한 줄 더한 뒤 `main`에 합칩니다.
  - 13강은 `Hello` 한 줄만 있는 조별 원본에서 새로 시작합니다. 강의 저장소와 12강 폴더는 올리지 마세요. 동료가 인사말 PR을 승인하고 병합하면 [나눗셈 버그를 Issue로 신고하고 수정합니다](web/pre-mid/unit-01/13-github-pr-conflict-repro.html#git-issue). 계정이 없어도 예시 화면 28장으로 Issue 자동 종료까지 따라갈 수 있습니다.
  - 웹 교재(온라인 포털 또는 로컬 미리보기)에서 위 12·13강 페이지를 브라우저로 열고, 해당 강의 상단 `#lesson-downloads`에서 내려받은 `notebooks-student/unit-01/`의 두 명령 안내서 노트북을 함께 펼쳐 읽어 보세요. 실행할 셀은 없습니다.
- **웹 교재** [온라인 포털](https://hankyung-tossbank-llm-textbook.vercel.app/) · [로컬 수업일별 목차](web/post-mid/reading-guide.html) · [부록 D](web/appendix-d/index.html)
- **16:9 인터랙티브 강의 슬라이드 포털 (`web/slides/index.html` · 전 구간 221개 덱 · 2,492장 · SVG 애니메이션 실시간 재생 & `# TODO` 타이머 & 발표자 노트)**: [https://hankyung-tossbank-llm-textbook.vercel.app/slides/index.html](https://hankyung-tossbank-llm-textbook.vercel.app/slides/index.html)
- **전 과정 개념 의존성 지도 (`web/concept-map.html` · 핵심 개념 선수/후속 경로 탐색 · 레슨/슬라이드/미니 프로젝트 바로가기)**: [https://hankyung-tossbank-llm-textbook.vercel.app/concept-map.html](https://hankyung-tossbank-llm-textbook.vercel.app/concept-map.html)
- **전반부 개정 목차 · 학습 가이드 (`1~42일 · Unit 01~06`)**: [https://hankyung-tossbank-llm-textbook.vercel.app/pre-mid/reading-guide.html](https://hankyung-tossbank-llm-textbook.vercel.app/pre-mid/reading-guide.html)
- **후반부 개정 목차 · 학습 가이드 (`53~85일 · Unit 07~14 + Unit 15 Special`)**: [https://hankyung-tossbank-llm-textbook.vercel.app/post-mid/reading-guide.html](https://hankyung-tossbank-llm-textbook.vercel.app/post-mid/reading-guide.html)
- **스페셜 단원 · 3대 에이전트 실전 바이브 코딩 & DayPilot 풀스택 (`Unit 15 · 본편 13강 + 화면 실습 선택 4편`)**: [https://hankyung-tossbank-llm-textbook.vercel.app/post-mid/unit-15/index.html](https://hankyung-tossbank-llm-textbook.vercel.app/post-mid/unit-15/index.html)
- **선택 심화 부록 · 프로덕션 · 금융 규제 · 보안 · 3단계 GraphRAG(인메모리 → PostgreSQL → Neo4j) · 취업 완결 핸드북 (`Appendix · 15p · 격리 appendix/ uv 워크스페이스`)**: `web/appendix/index.html` (`appendix/` 독립 실행: 완성본 노트북 14개 · 학생용 TODO 노트북 14개 · 실행 앱 2개 추가 수록)

전반부 336시간, 후반부 264시간, 중간·최종 프로젝트 328시간, 특강과 현장실습 32시간으로 구성됩니다. [교육과정](docs/curriculum.md)과 [후반부 개편 계획](docs/post-mid-reorganization.md)에서 진행 순서를 확인하세요. 자료 번호는 기존 실습 파일과 학습 기록을 찾을 때 사용합니다.

## 주요 특징

1. **중복 없는 전·후반부 단방향 누적 설계 + 프로젝트 브리지 스페셜 단원(`Unit 15`)**:
   - **전반부(`Unit 01~06`)**: 친숙한 일상 다중 시나리오 기초(Python/Git → OpenAI `Responses API` · Streamlit 입문)에서 출발해, 새벽배송·라이프스타일 마켓 **`프레시마켓(FreshMarket)`** 도메인 위에서 LangChain LCEL 직선형·멀티모달 RAG(한국어 표 마크다운 보존 파싱 · `BM25 + Vector` 하이브리드 검색(`RRF`) · `Contextual Retrieval`(`13c`) · FlashRank 리랭킹 · Vision 표/차트 RAG(`14b`) 포함) → OpenAI SDK 5대 워크플로 패턴 → LangGraph 검색 교정 RAG(`StateGraph` · 단일 스레드 체크포인트 기초) → LangSmith RAG LLMOps까지 단계적으로 완성합니다.
   - **후반부**는 [07 진화 지도·도구·MCP](web/post-mid/unit-07/index.html) → [08 컨텍스트·하네스](web/post-mid/unit-08/index.html) → [09 루프·멀티에이전트](web/post-mid/unit-09/index.html) → [10 Deep Agents 캡스톤](web/post-mid/unit-10/index.html) → 11 PostgreSQL → 12 평가 → 13 FastAPI → 14 운영과 CI/CD 순서입니다. 66~85일은 4주에 해당합니다. 정규 과제 순서는 MP-10 → MP-11 → MP-14 → MP-13입니다. Jev와 MP-12, A2A, Pandas EDA, GEPA는 부록 D에서 선택합니다.
   - **스페셜 단원(`Unit 15 · 실전 바이브 코딩 & 에이전틱 공학`)**: `43일차` 중간 프로젝트와 `86~87일차` 최종 프로젝트 킥오프에 맞춰 **`🟣 Claude Code` · `🟢 OpenAI Codex` · `🔵 Google Antigravity` 전역 동기화 3탭**으로 벤더 중립 SSOT(`AGENTS.md` · `specs/` EARS SDD · 5계층 실용 DDD · 변조 방지 에이전틱 TDD · 4대 하네스 `Skills/MCPServer/Hooks/Subagents`)와 **`DayPilot` 풀스택 앱(`apps/daypilot/`: PostgreSQL 16 + FastAPI + LangChain v1 `create_agent` + React 19/TS/Tailwind)**을 완주합니다.
2. **초보자를 위한 '개념 먼저 잡기(Concept Primer)' & 한국어 SVG 다이어그램 343종**: 토큰·자기어텐션, Streamlit Rerun, 하이브리드 검색(`BM25+RRF`), 상태 그래프부터 컨텍스트 엔지니어링 4대 축(`Skill` · `Compaction & Store` · `MCP` · `Subagent`), HITL 체크포인트 복원, TypeSafe `Jev`(System 1) 의사결정 모델 라우팅·위험 판정, PostgreSQL 트랜잭션·비동기 커넥션 풀, SSE API 시퀀스, `Deep Agents` 하네스, `AgentEvals`, 그리고 3대 코딩 에이전트 SSOT 바인딩 및 `DayPilot` 결정론적 검증 루프까지 343종의 한국어 SVG 다이어그램과 전 과정 개념 의존성 지도(`web/concept-map.html`)로 먼저 설명합니다.
3. **웹 교재 형광펜 하이라이트 · 전역 에이전트 3탭 동기화 · 실제 실행 결과 내장**:
   - 4색 형광펜 하이라이트(핵심 개념·API 파라미터·실무 판단 기준·초보자 단골 실수) 및 상단 **🖍️ 하이라이트 집중 모드** 제공
   - 시선 고정 스크롤 보정과 `localStorage` 영속화가 적용된 **전역 동기화 3탭(`.agent-tabs`)** 및 **📥 입력 조건 ↔ 📤 실제 출력 결과** 비교 카드 내장

## 전체 과정(120일 · 960시간) 편성 및 교재 산출물 요약

| 구간 | 편성 및 시수 | 핵심 패러다임 및 실무 엔지니어링 흐름 | 교재 산출물 규모 |
|---|---|---|---|
| **전반부** (`1~52일`) | 일반 수업 `336h`(`1~42일`) + 중간 프로젝트 `80h`(`43~52일`, `43일차` Unit 15 기초 연계) | **프롬프트 · 한국형(HWP/Kiwi) 멀티모달/문맥 부착 하이브리드 RAG · 고정 제어 흐름 · 상태 그래프 · RAGAS 평가**: 단일/추론(`gpt-6-luna`) 지시문·스트리밍·`web_search`, HWP/HWPX/웹 로더(`05b`)·`Kiwi + BM25 + Vector(RRF)`(`13b-2`)·`Parent-Child/Multi-Query`(`13d`)·`Contextual Retrieval`(`13c`)·리랭킹·Vision 표/차트 RAG(`14b`), LangExtract(`12b`), OpenAI SDK 5대 워크플로 패턴, LangGraph `StateGraph`·`Send`(`05b`)·Subgraphs(`05c`)·Functional API(`07b`)·Streaming(`07c`)·Self/Adaptive-RAG(`12b`), LangSmith·RAGAS(`06b`) 평가 및 `MP-01~09` | 웹 교재 **108페이지**(개요 6 + 강의 92 + MP 9 + 가이드 1) · 완성/학생 노트북 **각 101개(총 202개)** · Streamlit/MP 앱 **13개(+스타터 2개)** |
| **후반부** (53~120일) | 일반 264h + 최종 프로젝트 248h + 특강·현장실습 32h | 에이전트 개발(도구·MCP → 컨텍스트·하네스 → 루프·그래프 → Deep Agents), 모델 평가, FastAPI 서비스와 운영·배포 | 웹 교재 94페이지 · 노트북 73쌍 (바이브 코딩 선택 자료와 부록 D 실습 포함) |
| **합계** (120일) | **960시간** | 14개 미니 프로젝트 및 프로젝트 워크숍 | 웹 교재 226페이지 · 슬라이드 221개 덱 · 2,492장 · 노트북 총 386개(완성본 193 + 학생용 193) · 학생용 코드 TODO 920개 · SVG 343종 |

## 미니 프로젝트 진행 방법

웹 교재에서 프로젝트 번호를 찾고 완성 예시를 먼저 읽으세요. `notebooks-student/`에서 같은 번호의 노트북을 열어 세 단계를 차례로 진행합니다. 각 단계에는 바꿀 코드와 확인할 결과가 있습니다. 막히면 힌트를 먼저 열고, 실행한 뒤 강사 코드와 비교하세요. 맨 끝의 입력 바꾸기는 선택입니다.

- MP-03은 `apps-student/mini-projects/mp03_interview_coach_starter.py`를 편집합니다. 노트북의 화면 검사는 선택입니다.
- MP-05와 부록 D의 MP-12는 노트북 안에서 마칩니다. MP-13은 제공된 서버를 그대로 사용합니다. 별도 앱 구현은 필요하지 않습니다.
- 강사는 `notebooks/`의 같은 번호에서 단계별 풀이와 실행 결과를 볼 수 있습니다. 유료 요청이 있는 단계에서는 저장된 출력으로 먼저 설명하세요. 파일명은 기존 링크를 유지하기 위해 그대로 두었습니다.

## 폴더 구조

```text
.
├── .github/workflows/
│   └── care-agent-ci.yml             # PR/푸시마다 pgvector 서비스 · 스모크 스위트 · 배포 게이트 CLI · Docker 빌드 자동 실행
├── .dockerignore                     # 로컬 .env 비밀 키·가상환경·노트북/교재 아티팩트가 Docker 이미지에 들어가지 않게 제외
├── web/                              # 정적 웹 교재와 실습집
│   ├── index.html                    # 과정 통합 포털 홈
│   ├── concept-map.html              # 전 과정 개념 의존성 지도 (선수/후속 경로 탐색 · 레슨/슬라이드/MP 연결)
│   ├── assets/                       # 공통 CSS(하이라이트·3탭·반응형), JS(아코디언·검색·3탭 동기화·진도), 한국어 애니메이션·개념 SVG 343종
│   ├── pre-mid/
│   │   ├── reading-guide.html        # 전반부 세분화 목차 및 실습 가이드 (43일차 Unit 15 Part 1 브리지 포함)
│   │   └── unit-01 ~ unit-06/        # 전반부 단원별 웹 교재 레슨 (단원 개요 6 + 세분화 강의 92 + 마일스톤 MP 9 = 107편)
│   ├── post-mid/
│   │   ├── reading-guide.html        # 후반부 세분화 목차 및 실습 가이드 (Unit 07~14 + Unit 15 Special 매핑)
│   │   ├── unit-07 ~ unit-14/        # 후반부 정규 단원 웹 교재 레슨 (에이전트 · Deep Agents · PostgreSQL · 평가 · FastAPI · 배포/CI)
│   │   └── unit-15/                  # 스페셜 단원: 바이브 코딩과 DayPilot 풀스택 (본편 13강 + 화면 제작 선택 실습 4편)
│   ├── appendix-d/                   # Jev·MP-12·A2A·Pandas EDA·GEPA 선택 실습 목차
│   ├── appendix-c/                   # Python 설계와 리팩터링 · Git 심화 (C-01~05와 개요)
│   └── appendix/                     # 선택 심화 부록: 프로덕션 · 금융 규제 · 보안 · 3단계 GraphRAG(A-01~14 + 개요 = 15편)
├── notebooks/appendix-c/             # 부록 C 완성본 5개 · 학생용은 notebooks-student/appendix-c/
├── notebooks/                        # 스터디·복습·CI 검증용 완성본 Jupyter Notebook (본선+미니 프로젝트 174개 .ipynb, 실행 결과 및 백지 훈련 참고 풀이 포함)
│   ├── unit-01 ~ unit-06/            # 전반부 완성본 노트북 (101개: 정규 92 + 마일스톤 미니 프로젝트 MP-01~09 9개) + unit-02~05/streamlit-example/
│   └── unit-07 ~ unit-15/            # 후반부 완성본과 선택 실습 (73개)
├── notebooks-student/                # 학생용 실습 자료 (본선+미니 프로젝트 174개 1:1 미러링, outputs 비움)
│   ├── unit-01 ~ unit-06/            # 전반부 학생용 TODO, Git 명령 안내서 및 미니 프로젝트 스타터 노트북 (101개)
│   └── unit-07 ~ unit-15/            # 후반부 학생용 노트북 (73개)
├── apps-student/mini-projects/       # MP-03 용어 사전 시작 파일과 선택 참고용 앱 예제
├── apps/                             # 모델 API와 단원별 실습 앱
│   ├── unit-02 ~ unit-06/            # 전반부 단원별 Streamlit 기초·챗봇·RAG·워크플로·HITL·평가 게이트 앱 (11개 .py: U02 4 · U03 3(02_langextract_span_highlighter.py 포함) · U04 1 · U05 2 · U06 1)
│   ├── unit-07/                      # Streamlit 도구·메모리 챗봇 · HITL 승인 챗봇(02_hitl_approval_chatbot.py) · TypeSafe Jev 의사결정 놀이터(03_jev_decision_playground.py) · 핸드오프 상담 데스크(04_handoff_desk_chatbot.py) + 로컬 MCP 서버(MCPServer) (mcp_care_server.py)
│   ├── unit-09/                      # model_api.py (JSON), care_agent_api.py (상태·SSE·승인), 실습용 축소판과 제공 콘솔, 부록 D A2A
│   ├── unit-10b/                     # Deep Agents Streamlit 스튜디오(01_deep_agent_streamlit_studio.py)
│   ├── unit-11/                      # 멀티턴 사용자 시뮬레이션 · GEPA 프롬프트 최적화 스튜디오(01_multiturn_sim_and_gepa_studio.py)
│   └── daypilot/                     # 스페셜 Unit 15 관통 풀스택 프로젝트 (AGENTS.md · specs/ · 3대 하네스 · FastAPI + React 19)
├── deploy/unit-10/                   # 후반부 Unit 14 비루트 Dockerfile, pgvector 멀티 컨테이너 Compose, 워크플로 참조본
├── scripts/
│   ├── doctor.py                     # 읽기 전용 원커맨드 환경 자가진단기 (--stage all --offline)
│   ├── validate_student_notebooks.py # 완성본 193 ↔ 학생용 193(총 386개) 1:1 대칭·문법·클린 출력·TODO 규격 검증기
│   ├── build_course_stats.py         # 전 과정 실측 통계 docs/course-manifest.json 생성 및 SSOT·내부 링크·고아 SVG 검증기
│   ├── validate_slides.py            # 221개 슬라이드 덱 무결성·SVG 매핑·코드 심볼 교차 검증기
│   ├── check_schedule_budget.py      # 336h + 264h 시수 예산 및 일일 8.0h 상한 검증기
│   └── run_deploy_gate.py            # 실제 FastAPI 후보 구동 · 재시작 복원 · 동시 승인 원자성 · 비유한 수치 차단 CI 배포 게이트 CLI
├── data/
│   ├── docs/                         # 판본·등급·표/차트 실습용 프레시마켓(P100 v1/v2, B200 v2, 수수료·차트)·SPRI 한국어 PDF 5종
│   ├── eval/                         # RAG·에이전트 평가 골든 데이터셋 및 기준선 매니페스트
│   └── skills/                       # 후반부 점진적 공개(Progressive Disclosure) 실습용 한국어 SKILL.md SOP 3종
├── src/langchain_lecture/            # 루트 .env 로더, 공통 RAG·엄격 평가 유틸, 후반부 Unit 11~14 PostgreSQL 풀·스키마·PII/인젝션 가드레일(post_mid_db.py), Unit 10-15b·15c TypeSafe Jev 실습 도우미(jev_lab.py)
├── tests/test_care_service_smoke.py  # 후반부 비동기 세션 격리(401/403) · 재시작 복원 · 동시 승인(409) · 가드레일 pytest 스모크 스위트
├── tests/test_jev_lab.py             # 10-15b·15c Jev 교육용 응답기 확률 보정(합계 1.0) · AutoMode 차단 · Streamlit AppTest (DB·네트워크 불필요)
└── docs/
    ├── course-manifest.json          # 전 과정 실측 통계 SSOT 매니페스트 (scripts/build_course_stats.py 자동 검증)
    ├── curriculum.md                 # 공식 과정 커리큘럼 (120일 · 960시간 · 정규 600h 보존 및 Unit 15 프로젝트 브리지 반영)
    ├── pre-mid-textbook-plan.md      # 전반부(Unit 01~06) 교재 집필 계획서
    └── post-mid-textbook-plan.md     # 후반부(Unit 07~14) 커리큘럼 재정렬 근거 및 세분화 교재 집필 계획서
```

## 빠른 실행 방법

### 1) [수강생용] 개강 첫날 `langchain-lecture.zip` 압축 해제 · `uv sync` 자동 세팅 · 읽기 전용 자가진단 (`scripts/doctor.py`)
공개 웹 교재(`web/index.html`)에는 **학생용 실습 프로젝트 전체 압축 파일(`langchain-lecture.zip`: `pyproject.toml`, `uv.lock`, `.python-version`, `.env`, `.gitignore`, `.dockerignore`, `src/langchain_lecture/`, `scripts/doctor.py`, `data/` 문서·데이터 일체, `notebooks-student/` 학생용 노트북, `notebooks-challenge/` 심화 도전 노트북, `apps/` 실행 앱)**이 제공되며, **강사용 완성본 해설 노트북(`notebooks/`, `appendix/notebooks/`)은 공개 웹 다운로드에서 제외**하고 별도 강사용 번들(`dist/langchain-lecture-instructor-notebooks.zip`)로만 패키징합니다. 수강생은 `uv`만 설치한 뒤 `langchain-lecture.zip` 압축을 풀고 `uv sync` 한 줄만 실행하면 Python 3.12와 모든 의존성이 자동 설치됩니다(학기 중 특정 강의가 수정되면 각 강의 페이지 상단 `#lesson-downloads` 카드에서 최신 학생용 파일만 받아 덮어쓸 수 있습니다).

첫날은 API 키 없이 `uv sync --locked` 후 `01강`에서 내려받은 학생용 `notebooks-student/unit-01/01_variables_and_types.ipynb`의 첫 코드 셀을 직접 실행해 프로젝트 경로와 **데이터 폴더 존재 여부: True**를 확인합니다. 커널을 기다리는 동안에도 간식비 1,199원 · 1,200원 · 1,201원이 예산 1,200원을 초과하는지 종이로 풀고, 환경 확인과 따로 기록합니다.

Unit 01은 01~11강과 11b, Git 12~13강, MP-01까지 7일 56시간을 함께 진행합니다. 먼저 마치면 같은 과제의 경계 입력을 확장합니다. [부록 C](web/appendix-c/index.html)의 설계 패턴, Protocol, 계약 테스트, Git worktree는 루트 환경에서 해당 강의 노트북만 내려받아 선택 실행합니다.

Unit 02의 01강과 02강의 첫 계산은 키 없이 진행합니다. 02강에서 마크다운을 포함해 7번 셀까지 마친 뒤 03강으로 이동합니다. 첫 요청 전에 루트에 `.env`가 없을 때만 `.env.example`을 복사(`cp .env.example .env` / `Copy-Item .env.example .env`)하고 유료 `OPENAI_API_KEY`를 설정합니다(40일차 `Unit 06`부터는 `LANGSMITH_API_KEY`와 `LANGSMITH_TRACING="true"`를 함께 활성화합니다). 첫 응답과 사용량을 확인하면 02강의 8번 셀부터 문맥 실험을 이어 갑니다. 03강을 마치면 별책 Unit 01 미션 5에서 실제 API를 호출합니다.

`Unit 07`(53~55일 · 24h)에서는 무코드 5단계 진화 지도로 큰 그림을 잡은 뒤 도구 루프·미들웨어·MCP 서버 연동을 실습하고, `Unit 08`(56~60일 · 40h)에서 컨텍스트 엔지니어링(`SKILL.md`·단기 압축·`Store` 격리)과 하네스 통제(`HITL`·인젝션/PII 방어)를, `Unit 09`(61~64일 · 32h)에서 `GEV` 검증 루프와 멀티에이전트 그래프(`Subagent`·병렬·`Swarm`·`Supervisor`)를 차례로 구축한 뒤 `Unit 10`(65일 · 8h)에서 `Deep Agents` 통합 자율 하네스로 수렴합니다. 첫 재고 조회에는 DB가 필요 없습니다. 부록 D(`Unit 09-01b·01c` 및 `MP-12`)의 TypeSafe `Jev` 노트북 실습은 `TYPESAFE_API_KEY`와 `OPENAI_API_KEY`로 실제 `TypeSafeClassifier()` 서버(`jev-latest`)를 직접 호출합니다(선택 심화).

```bash
# 1) uv 및 Python 3.12 설치 (최초 1회)
#    macOS / Linux      : curl -LsSf https://astral.sh/uv/install.sh | sh && source $HOME/.local/bin/env
#    Windows PowerShell : powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"  (새 창 재실행)
uv python install 3.12

# 2) langchain-lecture/ 폴더(pyproject.toml · uv.lock · src/ · scripts/doctor.py 배치 완료)에서 환경 동기화 및 자가진단
uv sync --locked
uv run python scripts/doctor.py --stage day1 --offline
uv run jupyter lab
```
> 🩺 `scripts/doctor.py`는 **읽기 전용 자가진단기**입니다(파일·환경 변수·Docker 컨테이너를 수정·중지하지 않으며 API 키·비밀번호는 마스킹만 출력합니다). 단계별 점검은 `--stage day1|unit02|unit08|unit09|unit10|unit12|appendix`와 `--json` 옵션을 지원합니다.

### 2) 웹 교재 로컬 미리보기 (`총 226페이지` · 포트 `4000` · 저장소 전체 복제 환경용)
수강생은 [온라인 웹 교재 포털](https://hankyung-tossbank-llm-textbook.vercel.app/)을 바로 사용하며, 전체 저장소를 복제한 강사·관리자는 Unit 13~14 FastAPI(`8000`)와의 포트 충돌을 피하기 위해 **`4000`번 포트**로 로컬 미리보기를 띄울 수 있습니다.
```bash
# macOS / Linux
python3 -m http.server -d web 4000
# Windows (PowerShell)
py -3 -m http.server -d web 4000
# 브라우저에서 http://localhost:4000 접속
```

### 3) Jupyter Notebook 실습 실행 (`완성본 193개 + 학생용 193개 = 총 386개`)

Unit 01의 Git 12·13강은 Jupyter를 열지 않고 웹 교재만으로 진행할 수 있습니다.

```bash
uv run jupyter lab
```

### 4) 전반부 Streamlit 기초·챗봇·워크플로·평가 앱 실행 (`Unit 02 ~ 06` · 11개)
> 💡 수강생은 각 강의 페이지 상단 `#lesson-downloads` 카드에서 그날 필요한 `notebooks/unit-XX/streamlit-example/*.py` 또는 `apps/unit-XX/*.py`를 내려받은 뒤 실행합니다. 아래 전체 목록은 단원별 앱 일람 및 저장소 전체를 복제한 강사·참고용 실행 명령입니다.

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

### 4-B) 후반부 Streamlit 핸즈온 앱 실행 (`Unit 07 · 09 · 10 · 12 · 13` · 8개 · 단원 카드 다운로드 또는 전체 저장소 기준)
```bash
uv run streamlit run apps/unit-07/01_agent_tool_memory_chat.py
uv run streamlit run apps/unit-07/02_hitl_approval_chatbot.py        # 10-13b HITL 승인 챗봇 (DB 없음)
uv run streamlit run apps/unit-07/03_jev_decision_playground.py     # 부록 D 09-01b·01c TypeSafe Jev 의사결정 놀이터 (DB·생성형 LLM 없음, TYPESAFE_API_KEY 사용)
uv run streamlit run apps/unit-07/04_handoff_desk_chatbot.py        # 09-06 멀티에이전트 핸드오프 상담 데스크 (gpt-6-luna 호출)
uv run streamlit run apps/unit-09/01_streamlit_sse_care_client.py    # FastAPI(care_agent_api_lite 또는 본판) 실행 후
uv run streamlit run apps/unit-09/02_a2a_agent_directory.py          # 부록 D 13-04b A2A 에이전트 디렉터리 (a2a_shipping_server 실행 후)
uv run streamlit run apps/unit-10b/01_deep_agent_streamlit_studio.py
uv run streamlit run apps/unit-11/01_multiturn_sim_and_gepa_studio.py # 12-04b 멀티턴 시뮬레이션 · 부록 D 05b GEPA 스튜디오
```

### 5) 에이전트와 FastAPI 서비스 운영

먼저 [모델 API](apps/unit-09/model_api.py)를 실행합니다. 루트의 로컬 .env에 모델 키 OPENAI_API_KEY와 호출 서버의 인증 토큰 MODEL_API_TOKEN을 서로 다른 값으로 설정합니다. 키와 토큰은 요청 예시나 저장소에 기록하지 않습니다. 기본 JSON 서비스에는 DB가 필요 없습니다.

```bash
uv run uvicorn model_api:app --app-dir apps/unit-09 --env-file .env --host 127.0.0.1 --port 8010
```

다른 터미널에서 상태를 확인하고 `/docs`의 명세대로 `POST /api/ask`를 호출합니다. 상태 응답만으로 모델 실행을 판정하지 않습니다. [모델 단독 Compose](deploy/unit-10/compose.model.yml)는 호스트 8010번을 사용합니다. 같은 포트의 로컬 모델 서버나 부록 A 서버를 먼저 종료하세요. 아래 Care Agent 예제는 8000번을 사용합니다.
```bash
# 1. Unit 07(55일차) 로컬 MCPServer 도구 서버 실행 점검 (해당 강의 파일 배치 후, DB 컨테이너 불필요)
uv run python apps/unit-07/mcp_care_server.py

# 2. Unit 11(66일차)부터 사용하는 로컬 실습용 Docker PostgreSQL(pgvector:pg16) 컨테이너 기동 및 스모크 테스트 (reading-guide.html과 동일한 설정 · 14-07강 테스트 묶음 배치 후)
docker run -d --name hk-toss-pgvector \
  -e POSTGRES_USER=llm_student \
  -e POSTGRES_PASSWORD=llm_pass_local \
  -e POSTGRES_DB=tossbank_llm \
  -p 127.0.0.1:15432:5432 pgvector/pgvector:pg16

export COURSE_POSTGRES_URI="postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"
uv sync --locked
uv run pytest tests/test_care_service_smoke.py -v

# 3. Unit 13 영속 FastAPI 백엔드와 제공된 승인 테스트 콘솔 실행 (http://localhost:8000)
uv run uvicorn care_agent_api:app --app-dir apps/unit-09 --reload --port 8000
#    (저장소 참고용 DB 없는 축소판: uv run uvicorn care_agent_api_lite:app --app-dir apps/unit-09 --reload --port 8000
#  Unit 15 선택 HTML/JS 실습 2종 apps/unit-09/static/lab06.html · lab07_sse.html은 서버 없이 더블 클릭으로도 열립니다)

# 3-B. 부록 D · 13-04b A2A 원격 배송 에이전트 서버 (DB 없음, http://localhost:9999/.well-known/agent-card.json)
uv run uvicorn a2a_shipping_server:app --app-dir apps/unit-09 --port 9999

# 4. Unit 14 비루트 Docker 이미지 빌드 (14-02강 · deploy/unit-10/Dockerfile)
docker build -f deploy/unit-10/Dockerfile -t care-agent-api:local .
```

### 6) 스페셜 단원 DayPilot 풀스택 에이전트 워크스페이스 (`Unit 15 · apps/daypilot`)
`web/post-mid/unit-15/index.html`의 전역 동기화 3탭(`Claude Code` · `OpenAI Codex` · `Google Antigravity`) 안내에 따라 `apps/daypilot/` 내 `AGENTS.md`, `specs/`, 3대 에이전트 하네스 설정, FastAPI 백엔드(`pytest` 검증) 및 React 19 + TypeScript + Tailwind 프론트엔드(`tsc --noEmit` 및 브라우저 E2E 검증)를 실행합니다.
- **로컬 터미널 단독 개발 트랙**: 공유 `hk-toss-pgvector`(`127.0.0.1:15432`, `DAYPILOT_DB_SCHEMA=daypilot_dev`) + 로컬 `uvicorn`(`:8000`) + Vite(`:5173`)
- **Docker Compose 올인원 트랙 (`cd apps/daypilot && docker compose up --build`)**: Compose API(`:8020`) + 격리 PostgreSQL(`127.0.0.1:15434`) + React UI(`:5173`) — 기존 `hk-toss-pgvector(:15432)`와 `Care Agent(:8000)`를 중지하지 않고 즉시 공존 가능!

### 7) 선택 심화 부록 프로덕션 · 금융 · 3단계 GraphRAG · 취업 완결 워크스페이스 (`V15 · appendix/` · 루트 `.venv` 완전 격리)
전·후반부 웹 교재(Unit 01~15, 200페이지 · 완성/학생 노트북 각 174개 · 600시간)의 초보자 학습 호흡과 루트 `.venv` 안정성을 그대로 유지하기 위해, 프로덕션·보안·3단계 GraphRAG(인메모리 Python → Docker PostgreSQL `pgvector`+`WITH RECURSIVE` → 로컬 Docker Neo4j `Cypher`) 심화 14강(`web/appendix/index.html` + `01~14강` 총 15페이지 · 완성/학생 노트북 각 14개 · 하드닝 FastAPI/다형식·음성 Streamlit 앱 2종)은 독립된 `appendix/` `uv` 환경(`langchain-neo4j` · `neo4j` · `mcp 2.3` · `markitdown` · `alembic` · `ruff` · `pyjwt` · `argon2-cffi`)에서 선택 실행합니다. 수강생은 프로젝트 루트(`langchain-lecture/`)에서 `appendix-core-helpers.zip`을 먼저 압축 해제(`appendix/` 폴더 자동 생성)한 뒤 `cd appendix && uv sync --locked`를 실행하고 원하는 부록 강의 카드의 노트북·앱만 내려받아 실행합니다.

```bash
# 프로젝트 루트(langchain-lecture/)에서 appendix-core-helpers.zip 해제 후 실행
cd appendix
uv sync --locked
uv run uvicorn hardened_care_api:app --app-dir apps --port 8010 --reload
uv run streamlit run apps/multimodal_office_voice_studio.py
```

### 8) 강사 · 저장소 관리자용 전체 검증 명령
아래 명령은 **Git 저장소 전체를 복제한 강사 · 저장소 관리자 전용** 일괄 무결성·회귀·배포 게이트 검증 파이프라인입니다(개별 강의 파일만 내려받아 실습하는 수강생 폴더에서는 실행할 필요가 없습니다).

```bash
uv run python scripts/check_schedule_budget.py
uv run python scripts/validate_student_notebooks.py --strict
uv run python scripts/validate_slides.py --all --strict
uv run python scripts/build_course_stats.py --check
uv run python scripts/run_deploy_gate.py --schema care_ci_gate_cli
(cd appendix && uv run --locked pytest -v)
```

## 한눈에 보는 표준 포트 할당표 (다중 충돌 방지 기준)

| 포트 | 서비스 / 용도 | 사용 구간 | 비고 |
|---:|---|---|---|
| **`4000`** | 웹 교재 로컬 정적 미리보기 (`http.server -d web 4000`) | 전 구간 | FastAPI(`8000`)와 겹치지 않게 분리 |
| **`5173`** | DayPilot React 19 + Vite 프론트엔드 UI | Unit 15 | 로컬(`:8000`) 또는 Compose(`:8020`) API 연동 |
| **`7474 / 7687`** | Neo4j HTTP Browser(`7474`) · Bolt(`7687`) | 부록 A-14 | 3단계 GraphRAG 선택 실습(`NEO4J_PASSWORD=llm_graph_2027`) |
| **`8000`** | Care Agent FastAPI (및 DayPilot 로컬 단독 개발 API) | Unit 13~14 · Unit 15(로컬) | `care_agent_api.py` · `care_agent_api_lite.py` |
| **`8010`** | 모델 서비스 또는 부록의 Hardened Care API | 13 · 부록 A-05~06 | 두 서버 중 하나만 기동 |
| **`8020`** | DayPilot Docker Compose API (`daypilot-backend`) | Unit 15 (Compose) | Care Agent(`8000`)와 동시 실행 공존 |
| **`8501`** | Streamlit 실습·미니 프로젝트 앱 | Unit 02~13 · 부록 | `uv run streamlit run ...` 기본 포트 |
| **`9999`** | A2A 원격 배송 에이전트 서버 (`a2a_shipping_server.py`) | 부록 D · 13-04b | `/.well-known/agent-card.json` |
| **`15432`** | 공유 PostgreSQL 16 + `pgvector` (공유 DB `hk-toss-pgvector`, Unit 14 Compose 실습 중에는 `care-pgvector-db`) | Unit 11~14 · 부록 A-13 | `127.0.0.1:15432` 로컬 보안 바인딩 · 단원별 스키마 격리 |
| **`15434`** | DayPilot Docker Compose 격리 DB (`daypilot-postgres`) | Unit 15 (Compose) | `127.0.0.1:15434` · 공유 `15432`와 중지 없이 공존 |

### 후반부 실습 파일 선택

같은 파일 이름으로 학생용은 notebooks-student/, 실행 결과가 있는 완성본은 notebooks/에서 엽니다. 63개 실습의 선택 과제는 notebooks-challenge/에 따로 보관하며 정규 노트북 수에서 제외합니다. 앱과 배포 스크립트는 기존 실행 경로를 유지합니다. [단원 대조표](docs/agent-course-tasks.md)에서 이동한 자료를 확인하세요.
