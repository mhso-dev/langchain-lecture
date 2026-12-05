# Part 1 최종 재검수 — O01·O02·O03 보완 확인

- 검토 시각: 2026-11-27T23:20:11+09:00 (KST)
- **최종 판정: PASS.** O01·O02·O03의 수정 요청을 충족했고, 변경된 HTML에서 수정이 필요한 잔여 결함을 발견하지 못했다.
- 이번 직접 검토: 이전 검수 이후 변경된 HTML 20개, Unit 01/01–12의 연결 코드·출력 47쌍, O02/O03 해당 설명. 공통 형식 검사는 소개 포함 HTML 47개와 노트북 44개에 다시 적용했다.
- 본문 레슨 전체 44개에 `.nb-output` 146개와 `.output-note` 137개가 있다. 일부 설명은 인접한 복수 셀의 결과를 함께 설명하므로 두 클래스의 개수가 같을 필요는 없다.
- 단원 파일은 수정하지 않았다. 이 보고서만 갱신했다. 지난 FAIL은 아래 재검증 결과로 해소되었다.

## 1. 판정 요약

| 항목 | 판정 | 이번 근거 |
|---|---|---|
| O01 실제 노트북 출력 출처 | PASS | Unit 01/01–12의 47개 출력 헤더가 실제 파일·셀 번호를 명시하고, 해당 셀의 저장 stdout과 대조 통과 |
| O01 HTML 코드↔출력 | PASS | 연결된 Python 코드 47개 실제 실행, 첨부 출력과 의미·값 일치; 객체 주소·문자열 포함 튜플의 해시값은 실행별 변동 제외 |
| O02 임베딩 코드 | PASS | `arr[0][:8]`, min/max print 반영; 저장 출력의 좌표 8개·최솟값/최댓값과 일치 |
| O02 청크 수 | PASS | 실제 앱 청킹 함수/PDF로 `(420,90)=5`, `(260,40)=8`, `(260,90)=9` 재현 |
| O03 기술 해설 | PASS | 요청된 타입·모의 실행·보안 범위·교육용 예시·stream·Document·필터/튜닝 설명 모두 교정 |
| 태그·링크·필수 클래스 | PASS | HTML 47개 태그 중첩/원시 비교 `<` 점검 이상 0, 9종 클래스 유지, 내부 링크/fragment 누락 0 |
| COURSE_NAV | PASS | 86개 경로 모두 존재, 중복 0; Part 1 HTML 47개 data-page와 1:1 대응 |
| 노트북 저장 상태 | PASS | 44개 nbformat/AST, 코드 338개 실행 번호 존재, error output/TODO 0, 셀2 helper·마지막 실험 유지 |
| F02/F06/F07 핵심 반례 | PASS | 실제 노트북 helper와 HTML 함수/실험 분기 재실행 통과 |
| 기존 캡처·앱 증거 | PASS 유지 | PNG 8개 재디코딩 성공; 앱 5개·이미지·assets 해시 변경 없음, 이전 실행/육안 검수 증거 유지 |

## 2. O01 종료 근거 — 셀 출처·코드·결과 일치

아래 위치는 현재 HTML의 `.nb-output` 시작 줄이다. 대응 노트북은 같은 레슨 번호의 `notebooks/unit-01/*.ipynb`이며 셀 번호는 Markdown 셀을 포함한 1부터 시작하는 번호다. 모든 항목을 해당 셀의 저장 stdout과 개별 대조했다. 발췌는 헤더에서 명시하며, 코드에서 검사 assertion을 생략하거나 필요한 import를 추가한 경우에는 HTML 코드 자체의 실행 결과도 별도로 대조했다.

| HTML (`web/pre-mid/unit-01/`) | 현재 출력 줄 → 노트북 셀 | 결과 |
|---|---|---|
| `01-variables-and-types.html` | 63 → 셀 4, 143 → 셀 6, 179 → 셀 8, 238 → 셀 12 | PASS |
| `02-strings-and-formatting.html` | 61 → 셀 4, 161 → 셀 6, 198 → 셀 8, 242 → 셀 10 | PASS |
| `03-lists-and-tuples.html` | 65 → 셀 4, 96 → 셀 6, 120 → 셀 8, 174 → 셀 12, 212 → 셀 14 | PASS |
| `04-dicts-and-sets.html` | 70 → 셀 4, 143 → 셀 8, 167 → 셀 10, 210 → 셀 12 | PASS |
| `05-reference-vs-copy.html` | 67 → 셀 4, 88 → 셀 6, 143 → 셀 10, 184 → 셀 12 | PASS |
| `06-conditionals.html` | 54 → 셀 4, 94 → 셀 6, 149 → 셀 8, 206 → 셀 14 | PASS |
| `07-loops-and-comprehension.html` | 59 → 셀 4, 119 → 셀 8, 153 → 셀 10, 177 → 셀 12 | PASS |
| `08-functions-and-mutable-defaults.html` | 62 → 셀 4, 123 → 셀 8, 165 → 셀 10, 198 → 셀 12 | PASS |
| `09-exceptions-and-files.html` | 128 → 셀 4, 191 → 셀 6, 282 → 셀 12 | PASS |
| `10-classes-and-instance-state.html` | 72 → 셀 4, 139 → 셀 6, 193 → 셀 8, 214 → 셀 10 | PASS |
| `11-modules-typing-async-intro.html` | 61 → 셀 4, 109 → 셀 8, 170 → 셀 10, 213 → 셀 12 | PASS |
| `12-track-b-strategy-factory.html` | 82 → 셀 4, 139 → 셀 8, 239 → 셀 12 | PASS |

실행은 `.venv/bin/python`으로 HTML의 출력 직전 Python 블록들을 페이지 순서대로 실행했다. 파일 I/O는 임시 디렉터리에서 수행했고, 환경변수 예제에는 명시적 QA 설정값을 넣었으며 실제 키를 읽거나 출력하지 않았다. `Path`/`json`은 선행 import로 제공했다. 47개 모두 예외 없이 실행됐고 출력도 일치했다. id/hash 숫자는 저장 실행과 새 프로세스 사이에 달라질 수 있으므로 오류로 판단하지 않았다. 노트북 자체를 수정하거나 재저장하지 않았다.

주요 이전 불일치였던 600 토큰 한도, 태그4/문서3/1,480토큰/93.5%, 대화5개, 질문C·질문A pop, 출력42·총227토큰, doc_09 포함 집합, deepcopy 메시지 격리, 180/1200/3500 분기, 0.58/0.71/0.87 점수, 비용5.0·가변인자3개, JSON41열, user_a/user_b, source_count2 및 레거시3개 결과가 현재 코드·저장 출력·설명에 함께 반영되었다.

## 3. O02 종료 근거 — 서로 다른 청킹 설정 구분

| 위치 | 현재 내용 | 검증 |
|---|---|---|
| `web/pre-mid/unit-03/08-embeddings-and-similarity.html:60`–62 | 첫 벡터 `[:8]`, 전체 배열 min/max, L2 norm 출력 | 셀6 저장 출력의 8좌표, -0.1063/0.1197 및 norm 값과 일치. 라이브 임베딩 API는 재호출하지 않음 |
| `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html:113` | Cell4의 `(420,90)` 5개 → `(260,40)` 8개와 AppTest의 `(260,90)` 9개를 명시적으로 구분 | 실제 `load_and_split_pdfs.__wrapped__`를 같은 A100 v2 PDF로 실행해 세 설정 모두 재현 |
| `web/pre-mid/unit-03/16-streamlit-rag-chatbot.html:249` | overlap=90 유지한 AppTest의 5→9개 | 앞 해설과 모순 없음 |

이전 보고서에서 8개를 9개로 일괄 통일하도록 제안한 부분은 설정 차이를 충분히 반영하지 못했다. 현재 검증 결과는 **두 설정 모두 유효하며 overlap 값을 함께 명시하는 수정이 정확하다**는 것이다. 현재 8개를 9개로 바꿀 필요는 없다. 임베딩 io-grid는 앞 6좌표만 별도로 발췌한 카드이고, 실행 결과 블록은 앞 8좌표를 보여 주며 겹치는 값은 같다.

## 4. O03 종료 근거 — 기술 설명

| 현재 위치 | 반영 내용 | 판정 |
|---|---|---|
| `web/pre-mid/unit-01/01-variables-and-types.html:187` | 양쪽 int의 //는 int, float 피연산자가 있으면 float; `5.0 // 2 == 2.0` 예시 | PASS |
| `web/pre-mid/unit-01/08-functions-and-mutable-defaults.html:131` | *tags는 tuple, 반환 사전의 list(tags)가 list로 변환; **options는 dict | PASS |
| `web/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html:172` | time.sleep 지연을 사용하는 로컬 모의 백엔드, OS 스케줄링에 따른 시간 변동 명시 | PASS |
| `web/pre-mid/unit-01/14-git-basics-branch-worktree.html:200` | 새 미추적 .env에 한정; 이미 추적된 파일·과거 이력·노트북 출력은 보호하지 않음 | PASS |
| `web/pre-mid/unit-02/02-transformer-and-attention.html:78` | 손으로 부여한 교육용 점수이며 실제 head/layer 측정값이 아님 | PASS |
| `web/pre-mid/unit-03/04-lcel-execution-interface.html:72` | stream 조각과 토큰은 1:1 보장 없음; 첫 조각 0.64초와 완료 1.85초 구분 | PASS |
| `web/pre-mid/unit-03/05-pdf-loading-and-metadata.html:65` | id/type 필드 존재와 실습 핵심 page_content/metadata 두 필드 구분 | PASS |
| `web/pre-mid/unit-03/05-pdf-loading-and-metadata.html:208` | 메타데이터 부착만으로 자동 격리되지 않으며 식별·필터에 활용 | PASS |
| `web/pre-mid/unit-03/10-faiss-comparison-and-filters.html:196` | 정확한 메타데이터를 전제로 검색 후보 범위를 제한한다고 한정 | PASS |
| `web/pre-mid/unit-03/10-faiss-comparison-and-filters.html:242` | fetch_k는 데이터 크기·선택도에 맞춰 튜닝; 고정 배수 보장 규칙 제거 | PASS |

## 5. 44개 레슨 최종 매트릭스

‘이번’은 변경 HTML을 직접 재대조한 결과, ‘유지’는 이전 검수 PASS 이후 파일 해시가 같고 공통 형식 검사를 다시 통과한 결과다. 출력/해설은 현재 클래스 개수다. 코드/출력을 그대로 옮긴 경우뿐 아니라 명시적 발췌·정당한 요약도 허용한다.

| HTML (`web/pre-mid/`) | 출력/해설 | 판정 | 근거 범위 |
|---|---:|---|---|
| `unit-01/01-variables-and-types.html` | 4/4 | PASS | 이번 재검증 |
| `unit-01/02-strings-and-formatting.html` | 4/4 | PASS | 이번 재검증 |
| `unit-01/03-lists-and-tuples.html` | 5/3 | PASS | 이번 재검증 |
| `unit-01/04-dicts-and-sets.html` | 4/3 | PASS | 이번 재검증 |
| `unit-01/05-reference-vs-copy.html` | 4/3 | PASS | 이번 재검증 |
| `unit-01/06-conditionals.html` | 4/3 | PASS | 이번 재검증 |
| `unit-01/07-loops-and-comprehension.html` | 4/3 | PASS | 이번 재검증 |
| `unit-01/08-functions-and-mutable-defaults.html` | 4/3 | PASS | 이번 재검증 |
| `unit-01/09-exceptions-and-files.html` | 3/3 | PASS | 이번 재검증 |
| `unit-01/10-classes-and-instance-state.html` | 4/3 | PASS | 이번 재검증 |
| `unit-01/11-modules-typing-async-intro.html` | 4/3 | PASS | 이번 재검증 |
| `unit-01/12-track-b-strategy-factory.html` | 3/3 | PASS | 이번 재검증 |
| `unit-01/13-track-b-adapter-decorator-refactoring.html` | 3/3 | PASS | 이번 재검증 |
| `unit-01/14-git-basics-branch-worktree.html` | 3/3 | PASS | 이번 재검증 |
| `unit-01/15-github-pr-conflict-repro.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/01-what-is-llm-and-token.html` | 4/4 | PASS | 기존 PASS 유지 |
| `unit-02/02-transformer-and-attention.html` | 3/3 | PASS | 이번 재검증 |
| `unit-02/03-first-responses-api.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/04-prompt-5-elements.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/05-length-limits-and-grounding.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/06-fewshot-prompting.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/07-pydantic-structured-output.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/08-multiturn-conversation.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/09-temperature-and-token-accounting.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/10-streamlit-basics-text-display.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/11-streamlit-widgets-and-layout.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/12-streamlit-rerun-and-session-state.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-02/13-streamlit-first-chatbot.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/01-langchain-models-and-messages.html` | 4/4 | PASS | 기존 PASS 유지 |
| `unit-03/02-prompt-templates.html` | 4/4 | PASS | 기존 PASS 유지 |
| `unit-03/03-output-parsers-and-lcel-pipe.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/04-lcel-execution-interface.html` | 3/3 | PASS | 이번 재검증 |
| `unit-03/05-pdf-loading-and-metadata.html` | 3/3 | PASS | 이번 재검증 |
| `unit-03/06-chunking-fundamentals.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/07-page-boundary-chunking-lab.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/08-embeddings-and-similarity.html` | 3/3 | PASS | 이번 재검증 |
| `unit-03/09-chroma-vectorstore.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/10-faiss-comparison-and-filters.html` | 3/3 | PASS | 이번 재검증 |
| `unit-03/11-retriever-and-rag-context.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/12-version-citation-and-abstain.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/13-retrieval-metrics-recall-mrr.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/14-reranking-with-flashrank.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/15-three-caches-and-first-trace.html` | 3/3 | PASS | 기존 PASS 유지 |
| `unit-03/16-streamlit-rag-chatbot.html` | 3/3 | PASS | 이번 재검증 |

## 6. 기존 계약·캡처·앱 검증 유지

- F01: COURSE_NAV86 경로 존재 및 Part1 data-page 1:1/상대 링크 검사 통과.
- F02: 원문 5/5, 한국어 부정어미 반례4종 0/5, 한도·수수료 반전 차단, 제한된 규칙 기반 휴리스틱의 역할 경계 유지. 마지막 실험은 통제된 응답 fixture로 실행했다.
- F06/F07: 실제 HTML/노트북 보류 helper에서 정상4종 True, 인용된 보류·뒤섞인 주장 등9종 False. 함수 AST/정규식·화이트리스트 정합성, 답변/보류 실험 분기 및 잘못된 혼합 응답 assertion 차단 재확인.
- F03~F05, F08~F12, N01: 이전 승인된 노트북44개 및 앱5개가 전부 동일 해시. 새 HTML 코드의 구문/실행 대조와 수정 설명에서도 해당 계약을 깨는 변경을 발견하지 못했다.
- `.callout-primer`, `.hl-yellow`, `.hl-blue`, `.hl-green`, `.hl-red`, `.code-hl`, `.io-grid`, `.callout-pitfall`, `.callout-lab` 9종은 소개 포함 HTML47개 모두 유지한다.
- HTMLParser의 void/self-closing 처리를 적용한 태그 중첩 검사 및 원시 수치 비교 `<` 검사 이상0. 로컬 href/src와 HTML/SVG fragment 누락0. 외부 URL의 네트워크 상태나 실제 브라우저 전수 렌더링을 증명하는 검사는 아니다.
- 저장된 노트북44개는 유효 JSON/nbformat/AST, 코드338개 모두 실행 번호 있음, error output0, TODO0, 셀2 환경 helper와 마지막 실험 섹션 유지.

다음 두 절의 스크린샷 육안·AppTest 결과는 **직전 검수에서 직접 수행한 결과를 유지**한 것이다. 이번에는 이미지8개를 다시 PNG 검증/디코딩했고, 앱5개와 공용 assets의 해시가 동일함을 확인했다. 같은 앱을 다시 실행하거나 캡처를 재촬영하지 않았다.

### 유지 증거 A. 스크린샷 8개


각 PNG를 Pillow로 verify/decode한 뒤 실제 이미지를 열어 읽었다. 새로 브라우저를 열어 같은 장면을 재촬영하지는 않았다. 따라서 저장된 화면과 앱/캡션의 정합성은 확인했지만 캡처 당시 네트워크 요청/촬영 시각을 별도로 증명한 것은 아니다.

| 이미지 (`web/assets/images/screenshots/`) | 크기 | 화면·캡션 대조 | 판정 |
|---|---|---|---|
| `u02-10-code-and-banners.png` | 1360×920 PNG | st.code·수식·파랑/초록/노랑/빨강 배너 일치 | PASS |
| `u02-10-metrics-and-tables.png` | 1360×920 PNG | 128회·1.42초·48,200 및 초록 -0.31초 delta, 표 상단 일치 | PASS |
| `u02-11-widget-types-tab.png` | 1400×980 PNG | 9개 위젯의 현재 값/타입 표, tuple(100,250), expander 일치 | PASS |
| `u02-11-widgets-and-layout.png` | 1360×920 PNG | 사이드바 설정, 2:1 입력/요약 열, 민수 성공 배너 일치 | PASS |
| `u02-12-rerun-vs-session-state.png` | 1360×920 PNG | 일반1/state2, rerun7/callback1/notes2 스냅샷 일치 | PASS |
| `u02-13-first-chatbot-multiturn.png` | 1360×920 PNG | 3시→4시30분 정정, 79/22 및140/20 토큰, rerun5/API2 일치 | PASS |
| `u03-16-rag-chatbot-citations.png` | 1400×960 PNG | 후보 펼침, L2²1.0929/1.1001, 판본/쪽수/본문 일치 | PASS |
| `u03-16-rag-chatbot-abstain.png` | 1400×960 PNG | 14일 출처 답변과 앱 구독료 질문의 표준 보류 일치 | PASS |

스크린샷 아래쪽 일부 표/사이드바가 viewport 바깥으로 잘린 것은 확인했으나, 캡션이 강조하는 핵심 값은 화면에서 확인된다. 실제 토큰 값이 노트북과 다른 것은 별도 대화/별도 실행인 캡처이며, 그림 캡션이 화면 값 자체를 정확히 설명하므로 불일치로 세지 않았다.

### 유지 증거 B. 신규 앱 실행 검증

`apps/unit-02/02b_streamlit_rerun_state.py`를 compile 및 runpy import하고, 절대경로를 사용한 실제 Streamlit AppTest를 실행했다. 외부 API 호출이 없는 앱이며 exception은 초기/최종 모두0이다.

| 시나리오 | 실제 결과 |
|---|---|
| 일반 변수 버튼3회 | metric1 유지 |
| session_state 버튼2회 | safe_count2 |
| 사이드바 on_click1회 | callback_count1, 해당 sidebar metric1 |
| 메모1건 추가 | 기본2건 + QA메모1건 =3건 |
| 전체 초기화 | safe_count0, callback_count0, notes=[] |

초기 import에서 출력되는 bare-mode ScriptRunContext 경고는 일반 Python에서 Streamlit 스크립트를 import할 때의 경고이며 앱 예외가 아니다. 기존 앱4개는 이전 PASS 이후 변경되지 않았으므로 불필요하게 재실행하지 않았다.

## 7. 무결성 및 검증 한계

- 직전 검수 스냅샷과 비교해 수정된 파일은 이번 대상 HTML20개뿐이다. 노트북44개·앱5개·공용 assets는 동일했다.
- 이번 시작/종료 스냅샷 범위: Part1 HTML47 + 노트북44 + 앱5 + 공용 web/assets 전체, 총123개 파일. 검수 중 변경0개, assets 추가0개. 병렬 작업 중인 다른 단원 HTML은 비교 대상에서 제외했다.
- 이번 실행 증거: HTML Python47개, 실제 PDF 청킹 함수3설정, F02/F06/F07 순수 함수·통제된 실험 분기. 라이브 LLM·임베딩 API나 전체 노트북44개를 재실행한 것은 아니다.
- 재현 스크립트·결과: `/tmp/v2-review-part1-final/`의 `audit.py/json`, `regression.py/json`, `targeted.py/json`, `cell_provenance.json`, `format_and_chunk.py/json`, `probes.py/json`, `snapshot.json`, `changed.json`. 기존 검수 이력은 같은 폴더의 `prior-report.md`에 보존했다.

**남은 필수 수정: 없음. O01·O02·O03 종료, 이번 Part1 재검증 PASS.**
