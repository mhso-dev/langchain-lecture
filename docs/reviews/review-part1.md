# Units 01–03 Pedagogical, Technical, and Visual QA Review

검토일: 2026-11-27, 약 16:03–16:20 KST. 대상: HTML 17개, notebook 14개(코드 셀 84개), Streamlit app 2개. 작업 위치: `/Users/mhso/working/lecture/langchain-lecture`; Git HEAD `45f6a6e`. 대상 교재는 현재 untracked이므로 HEAD에 포함된 교재를 검토한 것으로 해석하면 안 된다. 셀 번호는 **마크다운을 포함한 1-based 전체 셀 번호**다.

**전체 판정: FAIL — 수정 후 재검토 필요.** 실행 출력과 하이라이트를 상당히 충실히 갖췄으나, 평가 지표 오정의, 판본 인용 실패, 일정 추출의 의미 검증 누락, 초보자 문법 설명 부족이 남아 있다. 지정 커리큘럼 원문과 실제 브라우저 화면은 아래 사유로 검증을 완료할 수 없었다.

## 1. 검증 범위와 증거의 한계

- **커리큘럼 원본 대조: INCONCLUSIVE.** `docs/curriculum.md`는 검사 시작과 후반 재검사 모두 **0 bytes / 0 lines**였다. 요청된 19–52행은 존재하지 않는다. 아래 정합성 표는 작업 지시의 필수 항목과 `docs/html-authoring-guide.md`, 보조 문서 `docs/pre-mid-textbook-plan.md`를 기준으로 작성했다. 보조 문서를 정식 커리큘럼으로 대체했다고 주장하지 않는다.
- **정적 HTML 검증: 완료.** 17개 파일 전체의 `data-page`, 공통 DOM id, `app.js` 경로 등록, 상대 `href/src` 실재 여부, 하이라이트 클래스, 입출력 카드, 본문과 코드를 읽었다. 참조 SVG 6개는 XML 파싱도 통과했다.
- **실제 브라우저 시각 검증: INCONCLUSIVE.** CUA로 Unit 02 도입 페이지를 열려고 했으나 `The browser access host is unavailable`을 반환했다. 따라서 스크린샷, 실제 글꼴, 데스크톱/모바일 overflow, 다크 모드, 사이드바 클릭, 복사/진도/완료 버튼의 브라우저 동작을 통과로 표시하지 않는다. 아래 HTML 시각 판정은 **소스 구조 검사**다.
- **노트북 저장 상태: 완료.** 지정된 `.venv/bin/python`으로 14개를 JSON/nbformat 검증하고 모든 코드 셀을 AST 파싱했다. 84/84 코드 셀이 실행 번호와 비어 있지 않은 출력을 갖는다. `output_type=error`, `ename`, `traceback`, 핵심 코드의 `# TODO` 빈칸은 **0건**이다. 모든 노트북 마지막 부분에 정확한 `## 🧪 직접 값을 바꿔 실험해 보기` 제목과 실험 코드가 있다.
- **추가 실행:** Unit 01의 3개 노트북과 Unit 03-02 청킹 노트북을 새 Python namespace에서 처음부터 끝까지 실행했다. 원본 notebook은 저장하지 않았으며, Git 실습은 노트북이 만드는 임시 저장소에서만 실행 후 정리됐다. 이는 새 Jupyter kernel/nbconvert 실행과는 구분한다.
- **앱 검증:** 두 앱 모두 AST/compile 및 모든 import 성공. Unit 03은 `main()`을 호출하지 않는 실제 module load도 성공했다. 두 앱의 주요 흐름은 Streamlit `AppTest`로 실행하되 OpenAI/임베딩/벡터 검색을 로컬 대역으로 바꿨다. 실제 유료 API·실제 리랭커 다운로드·LangSmith 신규 전송은 이 리뷰에서 수행하지 않았다.
- **임시 helper 잔재:** 대상 unit 폴더 및 `scripts/` 목록에 임시 검증 helper는 발견하지 못했다. `scripts/build_course_data.py`는 정식 데이터 생성기다. 리뷰용 영구 helper는 만들지 않았다.
- **변경 범위:** 이 보고서만 작성했다. HTML, notebooks, apps, 공유 CSS/JS, 데이터 생성 코드를 수정하지 않았다.

## 2. 파일별 판정표

`PASS`는 명시한 검사 범위에서 발견된 파일 자체의 결함이 없다는 뜻이다. 모든 파일에 공통으로 적용되는 커리큘럼 원본 부재(F01), 브라우저 미검증 한계까지 해소됐다는 뜻은 아니다. 공유 sidebar 링크 문제(F19)는 검토 중 다른 작성 작업으로 해소되어 최종 경로 재검사에 통과했다. FAIL의 수정 위치는 §4에 있다.

### 2.1 HTML — 17개 전수

모든 행의 경로 접두사는 `web/pre-mid/`다. `Y/B/G/R`은 각 하이라이트 개수, `Code/IO`는 `.code-hl`/`.io-grid` 개수다. **17/17 모두 정확한 `<body data-page="/pre-mid/...">`, CSS/JS 상대 경로, 자체 링크/이미지 실재, 1개 primer, yellow의 실제 `<mark>` 사용, 필수 DOM id 검사에 PASS**했다.

| 파일 | Y/B/G/R | Code/IO | 초보자 설명·내용 판정 | 레이아웃 구조 판정 | 파일 판정 / 관련 이슈 |
|---|---:|---:|---|---|---|
| `unit-01/index.html` | 6/4/5/2 | 2/1 | PASS: 상태 오염과 Git 필요성 설명 | PASS | PASS |
| `unit-01/01-python-core.html` | 6/4/3/4 | 14/3 | FAIL: Track A 기초 문법 설명 비약 | PASS | FAIL F02 |
| `unit-01/02-python-design.html` | 6/3/4/2 | 10/2 | FAIL: 리팩터링 보존 주장에 대응 증거 부족 | PASS | FAIL F03 |
| `unit-01/03-git-worktree-pr.html` | 7/1/5/5 | 11/2 | PASS: 용어·worktree·충돌·재현 검증 | PASS | PASS |
| `unit-02/index.html` | 8/17/2/2 | 5/0 | FAIL: 최소 API 코드의 `.env` 설명 오류 | FAIL: 필수 IO 없음 | FAIL F04 |
| `unit-02/01-tokens-and-first-api.html` | 3/12/3/3 | 7/3 | FAIL: 토큰 대체 문자가 사라져 실측과 불일치 | PASS | FAIL F05 |
| `unit-02/02-prompt-engineering.html` | 6/2/5/4 | 4/3 | FAIL: 보존 사실·통제 실험 설명 결함 | PASS | FAIL F06 |
| `unit-02/03-fewshot-structured-output.html` | 3/7/5/3 | 8/2 | FAIL: Pydantic 도입·의미 검증·날짜 누락 사례 | PASS | FAIL F07 |
| `unit-02/04-multiturn-and-settings.html` | 3/7/3/5 | 5/2 | PASS: 정정/이력·토큰·온도 비교 | PASS | PASS (F20 선택 보강) |
| `unit-02/05-streamlit-first-chatbot.html` | 3/3/3/4 | 7/1 | PASS: rerun과 중복 호출의 원인/해법 명확 | PASS | PASS |
| `unit-03/index.html` | 6/4/5/5 | 6/1 | FAIL: 모든 구성요소를 Runnable로 설명 | PASS | FAIL F08 |
| `unit-03/01-lcel-pipeline.html` | 3/8/2/1 | 8/2 | PASS: 블록별 입출력 후 조립 순서 적절 | PASS | PASS (짝 notebook F09 수정 필요) |
| `unit-03/02-pdf-metadata-chunking.html` | 1/2/4/8 | 5/1 | PASS: p.2–3 문제와 해결을 실제 비교 | PASS | PASS |
| `unit-03/03-embeddings-chroma-faiss.html` | 2/8/5/6 | 7/2 | FAIL: 동일 벡터·점수 일치 주장 | PASS | FAIL F10 |
| `unit-03/04-retriever-citation-abstain.html` | 3/3/10/4 | 4/2 | FAIL: 인용 성공 설명이 저장 출력과 불일치 | PASS | FAIL F11 |
| `unit-03/05-reranking-recall-mrr.html` | 3/3/4/4 | 4/1 | FAIL: Recall@K를 Hit@K로 정의 | PASS | FAIL F12 |
| `unit-03/06-streamlit-rag-and-cache.html` | 1/1/5/4 | 4/2 | FAIL: 캐시 절감률·Trace 검증 주장 | PASS | FAIL F13, F14 |

**raw Markdown 판정:** 본문에 실수로 남은 `**...**`/코드펜스는 발견하지 못했다. Unit 01 design의 `**kwargs`는 Python 문법이며, Unit 02 structured-output의 `**카테고리:**`와 ` ```json `은 잘못된 LLM 원문 출력/문제 사례를 의도적으로 보여 주는 `<pre><code>`/`<code>` 안의 내용이다. 이를 마크다운 잔재로 삭제하면 안 된다. 토큰 출력에서 실제로 사라진 문자는 별도 F05다.

### 2.2 Notebooks — 14개 전수

모든 행의 접두사는 `notebooks/`다. 출력/실행 번호/AST/nbformat/error/TODO/맨 끝 실험 섹션은 **모든 행 PASS**다. `초기 import`는 가이드의 `load_course_env, get_data_dir` 둘 다 포함 여부다.

| 파일 | 코드 셀 / 출력 보유 | 초기 import | 추가 실행 | 파일 전체 판정 / 이슈 |
|---|---:|---|---|---|
| `unit-01/01_python_track_a_mutable_and_oop.ipynb` | 6/6 | PASS | 전 셀 재실행 PASS | FAIL F02 (교육 설명) |
| `unit-01/02_python_track_b_patterns_refactoring.ipynb` | 7/7 | PASS | 전 셀 재실행 PASS, 보존 반례 FAIL | FAIL F03 |
| `unit-01/03_git_worktree_and_pr_lab.ipynb` | 7/7 | FAIL | 전 셀 재실행 PASS | FAIL F18만; Git 기능 실습은 PASS |
| `unit-02/01_tokens_transformer_responses_api.ipynb` | 5/5 | PASS | 저장 출력 검사 | FAIL F05 (설명 셀의 빈 문자 표기) |
| `unit-02/02_prompt_design_and_length_control.ipynb` | 7/7 | FAIL | 저장 출력 검사 | FAIL F06, F18 |
| `unit-02/03_fewshot_and_structured_output.ipynb` | 6/6 | FAIL | 저장 출력 + schema 음성 대조 | FAIL F07, F18 |
| `unit-02/04_multiturn_temperature_tokens.ipynb` | 7/7 | FAIL | 저장 출력 검사 | FAIL F18; F20 선택 보강 |
| `unit-02/05_streamlit_chatbot_guide.ipynb` | 6/6 | FAIL | 저장 출력 + 실제 앱 AppTest | FAIL F18만; rerun 설명/실습은 PASS |
| `unit-03/01_langchain_lcel_basics.ipynb` | 6/6 | FAIL | 저장 출력 + parser 로컬 타입 확인 | FAIL F09, F18 |
| `unit-03/02_pdf_metadata_and_chunking.ipynb` | 6/6 | PASS | 전 셀 재실행 PASS | PASS |
| `unit-03/03_embeddings_chroma_vs_faiss.ipynb` | 6/6 | PASS | 저장 출력·실험 코드 대조 | FAIL F10 |
| `unit-03/04_retriever_version_citation_abstain.ipynb` | 5/5 | PASS | 저장 답변/인용 전수 확인 | FAIL F11 |
| `unit-03/05_reranking_and_retrieval_eval.ipynb` | 5/5 | PASS | 지표 함수 반례 재현 | FAIL F12 |
| `unit-03/06_rag_cache_and_first_langsmith_trace.ipynb` | 5/5 | PASS | 저장 캐시/Trace 출력 검사 | FAIL F13, F14 |

오류 output은 없지만 `langchain-community` deprecation 경고(U03-02/03/05) 및 `read_run()` deprecation 경고(U03-06 cell 8)는 있다. **warning을 traceback/error로 오집계하지 않았다.** `read_run()`은 2027년 과정 시점과 직접 충돌하므로 F14에서 수정 대상으로 다룬다.

### 2.3 Apps — 2개

| 파일 | 문법/compile | 실제 import | 실행 검증 | 전체 판정 |
|---|---|---|---|---|
| `apps/unit-02/01_first_chatbot.py` | PASS | PASS | AppTest 초기화·2턴·위젯 rerun·초기화 PASS; incomplete 응답 처리 FAIL | FAIL F17 |
| `apps/unit-03/01_rag_chatbot.py` | PASS | PASS | AppTest 초기화·2턴 PASS; 첫 턴 통계 즉시 표시 FAIL; retrieval은 root trace 밖 | FAIL F15, F16 |

## 3. 커리큘럼·개념 primer 체크리스트

### 3.1 요청에 명시된 주제/실습 대조

| 항목 | 실질적인 구현/학습 증거 | 판정 |
|---|---|---|
| U01 값/타입·문자열/컬렉션·조건/반복·함수·예외·클래스·모듈 | core HTML §1/4, NB01 cells 4/10. 다수 문법이 한 번에 결합되어 기초 학습 단계 부족 | PARTIAL F02 |
| U01 mutable reference / shallow / deep copy | NB01 cell 6: `is`, `id`, 외부·내부 수정, assert | PASS |
| U01 mutable default args / None 해결 | NB01 cell 8: 두 사용자 연속 호출과 독립 검증 | PASS |
| U01 클래스/인스턴스 가변 상태 분리 | NB01 cell 10: A/B 사용자, defensive copy | PASS |
| U01 Strategy/Factory/Adapter/Decorator | NB02 cells 6/8/10 + HTML 각 primer | PASS |
| U01 리팩터링 전후 동작 보존/테스트 | NB02 cell 12의 테스트는 새 구현만 검사; 실제 공백 출력 변경 | FAIL F03 |
| U01 branch/worktree/diff/log/PR/conflict/clean process | NB03 cells 4–12: bare remote, 동시 작업, 실제 충돌·해결·새 프로세스 | PASS, PR은 로컬 시뮬레이션; 실제 GitHub 리뷰 작업은 아님 |
| U02 LLM/Token/Transformer/Self-Attention | index §§1–2, NB01 cells 4/6/8 | PASS 개념 범위, F05 표기 수정 |
| U02 Responses API | NB01 cell 8, app02 create/usage/output_text | PASS; index의 초기화 예제는 F04 |
| U02 프롬프트 5요소 | HTML checklist, NB02 cells 5/6 | PASS 정의; 실험/사실 보존 검증은 F06 |
| U02 원문 고정·조건별 비교 | 독자 비교는 있음. 보존 규칙의 유무 비교와 자료 경계 전후 대조는 없음 | PARTIAL F06 |
| U02 max_output_tokens vs 프롬프트 분량 지시 | NB02 cell 12: incomplete 45 tokens vs completed 57 tokens/94자 | PASS 핵심 차이; 모든 사실 보존 주장은 F06 |
| U02 few-shot / Pydantic / 누락·복수 날짜 | NB03 cells 4/6/8: few-shot, dual date, missing location. **날짜 자체 미기재 입력 없음** | PARTIAL/FAIL F07 |
| U02 멀티턴 정정 / 온도 / 누적 토큰 | NB04 cells 4/5/7/9 | PASS |
| U02 widget rerun 중복 API 호출 점검 | NB05 simulation과 실제 app02 AppTest. 질문1→temp→model→질문2에서 호출수 1→1→1→2 | PASS |
| U03 LangChain/LCEL / 블록별 타입 / invoke/batch/stream | NB01 cells 4/6/8/10 | PASS 실행; F08/F09 설명·출력 수정 |
| U03 PDF metadata/머리글/표/p.2–3 경계 | NB02 cells 4/6/8/10. 재실행: per-page 동시 포함 0, 병합 size650/overlap150에서 576자 통합 청크 | PASS |
| U03 Embedding / Chroma persistence / FAISS | NB03 cells 4/6/8/10/12 | PASS 기본 구현, 동일 벡터 통제 실험은 FAIL F10 |
| U03 v1.0 vs v2.0 citations + abstain | NB04 cells 4/6/8; 7일/14일 및 두 보류 사례는 저장되어 있음 | PARTIAL: 판본 인용 값 실패 F11 |
| U03 Recall@K / MRR@K / Reranker | NB05 cells 4/6/8/10; 후보 누락/순위 밀림 실험 및 리랭커 악화 사례 있음 | FAIL Recall, PASS MRR 계산/실험 구조 F12 |
| U03 3 cache layers + session_state | NB06 cells 3–6, HTML §1, app decorators/state | PASS 구분; 적중률/절감률 설명은 F13 |
| U03 첫 LangSmith trace와 검색/생성 대조 | NB06 cell 8: run id와 server 조회 흔적 있음, status pending, 별도 retrieval 출력 | PARTIAL F14/F15 |
| U03 통합 RAG app / 문서·파라미터 변경 / rerank | app03 선택·청킹·FAISS·FlashRank·후보 출처 패널 구현 | PASS 정적 구성; 실제 API/리랭커 전체 종단 실행은 미실시, F16 |

### 3.2 우선순위 요구: “무엇이고 왜 필요한가?”

| 개념 | 최초/핵심 설명 위치 | 평가 |
|---|---|---|
| LLM | U02 index 29–41 | PASS: 규칙 기반과 생성 원리·환각 연결 |
| Token | U02 index 58–62; lesson01 29–43 | PASS: 숫자 조각/과금/토크나이저 목적 |
| Transformer/Self-Attention | U02 index 65–75 | 기본 입문 PASS. 생성 모델은 미래 토큰을 보지 않는다는 causal mask 한 문장과 “이어쓰기 결과가 내부 attention weight 측정은 아니다” 주석을 보강 권장 |
| Streamlit/Rerun | U02 lesson05 29–40 | PASS: 도구 정의→재실행→지역 변수 소실→session_state 순서 |
| Hallucination | U02 index 41; U03 index 30–39 | HTML PASS; NB03-01 실제 생성 예시는 F09 |
| RAG | U03 index 43–52 | PASS: 왜 필요한지와 색인/검색/생성 구분 |
| LangChain/LCEL | U03 index 77–85; lesson01 31–35 | 필요성 설명 PASS, Runnable 적용 범위의 기술적 오류 F08 |
| Embedding/Vector Store | U03 lesson03 31–43 | PASS: 의미 좌표와 저장·검색의 역할을 분리 |
| Reranker | U03 lesson05 32–41 | PASS: 1차 서류/2차 면접, 질문-문서 쌍과 비용 차이 직관 |
| Pydantic/schema/Optional | U02 lesson03 29–36, 68–87; NB03 cells 5/6 | **얇음**: JSON의 필요성은 설명하지만 Pydantic 자체의 정의, schema와 사실 검증의 차이, `Optional`이 허용하는 값의 직접 예제가 부족. F07 |
| LangSmith/Trace | U03 lesson06 143–147; NB06 cell 7 | **얇음**: 대시보드 도구 정의 없이 환경변수/`run_name`부터 진입. root/child span과 무엇을 진단하는지 작은 도식/예시를 먼저 추가. F14 |
| Python 기본 문법 | U01 core 44–87, 201–230; NB01 cells 3/4/9/10 | **FAIL**: Unit 01 index가 “Python 문법이 처음”인 학습자를 대상으로 지정하지만 기본 문법을 설명 전에 결합. F02 |

## 4. 즉시 수정할 구체적 이슈

우선순위: **P1** = 핵심 학습 목표/정확성 차단, **P2** = 기능·설명·검증의 중요한 결함, **P3** = 작성 규칙/소규모 보완. 각 항목은 현 소스 또는 실행 증거로 확인했다. 재현하지 않은 화면 문제는 별도 후속 검증으로만 적었다.

### F01 — P1 · 정식 커리큘럼 파일이 비어 있음 (공유 문서 소유자)

- 위치: `docs/curriculum.md` **파일 전체(0 bytes, 행 없음)**.
- 영향: “19–52행의 모든 topic/edge/lab covered” 판정 자체가 불가능하다. 목차·본문·다른 계획서로 누락 요건을 추측하면 안 된다.
- 수정: 승인된 원본 커리큘럼을 이 경로에 복원한 뒤, 해당 행별 요구사항과 본 보고서 §3을 일대일 대조한다. 현재 리뷰가 모든 정식 요구사항의 완전성을 보증한다고 표시하지 않는다.

### F02 — P1 · Python 초보 트랙이 기본 문법 설명을 건너뜀

- 위치: `web/pre-mid/unit-01/01-python-core.html:44–87, 201–230`; `notebooks/unit-01/01_python_track_a_mutable_and_oop.ipynb` cells **3–4, 9–10**. 대상 선언은 `web/pre-mid/unit-01/index.html:113`.
- 문제: 첫 기초 예제부터 f-string, dict, `.get()`, 메서드, type annotation, 함수 인자/반환, comprehension, `try/except/else`, `raise`가 겹친다. `if`/`for`/`def` 각각이 무엇이고 어떤 값을 내는지 단독 입출력이 없고, 클래스는 `self`/`__init__`/메서드 호출 관계를 풀이하기 전에 긴 비교 코드로 진입한다. “40시간 핵심 압축” 표시는 설명 공백을 해결하지 않는다.
- 수정: 현재 좋은 3대 상태 오염 실습 앞에 **개념 정의→3–6행 예제→실제 출력→한 값 변경 실험** 순서로 변수/자료형, list vs dict, 조건, 반복, 함수/return, 예외, 클래스/인스턴스/self, 모듈 import를 추가한다. comprehension은 같은 동작의 명시적 for/if를 먼저 보여 준다. 기존 심화 실습은 유지한다.

### F03 — P1 · 리팩터링 전후 보존을 검증하지 않으며 실제 출력이 바뀜

- 위치: `notebooks/unit-01/02_python_track_b_patterns_refactoring.ipynb` cells **4, 6, 11–12**; `web/pre-mid/unit-01/02-python-design.html:166–207, 228–230`.
- 증거: legacy fixed chunker는 공백을 보존하지만 새 `FixedCharChunker.split()`은 `.strip()`하고 빈 청크를 제거한다. 로컬 재현: 입력 `' A '`에서 legacy plain 결과는 `'[1]  A '`, 새 구현은 `'[1] A'`. 기존 JSON도 `count` 키인데 새 formatter는 `chunk_count/avg_chars`를 내므로 기존 json 출력 계약 역시 보존하지 않는다.
- 문제: `run_existing_regression_tests()`는 **새 구현에만** `startswith`와 `[2]` 존재를 검사한다. legacy 결과와 비교하지 않고 “기존 회귀 테스트 100%”를 증명했다고 쓰고 있다.
- 수정: legacy fixed/sentence × plain/json 각 계약에 대한 완전한 expected 결과와 공백/빈 입력 사례를 먼저 고정한다. 같은 기준을 새 구현에도 적용해 동일성을 확인한다. JSON 요약이 새 기능이면 기존 JSON formatter를 보존하고 새 profile로 분리한다. HTML에서도 “기존 동작 보존”과 “기능 확장”의 증거를 나누어 보여 준다.

### F04 — P2 · Unit 02 도입의 첫 실행 예제와 필수 IO 카드 누락

- 위치: `web/pre-mid/unit-02/index.html:112–123`, 파일 전체 `.io-grid` **0개**.
- 문제: `client = OpenAI()  # .env의 OPENAI_API_KEY를 자동으로 읽습니다.`는 오해를 만든다. SDK는 이미 로드된 환경변수를 쓰며 이 예제 자체는 `.env`를 로드하지 않는다. 뒤 lesson01의 `load_course_env()`와도 다르다. 작성 가이드가 요구하는 입력↔출력 카드도 이 파일만 없다.
- 수정: `from langchain_lecture import load_course_env; load_course_env()`를 constructor 전에 넣고 설명을 “load_course_env가 .env를 읽고 SDK가 환경변수를 사용”으로 고친다. 같은 호출의 `instructions/input`과 `output_text/usage`를 `.io-grid` 두 패널로 대조한다.

### F05 — P2 · 토큰화 출력의 replacement character가 지워짐

- 위치: `web/pre-mid/unit-02/01-tokens-and-first-api.html:73,83`; `notebooks/unit-02/01_tokens_transformer_responses_api.ipynb` **cell 5**.
- 증거: notebook cell 4 실제 출력은 `['토', '스', '�', '�', '�', '크', ...]`인데 HTML은 `['토', '스', '', '', '', '크', ...]`; 설명도 `<code></code>`와 빈 backticks다.
- 수정: `�`를 HTML에는 `&#xfffd;`, 마크다운에는 `U+FFFD (�)`로 명시하거나 byte hex 표현을 병기한다. 토큰이 빈 문자열이라고 학습되지 않게 한다. 출력의 글자·어절·토큰 수 자체는 저장 결과와 일치한다.

### F06 — P2 · 프롬프트 보존/통제 실험이 완결되지 않음

- 위치: `web/pre-mid/unit-02/02-prompt-engineering.html:105–141,165–172`; `notebooks/unit-02/02_prompt_design_and_length_control.ipynb` **cells 6–10, 12–13**.
- 증거: 5요소 출력(cell 6)은 ATM 건당 3달러를 누락한다. HTML 99행은 이 실패를 잘 지적하지만 notebook은 오류 해석/검증 없이 다음 절로 넘어간다. 독자 비교는 있지만 **보존 사실 규칙만 바꾸는 대조 실험은 없고**, 자료 경계 실험도 guarded 호출 하나뿐이라 before/after 비교가 아니다. Case 2 HTML 172행은 “핵심 숫자를 모두 담은”이라고 하지만 출력에는 1.2%와 3달러가 없다.
- 수정: 고정 원문/모델/온도에서 (a) 보존 규칙 off/on, (b) 자료 경계 off/on을 각각 한 조건만 바꾸어 실행한다. 필수 숫자·예외 체크 결과도 출력하고 현재 ATM 누락을 실패 사례로 설명한다. 94자 요약은 “선택한 3가지 핵심만 보존, 수수료/ATM 예외는 생략”으로 정확히 표현하거나 전체 필수 사실을 보존하는 결과로 바꾼다.

### F07 — P1 · 구조화 출력의 schema 통과를 사실/업무 검증으로 취급

- 위치: `web/pre-mid/unit-02/03-fewshot-structured-output.html:35–36,68–96,98–148,158–178`; `notebooks/unit-02/03_fewshot_and_structured_output.ipynb` **cells 1,5–10,12**.
- 증거 1: cell 6은 “원문에 없는 연도 추가 금지”인데 cell 8 출력은 `2023-10-20`/`2023-10-25`다. 이를 cell 10이 “캘린더 등록 완료”로 처리한다. 저장 출력이 오래됐든 모델이 규칙을 어겼든 현재 교재의 성공 검증은 성립하지 않는다.
- 증거 2: 로컬에서 `MeetingSchedule(title='시험', date=None, time=None, location=None, needs_clarification=False)`가 유효한 Pydantic 객체로 생성되고, handler가 `등록 완료 ... None None @ None`을 반환했다. 설명만 있는 field description은 필드 간 제약을 실행하지 않는다.
- 증거 3: dual-date와 missing-location은 있으나 **“금요일 같은 표현도 없이 날짜 자체가 빠진 입력”** 테스트는 없다. `follow_up_question` 검증 완료라고 출력하지만 실제 assert는 질문의 존재/해당 누락 항목을 검사하지 않는다.
- 수정: 먼저 “Pydantic = Python 데이터 타입/구조 검증 도구, schema 준수 ≠ 사실 정확성”을 설명하고 로컬 유효/무효 객체 예제부터 둔다. 원문 날짜 보존 또는 명시한 기준일/연도 해석 정책을 정한다. `date/time/location`, 복수 후보, follow-up 유무를 Python validator/handler에서 검증한다. 날짜 누락·복수 날짜·장소 누락·추정 연도·서로 모순된 필드 반례를 추가한다. `output_parsed is None`/refusal/incomplete도 분기하고 “100%” 표현을 조건부로 고친다. 실제 캘린더 API를 호출하지 않으므로 “등록 준비 완료(모의 처리)”라고 표시한다.
- 참고: [OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)는 refusal/incomplete 처리와 구조화 결과에도 의미 오류가 남을 수 있음을 명시한다.

### F08 — P2 · LangChain 구성요소 전부가 Runnable이라는 잘못된 mental model

- 위치: `web/pre-mid/unit-03/index.html:79–85`.
- 문제: PDF loader, splitter, embedding, vector store까지 “모두 Runnable 규격으로 통일”이라고 설명한다. 설치된 `PyPDFLoader`와 `RecursiveCharacterTextSplitter`를 직접 확인하면 `.invoke`가 없다. 학생이 `loader | splitter`를 곧바로 연결하려 하면 실패한다.
- 수정: loader `.load()`, splitter `.split_documents()`, embedding `.embed_documents()` 등의 **색인 단계 API**와, prompt/model/parser/retriever의 **Runnable 실행 체인**을 구분한다. 일반 함수를 체인에 넣을 때 `RunnableLambda`로 감싼다는 연결 예제를 넣는다.

### F09 — P2 · LCEL 실습의 모델 출력이 잘못된 개념을 가르침

- 위치: `notebooks/unit-03/01_langchain_lcel_basics.ipynb` **cell 8 출력**, **cell 6 타입 출력**.
- 증거: `concept='환각(Hallucination)'` 스트리밍 예시는 AI의 근거 없는 생성이 아니라 “실제로 존재하지 않는 것을 보고 듣거나 느끼는 경험…꿈”이라는 일반적 의미를 출력한다. 바로 앞 chunking 출력도 검색용 문서 분할보다 전화번호 암기 설명에 치우친다. 출력이 있는 것만으로 개념 설명이 맞는 것은 아니다.
- 수정: system/human prompt에 “LLM/RAG 시스템에서의 의미”를 명시하고 저장 출력을 재생성·검수한다. 또는 이 출력을 모호한 prompt의 실패 사례로 표시하고 corrected output을 붙인다. cell 6 실제 타입 `TextAccessor`는 로컬 확인상 `isinstance(..., str)==True`이므로 오류가 아니며 “현재 버전은 str 하위 타입”을 한 줄 설명해 표의 `str`과 연결한다.

### F10 — P2 · Chroma/FAISS 비교가 동일 문서 벡터를 재사용하지 않음

- 위치: `notebooks/unit-03/03_embeddings_chroma_vs_faiss.ipynb` **cells 6,9–10**; `web/pre-mid/unit-03/03-embeddings-chroma-faiss.html:149–173`.
- 증거: Chroma와 FAISS 각각 `from_documents(chunks, embeddings)`를 호출해 문서 임베딩을 두 번 계산한다. 질의 벡터만 한 번 재사용한다. 저장 점수도 rank2가 **1.1294 vs 1.1299**인데 HTML은 “소수점 수준까지 완벽히 일치”라고 말한다.
- 수정: 문서 벡터를 한 번 계산한 뒤 양쪽 인덱스에 같은 배열/청크 id를 넣는다. 순위 일치와 거리 오차 허용치를 별도로 검사하고, HNSW 근사 검색 vs FAISS 기본 인덱스라는 한계도 설명한다. 현재 결과를 유지한다면 “같은 모델로 별도 생성한 벡터, 이 실행에서는 Top-3 순위 일치”로 주장 범위를 줄인다. 초기 색인/저장과 다음 실행의 load-only 절차도 분리해 전체 Run All마다 삭제·재임베딩되는 코드와 “다음 실행 비용 0” 설명을 혼동하지 않게 한다.

### F11 — P1 · 필수 판본 인용 값이 실제 답변에 없음

- 위치: `notebooks/unit-03/04_retriever_version_citation_abstain.ipynb` **cell 6 prompt/출력, cell 10 출력**; `web/pre-mid/unit-03/04-retriever-citation-abstain.html:89–123,139`.
- 증거: Q01/Q02/Q03 및 B200 저장 답변은 `[출처: voicenote_...pdf, 판본, 1쪽]`처럼 **리터럴 단어 `판본`**을 출력한다. 요구된 `v1.0`/`v2.0` 값이 아니다. HTML은 이를 판본·쪽수 인용 성공으로 서술하며 오류를 노출하지 않는다.
- 수정: 프롬프트에 실제 예시 `[출처: voicenote_a100_manual_v2.pdf, v2.0, 1쪽]`와 placeholder 치환 규칙을 넣고, 최종 인용의 `(source_file, version, page_num)`를 검색 metadata와 대조하는 검증을 추가한다. 누락 판본을 성공 처리하지 않는다. Q01/02/03/B200을 재실행하여 HTML 표와 저장 출력 모두 갱신한다. 7일/14일, 유상 전환, Q07/Q08 보류 내용 자체는 확인됐다.

### F12 — P1 · Recall@K가 실제로는 Hit@K이며 복수 정답 페이지 누락을 숨김

- 위치: `notebooks/unit-03/05_reranking_and_retrieval_eval.ipynb` **cells 3–4,6,10**; `web/pre-mid/unit-03/05-reranking-recall-mrr.html:67–74,176–190`.
- 증거: `recall_at_k()`는 첫 정답이 있으면 무조건 1.0을 반환한다. 데이터셋 Q03은 `expected_pages=[2,3]`, Q04는 `[1,2]`다. 로컬 반례에서 p2만 검색해도 `Recall@1=1.0`으로 표시됐다. 페이지 단위 recall이면 정답 2개 중 1개이므로 0.5다. p2 원칙만 가져오고 p3 침수 예외를 놓쳐도 만점이 되어 이 단원 핵심 실패를 가린다.
- 수정: 지금 함수는 `hit_at_k`로 이름을 바꾸고, 별도로 `len(unique_retrieved_expected_pages) / len(expected_pages)`의 Recall@K를 구현한다(평가 단위를 페이지로 명시하고 중복 청크는 중복 계산 금지). p2만/p3만/둘 다/같은 페이지 중복/잘못된 문서 반례로 검증한다. **Recall 요구가 있으므로 단순 rename만으로 완료하지 않는다.** MRR은 첫 relevant rank의 역수를 문항 평균하는 현재 방식이 맞다. 결과 표를 새 Recall로 다시 계산한다. 실제 문단에 정답 사실이 있는지까지 평가하려면 향후 정답 chunk id/필수 근거 단위를 명시한다.
- 참고: [scikit-learn recall 정의](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.recall_score.html)는 전체 정답 중 찾은 정답의 비율이다.

### F13 — P2 · 캐시 적중 토큰 비율을 비용 절감률로 표시

- 위치: `web/pre-mid/unit-03/06-streamlit-rag-and-cache.html:85–108`; `notebooks/unit-03/06_rag_cache_and_first_langsmith_trace.ipynb` **cells 3–5**.
- 증거: `2432/2545 ≈ 95.6%`는 **입력 토큰 중 cache-read로 처리된 비중**이다. HTML의 “95.6% 캐시 절감!”은 토큰/비용이 그만큼 사라졌다는 오해를 만든다. 캐시 토큰도 모델별 할인 단가로 청구되며 output 비용도 별도다. 두 번 호출하면 반드시 `0 → 1024+`가 된다는 notebook 설명도 실험 한 번의 결과를 보장처럼 쓴다.
- 수정: “입력 토큰 캐시 적중 비율 95.6%”로 고친다. 비용 비교는 해당 모델의 일반/캐시 입력 단가와 output 단가를 각각 곱해 보여 주거나 이 레슨에서는 적중률만 보고한다. 첫/두 번째 호출 모두 hit/miss가 가능함을 설명하고 관찰값과 보장을 구분한다. 2회 시간 측정으로 캐시가 지연 감소의 유일 원인이라고 단정하지 않는다.
- 참고: [OpenAI Prompt Caching](https://developers.openai.com/api/docs/guides/prompt-caching)는 cache-hit rate와 실제 token-rate 기반 비용 계산을 구분한다.

### F14 — P2 · 첫 Trace의 완료/child 근거 확인이 증명되지 않음 + 2027 API 경고

- 위치: `notebooks/unit-03/06_rag_cache_and_first_langsmith_trace.ipynb` **cells 7–8**; `web/pre-mid/unit-03/06-streamlit-rag-and-cache.html:143–167`.
- 증거: 저장된 server 조회는 `상태: pending | 총 토큰: 1141`이며 완료 시각/지연 출력이 없다. 화면에 보여 준 `retrieved_for_check`는 `rag_chain.invoke()` **이전에 따로 실행한 검색**이라 그 root run의 child retriever output을 조회한 증거가 아니다. `read_run()` 경고는 **2027-01-31 이후 제거 예정**이라고 출력되어 2027 과정에 적절하지 않다.
- 수정: LangSmith를 “검색·프롬프트·생성의 입력/출력/시간을 남기는 실행 기록 도구”, trace를 root와 child 실행 묶음으로 먼저 설명한다. 설치 SDK가 제공하는 최신 `client.runs.retrieve()` 경로를 확인해 사용하고, flush/완료 대기 후 같은 run id의 terminal status·root input/output·retriever child output을 조회한다. 별도 재검색 결과가 아닌 실제 child 근거와 최종 답변을 대조해 저장한다. 업로드가 pending/실패하면 검증 미완료로 표시한다.

### F15 — P2 · RAG 앱의 Run ID에는 검색·재정렬 단계가 포함되지 않음

- 위치: `apps/unit-03/01_rag_chatbot.py:296–327`.
- 증거: `retrieve_documents(...)`는 먼저 일반 함수로 실행되고, `run_id`는 뒤의 `(prompt | llm).invoke(...)`에만 붙는다. 따라서 표시된 `unit03_streamlit_rag_turn` root trace 아래에서 retriever/reranker의 순위/시간을 추적할 수 없다. notebook의 RAG chain과 앱 구조가 다르다.
- 수정: 검색→선택적 재정렬→근거 조립→생성을 하나의 LCEL root 또는 `@traceable` root 함수로 감싼다. child 검색/리랭커 결과에 source/version/page 및 순위를 남긴다. 앱에 표시된 run id에서 검색과 생성 양쪽 child가 실제로 조회되는 것을 검증한다.

### F16 — P2 · RAG 첫 답변 뒤 토큰/Run ID UI가 한 턴 늦음

- 위치: `apps/unit-03/01_rag_chatbot.py:242–247,330–357`.
- 재현: AppTest에서 첫 답변 생성 후 `session_state['last_usage']`에는 값이 있지만 `at.metric`은 **빈 목록**이었다. 다음 입력 rerun에서야 이전 결과 metric이 생긴다. sidebar 렌더가 상태 갱신보다 먼저 수행되고 마지막에 rerun/placeholder update가 없기 때문이다.
- 수정: 통계 패널용 placeholder를 만들고 응답 이후 갱신하거나, 답변을 state에 저장한 뒤 안전한 `st.rerun()`을 수행한다. 첫 답변 직후 입력 토큰/cache-read/current Run ID가 보이고 rerun이 중복 호출을 만들지 않는지 확인한다.

### F17 — P2 · 첫 챗봇이 incomplete 응답을 정상 완성 답변으로 저장

- 위치: `apps/unit-02/01_first_chatbot.py:189–224`.
- 재현: `status='incomplete'`, `incomplete_details.reason='max_output_tokens'`, `output_text='답변이 중간에'`인 로컬 API 대역으로 AppTest 실행. warning/error **0건**, 잘린 assistant 문장이 그대로 대화에 저장됐다. 앞 lesson02가 가르친 `response.status` 점검이 통합 앱에 적용되지 않았다.
- 수정: 응답 status/incomplete reason을 검사하고 잘림을 사용자에게 표시한다. 부분 답변을 보존할 경우 완료 답변과 구별하는 metadata를 남기고, 토큰 한도 조정·명시적 재요청 흐름을 안내한다. 자동 무한 재호출은 피한다. 정상 응답의 temp/model rerun 중복 호출 방지는 이미 통과했다.

### F18 — P3 · 공통 bootstrap import 규칙 6개 미준수

- 위치: 다음 notebook 모두 **cell 2**: `unit-01/03_git_worktree_and_pr_lab.ipynb`; `unit-02/02_prompt_design_and_length_control.ipynb`; `unit-02/03_fewshot_and_structured_output.ipynb`; `unit-02/04_multiturn_temperature_tokens.ipynb`; `unit-02/05_streamlit_chatbot_guide.ipynb`; `unit-03/01_langchain_lcel_basics.ipynb`.
- 문제: `ROOT = load_course_env()`는 있으나 가이드 §3.1의 `from langchain_lecture import load_course_env, get_data_dir` 중 `get_data_dir`가 없다. 실행 장애는 아니지만 “모든 노트북 첫 코드 셀”이라는 명시 규칙과 다르다.
- 수정: 해당 6개 첫 셀 import를 통일한다. 사용하지 않는 helper import를 의도적으로 생략하는 정책이라면 공유 가이드를 먼저 일관되게 조정하고 예외를 명시한다.

### F19 — RESOLVED DURING REVIEW · 공유 sidebar 대상 파일 4개가 검토 도중 완성됨

- 위치: `web/assets/js/app.js:71–74`. 중간 검사 시 `web/pre-mid/unit-06/`에는 `index.html`만 있었다.
- 누락 대상: `01-failure-trace-debugging.html`, `02-dataset-and-baseline.html`, `03-controlled-experiment.html`, `04-ship-decision-regression.html`.
- 중간 영향: JS가 모든 페이지에 위 링크를 삽입해 당시에는 sidebar 링크 4개가 끊겼다. 그러나 **보고서 최종 검사에서 위 4개 파일이 모두 생성된 것을 확인**했다. 이 리뷰가 파일을 만든 것은 아니다.
- 최종 판정: 공유 `app.js`의 모든 nav 목적지 파일 존재 검사 **PASS**, 현재 수정 요청 없음. 다른 워커가 동시에 작성하는 작업 트리였으므로 중간 실패를 최종 미해결 결함으로 집계하지 않는다. 실제 브라우저 클릭/응답은 여전히 미확인이다.

### F20 — P3 · 선택 보강: 초보자가 일반화하기 쉬운 표현/edge case

- `web/pre-mid/unit-02/04-multiturn-and-settings.html:25–32`, 짝 notebook cell 1: 이 레슨은 **수동으로 history를 매번 보내는 방식**이다. 이를 OpenAI API가 어떤 방식으로도 대화 상태를 연결할 수 없다는 뜻으로 쓰지 말고 현재 예제의 상태 관리 범위로 한정한다.
- 같은 notebook **cell 11** `recent_turns`: `max_turns=0`이면 `messages[-0:]`로 전체 이력이 반환된다. 양의 정수만 허용하는 guard 또는 0의 명시적 의미를 넣는다. HTML 221행의 “1턴만 남기면 12명을 잊는지” 실험은 현재 마지막 턴 질문에도 `12명`이 남아 있어 이 사실의 망각 검증이 안 된다. 마지막 N턴에는 없는 고유 사실로 실험을 바꾼다.
- `apps/unit-02/01_first_chatbot.py:106`: low temperature를 “사실적인 답변”이라고 안내하는 tooltip은 lesson04의 “낮은 온도도 틀린 답을 낼 수 있음” 설명과 맞춘다. “표현 변동이 줄어드는 경향, 사실 정확성 보장 아님”이 적절하다.

## 5. 검증 로그와 수정 후 재검토 기준

### 실제 수행한 핵심 검증

| 검증 | 관찰 결과 |
|---|---|
| 지정 Python으로 notebook JSON/nbformat/AST/outputs 검사 | 14 notebooks / 84 code cells, 출력 누락 0, execution_count 누락 0, error/ename/traceback 0, TODO 0 |
| Unit 01 전체 코드 재실행 | 3/3 통과. Git 명령은 `TemporaryDirectory`의 local bare remote에서 실행 |
| Unit 03-02 PDF 경계 실험 재실행 | per-page: 동시 포함 0; merged: size650/overlap150에서 576자 p2+p3 포함 |
| 리팩터링 보존 반례 | `' A '` → legacy `'[1]  A '` vs new `'[1] A'` |
| Pydantic 논리 반례 | date/time/location 모두 None + clarification=False가 등록 완료 분기로 통과 |
| Recall 반례 | 정답 pages=[2,3], 검색 p2 하나 → 현재 함수 1.0, page recall은 0.5 |
| App02 실제 Streamlit AppTest, API만 대역 | 최초 calls0; 질문1 calls1; temp/model 변경 뒤 calls1; 질문2 calls2 및 roles=user/assistant/user; reset 후 calls2, state count0/messages0 |
| App02 incomplete 대역 | 잘린 답변을 경고 없이 저장, F17 재현 |
| App03 실제 Streamlit AppTest, 외부 서비스 대역 | 초기·질문 2건 exception0; 첫 턴 last_usage 있음/metric 없음, F16 재현 |
| HTML parser + assets + app.js mapping | 17/17 body/자체 링크 PASS; 6 SVG XML PASS; global nav 중간 missing4→최종 missing0; IO 누락 1 |
| CUA 브라우저 검증 시도 | browser access host unavailable; 화면 검증 미완료 |

### 수정 완료 조건

1. 정식 curriculum을 복원하고 19–52행의 모든 세부 항목에 대응 HTML/노트북 셀을 적는다. 현재 표에 없는 추가 요건이 발견되면 포함한다.
2. F02/F03/F07/F11/F12의 학습·정확성 문제를 우선 수정한다. 수정된 notebook은 새 커널로 실행해 **코드와 저장 출력이 같은 개정본**임을 확인한다.
3. F04–F18의 관련 HTML·notebook·app을 함께 수정해 설명/출력/실제 동작의 불일치를 없앤다. 출력 존재만으로 성공 판정하지 않는다.
4. 실제 OpenAI/검색/FlashRank/LangSmith를 사용하는 종단 검증은 작성자 실행 환경에서 수행하고, 판본 인용·보류·필수 페이지 회수·완료 trace를 확인한다. 본 리뷰의 mocked AppTest를 API 품질 검증으로 대체하지 않는다.
5. browser host 복구 후 **17개 HTML 모두** desktop/mobile, light/dark, 입출력 카드/긴 코드/표/SVG/하이라이트, sidebar current/prev/next, 복사/완료 버튼을 확인한다. 특히 공유 CSS `web/assets/css/style.css:544`의 `.io-grid` 최소 열 폭 290px는 320px viewport에서 본문 좌우 20px padding을 제외한 280px보다 크므로 가로 넘침 후보이며, 긴 notebook badge도 실측해야 한다. 이것은 현재 스크린샷으로 확인한 결함이 아니라 후속 검사 항목이다.
6. 공유 sidebar의 Unit 06 대상 파일 4개는 최종 검사 시 존재한다. 통합 배포 시 실제 페이지 로드까지 확인한다.

이 보고서는 교재를 직접 수정하는 작업을 수행하지 않았으며, 수정과 최종 브라우저/정식 커리큘럼 재검증은 다음 단계에 남아 있다.
