# V4 커리큘럼·전반부 RAG 최종 재검수

**최종 판정: PASS — V4-01~08 및 V4-02-R1 모두 종료.**

- 검수일: 2026-11-28. 직전 재검수에서 V4-01~08 및 추가 증거 3종을 확인했고, 이번 최종 확인에서는 유일하게 남은 V4-02-R1 문구와 해당 HTML 무결성을 검증했다.
- **남은 결함 없음.** V4-02-R1의 특수문자 제거·한글/숫자 분리 설명이 실제 Python 결과와 일치한다. 직전 재검수에서 통과한 HTML/노트북 코드·출력 8쌍, 13b 전체 라이브 실행, 기준 스냅샷 대조, SVG 캡처 확인 및 기존 QA 회귀 증거도 유지된다.
- 직전 보고서의 SHA-256 대상 12개 중 변경은 13b HTML 하나이며 나머지 11개는 바이트 동일하다. 이번에는 변경된 HTML의 코드·저장 출력 4쌍과 정적 무결성을 다시 확인했다. 변경되지 않은 노트북의 API 라이브 실행을 중복 수행하지 않았다.
- 워크스페이스에서는 **이 보고서만 갱신**했다. 허용된 `/tmp` 경로에서만 실행 사본·색인을 만들었고, 검증 후 해당 임시 디렉터리를 정리했다. 교재·노트북 원본·앱·커리큘럼·원본 Chroma 색인은 수정하지 않았다.
- 앞선 보고서의 8건 FAIL 및 3가지 미확인 상태는 아래 최신 판정으로 대체한다.

## 1. V4-02-R1 최종 종료 — PASS

- **확인 위치:** `web/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html:368`
- 특수문자를 공백으로 바꾸고 길이 2 이상을 남기는 처리와, 한글·숫자를 먼저 분리한 뒤 한 글자 토큰을 버리는 처리를 구분하도록 수정됐다.
- 실제 Python으로 다시 실행해 규격 코드 분절, 단독 숫자 제거, `제4조`의 조건별 보존/소실이 현재 설명과 일치함을 확인했다.

```python
import re
for text in ["5V/2A", "v2.4", "제4조", "제5조", "4"]:
    cleaned = re.sub(r"[^가-힣a-zA-Z0-9]", " ", text)
    print(text, [t for t in cleaned.split() if len(t) >= 2])

parts = re.findall(r"[A-Za-z0-9]+|[가-힣]+", "제4조")
assert parts == ["제", "4", "조"]
assert [t for t in parts if len(t) >= 2] == []
```

실제 출력:

```text
5V/2A ['5V', '2A']
v2.4 ['v2']
제4조 ['제4조']
제5조 ['제5조']
4 []
```

이번 변경 HTML의 태그 스택·닫힘, 코드 블록 원시 `<`, 로컬 링크/이미지 및 fragment, 9종 필수 클래스, COURSE_NAV 등록과 `data-page` 검사가 모두 통과했다. HTML의 Cell 4/8/12/14 코드와 `.nb-output`도 원본 노트북 source/stdout과 4/4쌍 일치한다. HTML 엔티티·강조 태그를 복원하고 블록 바깥 공백만 제외해 대조했다.

실제 토크나이저·노트북·검색 지표는 변경되지 않았으며, 문구 수정으로 마지막 지적을 종료한다.

## 2. V4-01~08 종료 대조표

| 항목 | 최신 판정 | 직접 확인한 증거 |
|---|---|---|
| V4-01 RRF 보장 범위 | **PASS** | 13b HTML `:27–39`, `:303`, `:331–369` 및 노트북에서 현재 데이터셋 관측치로 한정. 후보 합집합과 Top-K 절단 분리. 실제 실행으로 `[a,b,c,d]`/`[answer,a,b,c]` 반례의 정답 4위·Recall 1→0 확인. 리랭커 Top-N→Top-K 별도 검증 원칙 명시 |
| V4-02 조항·숫자 토큰화 | **PASS** | Cell 4의 새 정규식과 `t.isdigit()` 보존 구현 및 구분 assert 통과. `제4조`, `제5조`, `제4조의2`, 항·호·숫자·규격 보존 직접 실행. 최종 HTML `:368` 설명도 실제 변환 결과와 일치해 V4-02-R1 종료 |
| V4-03 Store 책임 분리 | **PASS** | 05-07 HTML `:269–287`: Compaction 별도 행, 상태·프롬프트 로직/체크포인터 저장/교차 스레드 Store 역할 구분. Store 자체가 메시지를 자동 압축하지 않는다고 명시 |
| V4-04 HTML 코드·출력 1:1 | **PASS** | Unit 03-05 및 13b 각각 네 `.nb-output`에 대해, 강조 태그·HTML 엔티티를 복원한 앞 코드와 원본 셀 source 일치, 출력과 저장 stdout 일치. 총 8/8쌍 통과 |
| V4-05 앱 검색 범위 | **PASS** | `docs/curriculum.md:49`가 현재 기본 벡터/재정렬 두 모드와 일치. 하이브리드의 앱 연결은 선택 심화 과제로 분리. 앱 구현을 완료했다고 주장하지 않음 |
| V4-06 파일 수·누적 시수 | **PASS** | `README.md:29`, `docs/pre-mid-textbook-plan.md:27` SVG 13종. 계획서 `:33`에 75~80일 기존 수업 내 누적 32h 명시. 실제 87 HTML / 79 NB / 7 앱 / 13 SVG |
| V4-07 축 번호 | **PASS** | curriculum, 계획서, README, 포털, Unit 02 소개 및 Unit 06-10 브리지에서 ① Skill → ② Memory & Compaction → ③ MCP → ④ Subagent 일치 |
| V4-08 미계측 효과·속도 | **PASS** | 05 HTML `:188,248,269–274`에 질문셋 검증 및 병합 셀 HTML/JSON 병행. 13b `:81`에 코퍼스/역색인 구현 의존성. 지적된 밀리초·즉시 구분·오답 감소 단정 표현 제거 |

## 3. 추가 증거 ① — V3 PASS 기준 스냅샷 대조

이번에는 제공된 기준 파일을 직접 읽어 SHA-256과 현재 파일을 비교했다. Git은 여전히 해당 파일들을 추적하지 않으므로 **Git diff 대신 제공된 스냅샷을 기준으로 판정**했다.

| 기준 파일 | 등록 파일 | 현재 바이트 동일 | 변경 | 누락 |
|---|---:|---:|---:|---:|
| `/tmp/v2-review-part1-final/snapshot.json` | 123 | 118 | 5 | 0 |
| `/tmp/v2-review-part2-o-final/hashes.json` | 100 | 97 | 3 | 0 |
| 두 기준의 중복 제거 합집합 | **196** | **189** | **7** | **0** |

변경된 기존 파일은 모두 V4 대상 범위다:

1. `web/pre-mid/unit-02/index.html`
2. `web/pre-mid/unit-03/index.html`
3. `web/pre-mid/unit-03/05-pdf-loading-and-metadata.html`
4. `notebooks/unit-03/05_pdf_loading_and_metadata.ipynb`
5. `web/assets/js/app.js`
6. `web/pre-mid/unit-05/07-checkpointer-and-threads.html`
7. `web/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html`

- 기준 노트북 78개 중 **77개 바이트 동일**, 변경 1개는 표 정규화 보강 대상 03-05. 기준 앱 **7/7 바이트 동일**.
- 신규 13b HTML/노트북/SVG는 이전 스냅샷에 없으므로 신규 산출물 검증으로 확인했다. 스냅샷에 없는 README/커리큘럼/포털 등까지 과거 바이트 동일하다고 확장하지 않는다.
- `/tmp/v2-review-part2-o-final/html05.txt`, `html06.txt`의 당시 본문 텍스트 덤프를 당시 생성 방식인 `main.get_text(' ', strip=True)`와 동일한 방식으로 현재 HTML과 대조했다. **05-07과 06-10 모두 변경은 새로운 브리지/역할 설명의 삽입뿐이며 기존 본문 삭제·교체는 0건**이다.
- 05-07의 `pre` **12개**, `.nb-output` **3개**, `.output-note` **3개** 모두 기준 텍스트에 동일하게 존재한다.
- 06-10의 `pre` **8개**, `.nb-output` **4개**, `.output-note` **4개** 모두 기준 텍스트에 동일하게 존재한다.
- 위 두 HTML은 원본 HTML 바이트 스냅샷이 아니라 **렌더링 텍스트 덤프를 통한 기존 내용 보존**을 입증했다. 두 대응 노트북은 해시가 동일하므로 셀 코드·저장 출력의 바이트 동일성까지 확인했다.

## 4. 추가 증거 ② — 13b 전체 격리 라이브 실행

**결과: PASS.** 기존 실행 결과를 재사용한 검증이 아니라 사본의 출력을 모두 지운 뒤 새 커널에서 전체 실행했다.

- 실행 위치: `/tmp/v4-13b-live-check-b7zeubrv/`
- 원본 사본의 변경은 **Cell 2 하나**: `Path` import 추가 및 Chroma persist 경로를 위 임시 디렉터리 내부로 치환. 학습·검색·평가 코드는 동일하다.
- `.venv/bin/jupyter nbconvert --to notebook --execute` 사용. 셀 timeout 180초, `python3` 커널. `LANGSMITH_TRACING=false`, `LANGCHAIN_TRACING_V2=false`, 바이트코드 쓰기 비활성화, Jupyter/IPython 실행 경로도 임시 디렉터리로 지정했다.
- 종료 코드 **0**, 코드 셀 **8/8 실행**, execution_count `[1,2,3,4,5,6,7,8]`, error 출력 **0**.
- 원본 API 키를 표시하거나 노트북에 삽입하지 않았다. `.env` 로더를 사용하되 실행 기록에 키를 출력하지 않았다. 검증 완료 후 자신이 만든 임시 디렉터리만 정리했다.

라이브 재현 결과:

| 지표 | BM25 단독 | Vector 단독 | Hybrid RRF |
|---|---:|---:|---:|
| Hit@3 | .625 | .750 | 1.000 |
| Chunk-Recall@3 | .625 | .750 | 1.000 |
| MRR@3 | .562 | .521 | .792 |

```text
+ H07: BM25 8위, Vector 1위, Hybrid 3위
+ H07 RRF: 1/68 + 1/61 = 0.031099... -> 표시 0.03110
+ 절단 반례 RRF 순서: ['a', 'b', 'c', 'answer', 'd']
+ 절단 반례: Vector Recall@3=1.0 -> Hybrid Recall@3=0.0
+ 조항 구분: '제4조' -> ['clause_04']
```

수정 토크나이저의 추가 입력 확인:

```text
제4조 -> ['제4조']       제5조 -> ['제5조']
제4조의2 -> ['제4조의2']
1항 / 제1항 -> ['1항']   2호 / 제2호 -> ['2호']
4 -> ['4']              5 -> ['5']
5V/2A -> ['5v/2a']      v2.4 -> ['v2.4']
```

**라이브 출력과 저장 출력의 구분:** 8개 코드 셀 중 7개 stdout은 저장본과 완전히 일치했다. Cell 8의 Chroma 거리 한 개는 저장본 `5등=1.419`, 이번 라이브 `5등=1.418`로 마지막 표시 자리가 달랐다. 원시 부동소수 검색값의 미세한 차이는 관찰 사항으로 기록하며, 순위·RRF·최종 평가값은 동일했다. 이 차이를 저장 결과 오류로 판정하지 않았다. HTML은 이번 라이브 값이 아니라 **대응 원본 노트북의 실제 저장값과 정확히 일치**한다.

정리 전 실행 완료 사본의 SHA-256:

`ac28fd99d9908949e4f1bc4a63abeb2ea1d392f4e417a3b7a4fe98f7f56ca2b5`

## 5. 추가 증거 ③ — 실제 SVG 렌더링 캡처 검증

**제공된 데스크톱 렌더링 이미지 검토: PASS.**

- 직접 열람한 캡처: `/Users/mhso/.gemini/antigravity-cli/brain/6eb45eac-e02a-4ce7-8448-466884a3b20d/scratch/svg_verify_13b.png`
- 한국어 제목·본문·수식·화살표·주의 문구가 읽히며, 세 패널 및 하단 설명에서 잘림이나 겹침을 발견하지 않았다. 현재 SVG의 문구·구조와 캡처를 대조했다.
- 현재 SVG는 XML 파싱 성공, 실제 `<text>` 요소 **38개**, 캔버스 `960×540`. RRF 수식과 `.0325/.0164` 예시 및 “최종 Top-K는 별도 평가” 문구가 정확하다.
- 코디네이터 제공 브라우저 측정값: `overflowingTexts=[]`, `maxRight=885.3<960`, `maxBottom=523<540`, 모바일 320px `overflow320=false`.
- **증거 출처를 구분한다:** 캡처 가독성과 현재 XML은 검수자가 직접 확인했다. `getBBox()` 및 320px 수치는 코디네이터가 제공한 측정 결과이며 이번 세션에서 브라우저로 독립 재측정한 것은 아니다. 이를 검수자 자신의 클릭·측정으로 기록하지 않았다.
- 캡처 SHA-256: `7da4841612c11a5d183e388de942126f3e27e5f1b2b8c30502eae13e83686982`.

## 6. 현재 버전의 산술·구조·범위·회귀 재검증

### 커리큘럼 산술 — PASS

Python으로 현재 `docs/curriculum.md`의 모든 대단원 헤더·세부 시수표를 다시 파싱했다. A/B 선택 40시간을 중복 가산하지 않고, 각 헤더와 세부 합 및 일수×8을 비교했다. 프로젝트·특강 표를 합쳐 일차 목록이 `1..120`과 정확히 같은지 검증했다.

| 구간 | 세부 합 | 결과 |
|---|---|---|
| 전반부 1~42일 | 56+48+88+64+56+24=336 | PASS |
| 중간 프로젝트 43~52일 | 16+24+24+16=80 | PASS |
| 후반부 53~85일 | 24+104+72+24+40=264 | PASS |
| 최종 프로젝트 86~116일 | 56+56+32+32+32+40=248 | PASS |
| 특강·현장실습 117~120일 | 8+8+8+8=32 | PASS |
| 합계 | 일반 600 + 프로젝트 328 + 특강 32 = 960 = 120×8 | PASS |
| 일차 연속성 | 누락 0, 중복 0 | PASS |

11개 일반수업 대단원은 모두 세부 시수 합 = 헤더 시수 = 구간 일수×8이다. Codex 32시간은 기존 수업 안의 12+20시간이며 별도 중복 가산하지 않는다. 4대 축과 PostgreSQL 24h·비동기 풀·Linux/네트워크·IAM/과금 알림·간접 인젝션/PII·GEV 보완 내용 및 지정 프로덕션 URL 기재가 유지된다.

### 전역 구조·범위 — PASS

- HTML **87**, 고유 COURSE_NAV **87**, 경로 집합·`data-page` 모두 일치.
- `node --check web/assets/js/app.js` 종료 코드 **0**.
- HTML 태그 스택 불일치/미닫힘 **0**, 허용된 강조 span 외 코드 블록 원시 `<` **0**.
- 모든 로컬 href/src 및 HTML fragment의 파일·ID 존재 검사 실패 **0**.
- 단원 HTML 85개 모두 기존 필수 클래스 9종(`callout-primer`, `hl-yellow`, `hl-blue`, `hl-green`, `hl-red`, `code-hl`, `io-grid`, `callout-pitfall`, `callout-lab`) 보존.
- SVG **13개 XML 유효**. 노트북 **79개 / 코드 셀 590개**, 저장 execution_count 누락 **0**, error 출력 **0**. 앱 **7개**.
- `web/pre-mid`와 `notebooks`는 Unit 01~06 범위이며 후반부 FastMCP/Store/Subagent 구현 레슨이 추가되지 않았다. 05-07·06-10 등의 후반부 내용은 범위 안내·브리지 수준이다.
- 위 링크/태그 검사는 정적 구조 검사다. 모든 앱 화면의 동적 동작이나 프로덕션 배포 동기화까지 재검증했다는 뜻은 아니다.

### 기존 QA 회귀 및 보강 표 — PASS

- **Unit 03-05 전체 코드 9셀을 다시 실행:** 오류 0, 모든 stdout이 현재 저장본과 정확히 일치. 표 정규화 및 배터리 행 assert 통과. 원본 노트북 출력 덮어쓰기 없음.
- **O03:** Document 내부 id/type 언급 및 메타데이터 부착만으로 자동 격리되지 않는다는 설명 유지.
- **F04-R1/R2:** `run_gate_boundary_negative_tests()` 실제 재실행 통과. 정확한 4.0초/2000토큰 양성 대조, Dev/Holdout 미세 초과, kw=.999, REG01 누락 및 Q11 부분 결과의 안전한 FINAL_HOLD 확인.
- **Unit 06-10 실제 Cell 12 오프라인 구간:** 로컬 JSON 예시와 모의 SDK 결과를 넣어 재실행, 원시 경계·불완전 결과 표·‘없’ 포함 오답 사후 면제 차단 전부 통과. LangSmith 원격 데이터셋/실험은 쓰지 않았다.
- **F08:** 06-10 교육용 Fixed-Split 한계 문구 보존. 06-05 HTML/노트북에서 Q09/Q10/Q11/Q12/EX_Q11/클라우드 자동 백업 노출 각각 0건.

## 7. 최종 종료 판정

**PASS. V4-01~08 및 V4-02-R1 모두 종료했으며, 요청된 검수 범위에서 남은 필수 수정은 없다.**

이번 최종 확인에서는 설명 문구의 실제 Python 결과와 HTML 무결성을 다시 검증했다. §3~6의 스냅샷 대조·격리 라이브 실행·SVG 확인·산술 및 기존 QA 회귀 증거는 직전 재검수에서 직접 확보한 결과이며, 이번에 모두 새로 실행한 것으로 표현하지 않는다. SVG 모바일 측정값의 제공 주체와 라이브 임베딩 거리 미세 차이 등 검증 범위·관측 한계도 그대로 유지한다.

워크스페이스에서 이 보고서만 갱신했다. 직전 격리 실행 작업물은 이미 정리했으며, 기준 스냅샷과 코디네이터 PNG는 보존했다.

## 8. 최신 검수 대상 SHA-256

아래는 현재 판정을 식별하기 위한 해시다. 과거 스냅샷 해시는 §3에서 별도로 비교했다.

| 파일 | SHA-256 |
|---|---|
| `docs/curriculum.md` | `aa117e061641650057ff9a09753b7a5f90cd2cc972e9aaa560f7bd9b6e70d789` |
| `docs/pre-mid-textbook-plan.md` | `f5e412aba452744461397db9f60d49ce84ccf6f96a2cc70e6d800d06357150a7` |
| `README.md` | `7ff5b1aa090f0e0b02fbe19d29dcafef444cf3644b6472b82108c01f846815ca` |
| `web/index.html` | `483cca3b7692d91ae1228f86ccb39a56ae582b36878a290c566279ad6e07adbd` |
| `web/pre-mid/unit-03/05-pdf-loading-and-metadata.html` | `47833e2c61835a6b54aea78bcaa00c8e69b26894d6762fc107a5c121fe06798a` |
| `notebooks/unit-03/05_pdf_loading_and_metadata.ipynb` | `c51fe96714bdfbfd15410ffc33692aad4691ea386fd9609066d2ade9b7de4f3c` |
| `web/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html` | `1130360553f9311f26d76f5e620e7baf60a5b0c7e9d8ecd2b883801852e67e77` |
| `notebooks/unit-03/13b_hybrid_search_bm25_and_rrf.ipynb` | `24a40504b29994ab75d242b3970eb12e8099ed96eeb5f7fc582d8f58d295efdf` |
| `web/assets/images/unit03-hybrid-search-rrf.svg` | `185092bae5bd7e3708c11229fc6badc53055584efcb2dbe404db12cd74e94150` |
| `web/pre-mid/unit-05/07-checkpointer-and-threads.html` | `9c6158898bf9596ae3a70cb5cf1f2abd6a614c787b5a7266d06aee98e2f3ae20` |
| `web/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html` | `ce8fc11512be15201e8dd1f4cd960176f4efc6d7857a709cdf2e3d79fe039615` |
| `src/langchain_lecture/eval_utils.py` | `b4c3ccec712444b87a2638b3589c3da49c611df816d7b36846eb93ed16f761c2` |
