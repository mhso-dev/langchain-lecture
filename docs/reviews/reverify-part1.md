# Units 01–03 재검증 결과

2026-11-27 최종 재검증 (KST) · 기준 리뷰: `docs/reviews/review-part1.md` · HEAD `45f6a6e` + 현재 untracked 교재. 셀 번호는 마크다운을 포함한 **1-based 전체 셀 번호**다.

**최종 판정: PASS — F01–F20 모두 20/20 PASS.** 이전 5개 잔여 항목의 반례를 다시 실행해 해소를 확인했고 나머지 항목에서도 회귀를 발견하지 못했다. 이 판정은 아래에 명시한 오프라인 실행·저장 출력·소스 구조 검사 범위에 해당하며, 실제 브라우저 및 신규 외부 API 종단 검증까지 의미하지 않는다. 수정한 파일은 이 보고서뿐이다.

## F01–F20 전수 판정

| 항목 | 판정 | 재검증 근거 |
|---|---|---|
| F01 커리큘럼 복원·정합성 | **PASS** | 25,434 bytes / 195행, 19–52행과 레슨별 대응 확인. L46 새 프로세스 재로딩 통과, L48 `expected_chunk_ids` 평가 추가, L51 질문·정답 쪽수·색인 버전 매니페스트 존재 및 임시 경로 재생성 결과 완전 일치. |
| F02 초보 Python 5단계 | **PASS** | U01-01 HTML §1-1~1-5 / NB cells 3–12에 개념→예제→출력, 명시적 for/if→comprehension, def/return, 예외, self/init/import 설명. HTML 마지막 실험에서 값 변경 안내. 상태 격리 3대 실습 포함 전체 10개 코드 셀 재실행 성공. |
| F03 리팩터링 계약·정렬·포매터 | **PASS** | U01-02 NB cells 12/14: 같은 `assert_contract`를 legacy/refactored 양쪽에 적용, 16개 조합 교차 대조, 확장 후 재검증. 독립적으로 공백·빈 문자열·개행·경계 길이·한글 등 28개 조합 완전 일치 확인. `SortByScore`↔`SortByNewestVersion`, 새 Markdown/JSON 포매터 실행·출력 및 수정 위치 비교 설명 존재. |
| F04 U02 도입 환경·IO | **PASS** | `unit-02/index.html`에 `load_course_env()` 선행 호출 및 환경변수 설명, `.io-grid` 1개 확인. |
| F05 토큰 대체 문자 | **PASS** | HTML의 U+FFFD 표기 및 NB cell 4 byte/hex 예제 확인. tiktoken 로컬 재실행에서 분리 byte를 합쳐 `뱅` 복원하는 assertion 통과. 빈 문자열로 설명하지 않음. |
| F06 보존·경계 통제 실험 | **PASS** | U02-02 NB cells 10/12의 저장 답변을 로컬 대역으로 재입력해 원래 assertions 실행. 보존 OFF 3/5→ON 5/5, 모델·온도·원문 고정 및 보존 지시만 추가 확인. 경계 OFF/ON은 동일 원문·질문에 태그/근거 제한을 적용하고 배송 기간 추측→보류 비교. ATM 누락과 짧은 요약의 선택적 사실 보존을 명시. 신규 API 생성 검증은 아님. |
| F07 Pydantic·의미 검증 | **PASS** | primer·기준일·missing-date/dual-date/missing-location 유지. 원본 cell 6의 6종 로컬 검사와 독립 반례 재실행: 모든 필드가 있어도 True+None/빈 문자열/공백 질문 및 False+실제 질문을 차단. False+빈 질문은 None으로 정규화. refusal/incomplete/None 분기도 회귀 통과. |
| F08 Indexing vs Runnable | **PASS** | U03 index가 load/split/embed 색인 API와 prompt/model/parser/retriever를 구분하고 RunnableLambda 예시 제공. 설치 클래스에서 loader/splitter의 invoke 부재도 확인. |
| F09 LCEL 환각 설명 | **PASS** | U03-01 NB cells 6/8에서 LLM/RAG 맥락 고정 및 실제 저장 스트림이 LLM의 없는 사실 생성으로 설명. `TextAccessor`를 str 하위 타입으로 설명; 설치 parser 결과 `isinstance(..., str)` 재확인. |
| F10 동일 벡터·재로딩 | **PASS** | 별도 Python 프로세스에서 원본 NB cells 2+8만 실행해 저장 청크 12개·metadata 복원. `chunks/doc_vectors` 미정의 상태에서 성공하고 embed_documents/embed_query 호출 시 실패하도록 한 대역도 호출되지 않음. 실제 Chroma/FAISS의 공유 벡터 비교는 문서 1회·질의 1회·동일 순위·거리 오차 0으로 재통과. |
| F11 실제 판본 인용 | **PASS** | 원본 검증기의 정상/리터럴 혼합/단독 리터럴/누락/오판본 검사와 추가 혼합 오쪽수·오문서·닫히지 않은 인용을 재검증. 모든 블록 검사로 이전 우회가 차단됨. 저장 Q01 v2.0/1쪽, Q02 v1.0/1쪽, Q03 v2.0/3쪽을 검색 metadata와 대조 통과; B200 v2.0/1쪽 및 Q07 보류도 유지. |
| F12 Recall@K vs Hit@K | **PASS** | 문단 ID Recall을 주 지표로 추가하고 정확한 `page_recall_at_k`를 보존. 원본 반례 재실행: Q03 p2/p3 단독·중복=.5, 둘 다=1, 오판본=0; Hit와 구분. Q06 같은 페이지의 정답 문단 2개 중 하나는 Page-Recall=1, Chunk-Recall=.5. HTML/저장 결과표 모두 새 문단 지표와 일치. |
| F13 캐시 적중률 | **PASS** | HTML/NB에 적중률≠비용 절감률, 첫 호출 hit/둘째 miss 가능, 지연 시간 단정 금지 명시. 교재의 참고 단가를 사용한 계산 재실행: 2432/2547=95.5% vs 총 비용 감소 44.1%. 단가의 현재성 검증은 이번 범위 아님. |
| F14 완료 Trace·child 검증 | **PASS** | 원본 `evaluate_trace_completeness`의 정상 1건/실패 7건 및 실제 polling 부분에 root success+children=[] 대역을 적용해 AssertionError와 성공 문구 부재 확인. root 성공·입출력·완료 retriever 문서 출력이 모두 필수. 새 저장 run `f41f26d5-25a0-489f-bb99-833164fba395`는 success/1.45초/1194토큰, root I/O와 retriever success/근거 4건을 포함하며 read_run 경고 없음. |
| F15 앱 단일 root trace | **PASS** | 원본 `run_rag_turn`/`retrieve_documents`를 유지하고 외부 모델·검색·리랭커만 대역 처리. LangSmith `tracing_context(enabled='local')`에서 기본/리랭크 두 경로 모두 지정 root ID 아래 retriever, prompt, llm child 및 같은 trace_id 확인. 후보 source/version/page/rank 보존. 서버 업로드 검증은 아님. |
| F16 첫 턴 sidebar | **PASS** | 실제 앱 소스를 메모리에서 실행한 AppTest: 첫 답변 즉시 sidebar 입력 123/cache-read 64 및 현재 Run ID 표시. toggle rerun에서 호출 1회 유지, 다음 질문에서 2회·새 Run ID. |
| F17 incomplete 경고 | **PASS** | 원본 U02 앱 AppTest + incomplete API 대역: 경고 1개, partial 답변의 status/reason metadata 보존. 온도·모델 변경 추가 호출 0, 두 번째 질문 호출 증가 1, 초기화 후 호출 증가 0. |
| F18 공통 bootstrap | **PASS** | 14/14 notebook 첫 코드 셀에 `load_course_env`, `get_data_dir` import 존재. |
| F19 공유 sidebar 링크 | **PASS** | app.js nav 38개 목적지 모두 존재. U06의 기존 누락 4개 포함. 실제 브라우저 클릭 검증은 수행하지 않음. |
| F20 상태 설명·윈도우·온도 | **PASS** | 수동 history 방식으로 설명 한정, 1턴 전용 예산 25만원으로 망각 실험 변경. `recent_turns(...,0)==[]`, 음수 ValueError 로컬 재실행 통과. 앱 tooltip에 낮은 온도도 사실 정확성을 보장하지 않는다고 명시. |

## 커리큘럼 19–52행 대응

`Uxx-yy`는 해당 unit의 번호가 같은 HTML/노트북 짝이다. 14개 레슨은 모두 하나의 노트북과 연결되어 있고, 추가 HTML 3개는 각 Unit index다. 문서의 빈 행·표 머리글은 별도 학습 요구가 아니다.

| curriculum 행 | HTML 대응 | notebook 대응(전체 셀) | 확인 결과 |
|---|---|---|---|
| 19, 23, 28 | U01 index + 01-python-core | U01-01 cells 3–20 | A/B 선택 및 40+16시간 편성, 5단계와 상태 격리 대응 |
| 24, 28 | U01 02-python-design | U01-02 cells 3–16 | 4패턴·동일 계약·정렬·포매터 대응; legacy 수정 위치는 설명 비교임 |
| 25 | U01 03-git-worktree-pr §§1–2 | U01-03 cells 4–8 | 두 폴더·WIP 보존·diff/log/선별 커밋 재실행 |
| 26 | 같은 HTML §§3–5 | U01-03 cells 9–12 | GitHub PR/리뷰 절차 설명 + 로컬 충돌/동료 clone/새 프로세스 재현; 실제 GitHub PR·동료 리뷰 실행 증거는 아님 |
| 30, 34 | U02 index + 01-tokens-and-first-api | U02-01 cells 3–10 | token/문맥/attention 도식/Responses I/O 대응 |
| 35 | U02 02-prompt-engineering | U02-02 cells 3–16 | 5요소·독자/보존/경계 통제·출력 한도 대비 대응 |
| 36 | U02 03-fewshot-structured-output | U02-03 cells 3–14 | 예시·필드·dual-date/missing-location/missing-date 대응; 양방향 clarification 검증 재통과 |
| 37 | U02 04-multiturn-and-settings | U02-04 cells 3–13 | 정정/history 비교·온도 반복·토큰·윈도우 대응 |
| 38 | U02 05-streamlit-first-chatbot | U02-05 cells 3–11 + app02 | rerun·후속 질문·초기화·중복 호출 검사 대응 |
| 40, 44 | U03 index + 01-lcel-pipeline | U03-01 cells 3–12 | 개별 블록→LCEL·SDK 설정 대응 |
| 45 | U03 02-pdf-metadata-chunking | U03-02 cells 3–12 | metadata/머리글/표/2–3쪽 병합·분할 비교 재실행 |
| 46 | U03 03-embeddings-chroma-faiss | U03-03 cells 3–14 | 공유 벡터 비교 및 원본 cells 2+8 새 프로세스 재로딩 PASS |
| 47 | U03 04-retriever-citation-abstain | U03-04 cells 3–10 | 구판 7일/개정판 14일·실제 판본 인용·보류 대응; 모든 인용 블록 검증 재통과 |
| 48 | U03 05-reranking-recall-mrr | U03-05 cells 3–10 | `expected_chunk_ids` 기반 Recall/Hit/MRR과 보조 Page-Recall을 함께 제공. 300/50 설정의 실제 17청크에 정답 ID 매핑·검증, HTML 결과표 일치 |
| 49 | U03 06-streamlit-rag-and-cache | U03-06 cells 3–6 + app03 | PDF/청킹 캐시 키·기본/재정렬·후보 패널·3종 캐시/개인 history 대응 |
| 51 | 같은 HTML trace 절 | U03-06 cells 7–12 + U03-05 cell 2 | 동일 trace 근거/답변 검증 및 cells 9–10의 `data/eval/unit03_baseline_manifest.json` 보관 실습. index_version·embedding_model·420/90 설정·12청크·PDF 판본·12문항/정답 쪽수/정답 ID를 저장·재로딩 검증 |

## 이전 5개 FAIL의 종료 근거

| 항목 | 이전 반례 | 최종 재실행 결과 |
|---|---|---|
| F01 | L46 reload 실패, L48 페이지 평가만 존재, L51 색인 버전 보관 부재 | 독립 reload 통과, 문단 ID 평가 및 12문항 기준선 manifest 제공. 원본 생성 셀을 임시 디렉터리에서 실행한 JSON이 저장본과 완전히 같음 |
| F07 | 필수 필드가 모두 채워진 True+질문 없음, False+질문 있음 객체 통과 | 두 방향 모두 ValidationError; None/빈 문자열/공백도 독립 검사 |
| F10 | cell 8의 chroma_dir 및 chunks NameError | 별도 프로세스의 원본 cells 2+8 실행 성공; embedding 호출 0 |
| F11 | 정상 인용 뒤 리터럴 판본 인용을 붙여도 성공 | 모든 블록 형식/metadata 검사로 False; 잘못된 문서·판본·쪽수·미닫힌 블록도 False |
| F14 | root success, children=[]인데 검증 완료 표시 | 동일 원본 polling 경로가 AssertionError로 종료하고 성공 문구를 출력하지 않음; 정상 root/child 조합만 통과 |

U03-05 평가 색인은 **300/50, 17청크**, U03-06 기준선 manifest는 **420/90, 12청크**다. 각 설정에 맞는 정답 ID를 따로 검증했으며 두 ID 목록을 같은 색인의 정답으로 혼용하지 않았다. Q06의 300/50 정답 두 문단은 실제 본문에서 각각 12시간 녹음과 배터리 3개월 보증을 포함하고, 420/90 기준선에서는 해당 사실이 하나의 청크에 함께 존재함을 확인했다.

## 실행·구조 검사 범위

- **14/14 notebooks:** JSON + nbformat + 코드 AST/compile PASS(최상위 await 허용). **93/93 코드 셀** execution_count와 비어 있지 않은 outputs 보유, error/ename/traceback 0, `# TODO` 0. 저장 출력 검사는 14개 모두 수행했으나 14개 전체를 새 커널로 API 재실행한 것은 아니다.
- **17/17 HTML:** 기대 `data-page`, app.js 등록, 상대 href/src 및 fragment, 공통 DOM ID/중복 ID, primer, yellow/blue/green/red, yellow의 mark 태그, code-hl, `.io-grid` 모두 PASS. IO 개수는 U01 **1/8/3/2**, U02 **1/3/5/2/2/1**, U03 **1/2/1/2/2/1/2**(index→레슨 순). 링크 누락 0, 전역 nav 누락 0. 렌더링·모바일 overflow·실제 클릭은 미검증.
- **새 로컬 실행:** U01 전체 3개 및 U03-02 전체, F05 토큰 셀, F07 validator/응답 상태, F08/F09 인터페이스, F12 문단/페이지 지표, F13 산술, F20 윈도우. 추가로 원본 manifest 생성·재로딩 셀은 임시 경로에서 실행하고 저장본과 대조했다. F06은 저장 답변 replay로 assertion/통제 변수를 검증. Chroma/FAISS는 임시 디렉터리와 결정론적 임베딩으로 실제 라이브러리를 실행했다.
- **앱:** U02 실제 파일 AppTest, U03 실제 소스의 외부 서비스 제공 함수만 메모리에서 대체한 AppTest 및 local LangSmith trace. 유료 OpenAI/FlashRank 다운로드/신규 LangSmith 전송은 수행하지 않았다. 저장된 실제 응답/성공 trace의 현재 서버 상태를 재조회했다고 주장하지 않는다.
- 최종 로그는 `/tmp/reverify_part1_checks_final.log`, `/tmp/reverify_part1_apps_final.log`, `/tmp/reverify_part1_closure.log`에 두었고 unit 파일을 저장/수정하지 않았다. 현재 저장 출력에 남은 langchain-community deprecation 경고는 notebook error와 구분했다.
