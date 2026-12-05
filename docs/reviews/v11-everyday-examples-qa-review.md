Verdict: PASS

# V11 일상형 시나리오 & `프레시마켓 (FreshMarket)` 전면 개편 — 전수 독립 QA 감사 및 Round 2 재검증 보고서

- **1차 전수 감사 일시 (Round 1)**: `2026-11-29T14:25:00+09:00` (`Verdict: FAIL` — `P0: 0건 / P1: 2건 / P2: 0건`)
- **2차 독립 재검증 일시 (Round 2)**: `2026-11-29T14:34:00+09:00` (**`Verdict: PASS` — `P0: 0건 / P1: 0건 / P2: 0건`**)
- **감사 범위**: `/Users/mhso/working/lecture/langchain-lecture` 전수 (`160` HTML 페이지 · `132` 실행 노트북(`917` 코드 셀) · `24` SVG · `10` 실행 앱 · `src/` · `data/`(`5` PDF · `28` ChromaDB · `1` FAISS · `eval/` · `skills/`) · `tests/` · `scripts/` · `deploy/` · `.github/` · `README.md` · `docs/*.md` · `pyproject.toml` · `uv.lock`)
- **감사 방식**: 100% 읽기 전용(Read-Only) 무샘플링 독립 전수 검증 (Round 1 통합 해시 `19a30cf7...` 및 Round 2 통합 해시 `deb57f1d...` 각각 감사 전·후 보호 대상 `583`개 파일 **바이트 변경 `0`** · 수리 대상 2개 HTML 외 나머지 `581`개 파일 Round 1 대비 SHA-256 **100% 동일** · 하위 작업자 미사용 · 임시 PostgreSQL 스키마 및 외부 스크래치 파일 전량 삭제 완료)
- **최종 결함 집계**: **`P0: 0건 / P1: 0건 / P2: 0건`**

---

## 0. 총평 요약 (Executive Summary)

1. **Round 1 전수 감사 요약 (`Verdict: FAIL` — `P0: 0 / P1: 2 / P2: 0`)**:
   - 레거시 하드웨어 녹음기·B2B·SRE 도메인(`VoiceNote`, `보이스노트`, `A100`, `침수`, `배타 락`, `tosspay_fee`, 구형 스킬 3종) 및 V10 금지 레거시 HITL 심볼 5종 전수 근절(`0`건), V10 핵심 불변 조건(3단계 정본 `HumanInTheLoopMiddleware` 계보 + 후반부 무-DB `26`개 노트북 분리 + `09-02` 비즈니스 테이블 `0`개), `132`개 노트북(`917` 코드 셀) 컴파일·실행, 일반 코드 **`598/598`** Raw-Exact 및 무트림 출력 **`597/597`** Raw-Exact 패리티, 그리고 5대 자동화 회귀·앱 스위트(`pytest` 2종 · `run_deploy_gate.py` · `npm run build` · Streamlit `AppTest` 3종) 모두 1차 감사에서 통과했다.
   - 단, `Unit 09-05`(`L119`) 및 `Unit 09-06`(`L161`, `L202`)에 잔존한 잉여 닫는 태그 `</div>` 3줄로 인해 `<main class="content-wrap">`과 `<div class="layout">`이 조기 종료되는 태그 스택 불일치 2건(`P1-01`, `P1-02`)을 식별했다.
2. **Round 2 독립 재검증 요약 (`Verdict: PASS` — `P0: 0 / P1: 0 / P2: 0`)**:
   - 수리된 [05-session-auth-and-thread-ownership-guard.html](../../web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html) 및 [06-web-dom-events-and-state-rendering.html](../../web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html)을 정밀 대조하고, `160`개 HTML · `132`개 노트북 전수에 대해 `StrictHTMLAuditor` 태그 스택 검증, Raw-Exact 코드(`598/598`)·출력(`597/597`) 패리티, DOM 셸 포함성 및 Node `v26.10.0` + `jsdom` 인터랙션·클립보드 시뮬레이션을 재실행한 결과, **`P1-01`과 `P1-02`가 부작용 없이 완전 해소**되었고 전 코퍼스 태그 스택·레이아웃·팝업·복사 오류가 모두 **`0`건**임을 확인했다.
   - 또한 수리된 2개 HTML을 제외한 나머지 **`581/581`개 모든 보호 파일**(`132`개 노트북 · `197`개 여타 웹 파일 · `src/` · `data/` · `apps/` · `tests/` · `scripts/` · `deploy/` · `.github/` · 문서 · `pyproject.toml` · `uv.lock`)의 SHA-256 해시가 Round 1과 **1바이트 오차 없이 100% 동일**함을 수학적으로 증명했다.

| 감사 차원 | 점검 범위 (샘플링 없음 · 100% 전수) | Round 2 최종 실측 결과 | 최종 판정 |
|---|---|---|---|
| **Audit 1: 레거시 도메인 & 구형 HITL 근절** | 활성 파일 `431`개 · `data/docs/*.pdf` `5`종 · `24` SVG · `28` ChromaDB · `1` FAISS | 레거시 도메인 마커 9종 **`0`건**, 금지 HITL 심볼 5종 **`0`건**, `data/docs/` 필수 PDF **`5/5`**(`voicenote_*.pdf` `0`개), SVG XML 파싱 **`24/24`** 통과 | **PASS** |
| **Audit 2: V10 아키텍처 불변 조건 보존** | `05-07` · `08-13` · `09` · `10B-03` · `08-16` · `11-04` · `12` · 후반부 무-DB `26`개 NB · `09-02` | 3단계 정본 `HumanInTheLoopMiddleware` & `BulkConfirmModal` 완비, `COURSE_NAV` `"HITL"` 검색 시 `08-13` 포함 4강 노출, 무-DB `26/26` DB 임포트 **`0`건**, `09-02` 비즈니스 테이블 **`0`개** | **PASS** |
| **Audit 3: 전수 구조 · Raw-Exact · DOM 패리티** | `132` NB(`917` 코드 셀) · `160` HTML(`1,348` 코드블록, `1,575` `.code-hl`) · 시수 · 패키지 | NB `917/917` 컴파일·실행 OK, 코드 **`598/598`** Raw-Exact, 무트림 출력 **`597/597`** Raw-Exact, 보충 블록 **`8/8`** 정합, 태그 스택 불일치 **`0`건**(`P1-01`·`P1-02` 해소), `jsdom` `160`페이지 레이아웃·팝업(`1,468` 그룹)·3탭(`13`개)·복사(`691/691`) 오류 **`0`건**, 시수 `336+264=600h`(`960h`) 일치 | **PASS** |
| **Audit 4: 자동화 앱 & 회귀 테스트 5종** | Care 스모크 · 배포 게이트 · DayPilot 백엔드 · 프론트 빌드 · Streamlit `AppTest` 3종 *(Round 1 실측 + Round 2 실행 코드 `581`파일 SHA-256 100% 불변 확인)* | `6 passed`(`0`) · `DEPLOY_ALLOW`(`0`) · `27 passed`(`0`) · `tsc && vite build`(`0`) · `AppTest` `unit-03`/`04`/`05` **`3/3 PASS`**(`0`) + Round 2 실행 코드·데이터 SHA-256 **100% 동일** | **PASS** |
| **소스 불변성 & 임시 자원 정리** | 보호 대상 `583`개 파일 (`web/` · `notebooks/` · `src/` · `data/` · `apps/` · `tests/` · `scripts/` · `deploy/` · `.github/` · 문서 · 잠금 파일) | Round 2 감사 전·후 통합 SHA-256 `deb57f1d...` **100% 일치 (바이트 변경 `0`)**, 임시 PG 스키마 `18`개 `DROP` 및 외부 스크래치 전량 삭제 | **PASS** |

---

## 1. Round 1 `P1` 결함 2건 수리 재검증 상세 (`P1-01` · `P1-02` → 전수 해소)

| 결함 ID | 수리 대상 파일 (Round 1 → Round 2 원시 SHA-256) | Round 1 지적 사항 | Round 2 독립 재검증 실측 근거 (파서 · `jsdom` 컨테이너 · 패리티) | 재검증 판정 |
|---|---|---|---|---|
| **`P1-01`** | [05-session-auth-and-thread-ownership-guard.html](../../web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html#L113-L121)<br>(`2ab87697...` → `e9a4aa2a...116b22eb`) | `L118` `</div>`(`.nb-output` 종료) 직후 `L119` 잉여 `</div>` 1줄로 인해 `<main class="content-wrap">` 및 `<div class="layout">` 조기 종료 | • `L113~118` `<div class="nb-output">...</div>` 직후 잉여 `</div>` 제거 확인 (`315`줄 → `314`줄), `L308~310` `#lesson-footer` → `</main>` → `</div>` 정상 대응<br>• `StrictHTMLAuditor` 태그 스택 불일치 **`0`건**<br>• `jsdom` 실측: `layout.contains(main) === true`, **`main.contains(footer) === true`**, `body` 직하위 자식 `["DIV.reading-progress", "HEADER.topbar", "DIV.layout"]` 3개만 정확히 유지<br>• 해당 페이지 일반 코드 4블록 · 무트림 출력 4블록 노트북(`09-05.ipynb`)과 **100% Raw-Exact 일치** 유지 | **RESOLVED (PASS)** |
| **`P1-02`** | [06-web-dom-events-and-state-rendering.html](../../web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html#L153-L203)<br>(`d25f278c...` → `16f93051...951a70fc`) | `L161` 및 `L202` 잉여 `</div>` 2줄로 인해 `<main class="content-wrap">` 및 `<div class="layout">` 조기 종료 | • `L153~160` 및 `L191~200` `<div class="nb-output">...</div>` 직후 잉여 `</div>` 2줄 모두 제거 확인 (`276`줄 → `274`줄), `L268~270` `#lesson-footer` → `</main>` → `</div>` 정상 대응<br>• `StrictHTMLAuditor` 태그 스택 불일치 **`0`건**<br>• `jsdom` 실측: `layout.contains(main) === true`, **`main.contains(footer) === true`**, `body` 직하위 자식 `["DIV.reading-progress", "HEADER.topbar", "DIV.layout"]` 3개만 정확히 유지<br>• 해당 페이지 일반 코드 5블록 · 무트림 출력 5블록 노트북(`09-06.ipynb`)과 **100% Raw-Exact 일치** 유지 | **RESOLVED (PASS)** |

---

## 2. Audit 1 상세 결과: 구형 도메인(`VoiceNote`/`A100`/SRE) 및 금지 레거시 HITL 전수 근절 검증

### 2.1 금지 레거시 마커 전수 스캔 (`web/**`, `notebooks/**`, `src/**`, `data/**`, `apps/**`, `tests/**`, `scripts/**`, `deploy/**`, `.github/**`, `README.md`, `docs/*.md`)

활성 텍스트·노트북·코드 `431`개 파일(노트북은 코드·마크다운·출력·트레이스백 전 필드 파싱), `data/docs/*.pdf` `5`종(`pypdf` 전체 텍스트 추출), 영속 ChromaDB `28`종(`immutable=1` 읽기 전용 SQLite 전문·메타데이터 조회), `data/faiss_u03_10`(`docstore.json` + `index.faiss`) 전수 대조 결과는 다음과 같다.

| 구분 | 검사 대상 심볼 / 문자열 (대소문자 무관) | 활성 소스(`431`개) | `5`종 PDF 본문 | `28` ChromaDB + FAISS | `24`종 SVG | 판정 |
|---|---|---:|---:|---:|---:|---|
| 레거시 도메인 ① | `voicenote` | `0` | `0` | `0` | `0` | **PASS** |
| 레거시 도메인 ② | `보이스노트` | `0` | `0` | `0` | `0` | **PASS** |
| 레거시 도메인 ③ | `a100` (구형 제품코드 `A100`) | `0` | `0` | `0` | `0` | **PASS** |
| 레거시 도메인 ④ | `침수` | `0` | `0` | `0` | `0` | **PASS** |
| 레거시 도메인 ⑤ | `배타 락` *(추가 확인: `배타락`, `배타적 락`, `녹음기`, `보이스레코더`, `방수등급` 모두 `0`)* | `0` | `0` | `0` | `0` | **PASS** |
| 레거시 도메인 ⑥ | `tosspay_fee` | `0` | `0` | `0` | `0` | **PASS** |
| 레거시 스킬 ⑦~⑨ | `water-damage-warranty` · `refund-policy-check` · `vip-escalation-sop` | `0` | `0` | `0` | `0` | **PASS** |
| 구형 V10 HITL ①~⑤ | `pending_approvals` · `claim_token` · `lease_expires_at` · `HitlApprovalModal` · `run_agent_simulation` | `0` | `0` | `0` | `0` | **PASS** |

> 참고: `data/skills/`는 신규 프레시마켓 표준 SOP 3종(`cold-chain-thaw-policy/SKILL.md`, `return-policy-check/SKILL.md`, `vip-compensation-sop/SKILL.md`)으로 완전 교체되었음을 확인했다.

### 2.2 `data/docs/` PDF 5종 및 `web/assets/images/*.svg` 24종 검증

- **`data/docs/` 파일 구성**: 정확히 요구된 **5종 PDF만 존재**하며 `voicenote_*.pdf`는 **`0`개**이다.
  1. `freshmarket_p100_guide_v1.pdf` (`3`쪽 · 구약관 `v1.0` · `67506b7f...ccec33e`)
  2. `freshmarket_p100_guide_v2.pdf` (`3`쪽 · 개정약관 `v2.0` · `1d44e37a...334fda3`)
  3. `freshmarket_b200_guide_v2.pdf` (`1`쪽 · 일반택배 베이직 `v2.0` · `de503bdd...ec7d24b`)
  4. `freshmarket_p100_fee_and_chart_v2.pdf` (`1`쪽 · 병합 단가표 + 월평균 500건 CS 클레임 PNG 막대 차트 · `5c958efd...0f65b223`)
  5. `spri_ai_brief_2023_12.pdf` (`23`쪽 · `21b3bcd0...94f65da59`)
- **SVG 다이어그램 24종**: `web/assets/images/*.svg` **24개 파일 전수** `xml.etree.ElementTree.parse` 파싱 오류 **`0`건**, 레거시 문자열 **`0`건**, 내부 QA 마커 유출 **`0`건**을 확인했다.

---

## 3. Audit 2 상세 결과: V10 핵심 아키텍처 불변 조건 보존 검증

### 3.1 3단계 정본 HITL 계보 & 프로덕션 확장 보존 확인

| 계층 / 단원 | 필수 불변 요건 | V11 실측 증적 | 판정 |
|---|---|---|---|
| **Tier 1 (`Unit 05-07`)** | `interrupt_before=["tools"]`, `snapshot.next`, `stream(None, config)` 재개, `get_state_history` 진짜 타임 트래블 재실행, Tier 2 진화 동기 | [07_checkpointer_and_threads.ipynb](../../notebooks/unit-05/07_checkpointer_and_threads.ipynb) 및 [07-checkpointer-and-threads.html](../../web/pre-mid/unit-05/07-checkpointer-and-threads.html#L354-L405): 주말 브런치 예약 일상 예제로 전환되면서도 `interrupt_before=["tools"]` → `snapshot.next == ('tools',)` → `.stream(None, config_hitl)` 재개 → `to_replay.config` 타임 트래블 분기 재실행 및 `Unit 08-13` `HumanInTheLoopMiddleware` 진화 동기 서술 100% 보존 | **PASS** |
| **Tier 2 (`Unit 08-13`)** | 무-DB `create_agent` + `HumanInTheLoopMiddleware` 주축, `HITLRequest`(`action_requests`/`review_configs`), 4대 결정(`approve`/`edit`/`reject` 자가교정/`respond`), SQL·금전 `edit` 금지, 1:1 병렬 매핑, `InterruptOnConfig(when=...)`, 커스텀 `interrupt()` 3원칙(~15%) | [13_read_write_separation_and_hitl_interrupt.ipynb](../../notebooks/unit-08/13_read_write_separation_and_hitl_interrupt.ipynb) (7개 코드 셀 총 `501`줄 중 미들웨어 `424`줄=`84.6%`, 저수준 `interrupt()` 비교 `77`줄=`15.4%`): 무-DB(`post_mid_db`/`psycopg` `0`건), `HITLRequest` 두 축 확인, `approve`/`edit`/`reject`(SQL `LIMIT 100` 자가교정)/`respond` 4결정 완비, `execute_sql` `allowed_decisions=["approve", "reject"]`(`edit` 금지), 병렬 2건 1:1 매핑, `InterruptOnConfig(when=...)` 임계값 분기 및 커스텀 노드 `interrupt()` 3원칙 대조 보존 | **PASS** |
| **Tier 3 & 평가·하네스 (`09` · `10B-03` · `08-16` · `11-04` · `12`)** | `care_agent_api.py` & `static/index.html` 정본 미들웨어, `10B-03` `create_deep_agent` 수렴, `08-16`·`11-04` 실제 그래프 구동, `Unit 12` `BulkConfirmModal.tsx`, `COURSE_NAV` `"HITL"` 검색 | • [care_agent_api.py](../../apps/unit-09/care_agent_api.py#L970-L995): 프레시마켓 도메인 위에서 `HumanInTheLoopMiddleware`(`execute_refund_ticket`: `["approve", "reject"]`, `send_customer_notice`: `["approve", "edit", "reject"]`) + `AsyncPostgresSaver` + `pg_try_advisory_lock` 그대로 유지<br>• [static/index.html](../../apps/unit-09/static/index.html#L102-L203): `HITLRequest.review_configs[0].allowed_decisions` 동적 버튼 렌더링·`Object.freeze`·`restoreThreadState` 유지<br>• `08-16`(인메모리 `OrderLedger` + `create_agent`), `10B-03`(`create_deep_agent` 내부 `HumanInTheLoopMiddleware` 단언), `11-04`(`uq_active_refund_per_order` 부작용 감사), [BulkConfirmModal.tsx](../../apps/daypilot/frontend/src/components/BulkConfirmModal.tsx)(`HITL` 오표기 `0`건) 전수 확인<br>• `jsdom` `#sidebar-search-input`에 `"HITL"` 입력 시 `08-13`, `09-08`, `10B-03`, `11-04` 노출 확인 | **PASS** |

### 3.2 후반부 무-DB 문법 우선(Syntax-First) 분리 전수 확인 (`26`개 무-DB NB + `09-02`)

| 검증 그룹 | 대상 단원 목록 | 코드/노트북/HTML 내 `post_mid_db` | `init_care_desk_schema` | `psycopg` | 판정 |
|---|---|---:|---:|---:|---|
| **핵심 12종 무-DB 노트북** | `08-03`, `08-03b`, `08-05`, `08-11`, `08-12`, `08-13`, `08-14`, `08-15`, `08-16`, `09-07`, `11-02`, `11-03` | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | **PASS** |
| **추가 14종 무-DB 노트북** | `08-01`, `08-04`, `08-06`, `08-07`, `08-08`, `08-09`, `08-10`, `09-06`, `09-09`, `10B-01`, `10B-02`, `10B-03`, `11-05`, `11-07` | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | **PASS** |
| **순수 영속 계층 (`09-02`)** | `notebooks/unit-09/02_postgressaver_and_postgresstore_persistence.ipynb` | URI 헬퍼 `1`회 | **`0` (비즈니스 테이블 `0`개)** | 빈 스키마 생성 `2`회 | **PASS** *(빈 `care_u09_02`에 LangGraph 영속 6테이블만 생성 확인)* |

---

## 4. Audit 3 상세 결과: 전수 구조 · Raw-Exact 패리티 · `jsdom` 인터랙션 · 시수 검증 (Round 2 전수 재실행 완료)

### 4.1 정량 전수 감사 집계표 (`160` HTML · `132` NB · `24` SVG — Round 2 기준)

| 검증 항목 | 전수 모수 | Round 2 실측 결과 | 위반 건수 | 판정 |
|---|---:|---|---:|---|
| `.ipynb` JSON 유효성 및 `.ipynb_checkpoints` 잔존 여부 | `132`개 NB | `132 / 132` 유효 JSON, `.ipynb_checkpoints` `0`개 | `0` | **PASS** |
| 코드 셀 컴파일(`compile(..., PyCF_ALLOW_TOP_LEVEL_AWAIT)`) | `917`개 코드 셀 | `917 / 917` 100% 컴파일 성공 (빈 셀 `0`개) | `0` | **PASS** |
| 코드 셀 실행 완료(`execution_count >= 1`) | `917`개 코드 셀 | `917 / 917` 100% 실행 완료 | `0` | **PASS** |
| 미처리 에러(`output_type == "error"` / `Traceback`) · `# TODO` · `._collection` | `917`개 코드 셀 + 전 소스 | 미처리 에러 `0` · 스트림 `Traceback` `0` · `# TODO` `0` · `._collection` `0` | `0` | **PASS** |
| 정규 레슨(`132`편) 비-보충 `.code-block-header + pre > code` **Raw-Exact 일치** | `598`개 블록 | **`598 / 598` (`.strip()` 없이 단일 노트북 코드 셀 `source`와 100% 일치)** | `0` | **PASS** |
| 정규 레슨(`132`편) `.nb-output-pre` **무트림(`unstripped`) Raw-Exact 일치** | `597`개 블록 | **`597 / 597` (`stdout` `589`건 + Streamlit 경고 시연 `stderr` `8`건, 말미 `\n`까지 100% 일치)** | `0` | **PASS** |
| `data-code-role="supplement"` 보충 코드 메타데이터 및 원본 정합성 | `8`개 블록 | **`8 / 8`** (`header`↔`pre` 속성 일치 · `app-excerpt` `5`건 원본 실존 및 V11 `프레시마켓`/`등급=` 동기화 · `terminal-command` `3`건 유효) | `0` | **PASS** |
| 전역 네비게이션 매핑 (`HTML` ↔ `COURSE_NAV` ↔ `body[data-page]`) | `160`페이지 | **`160 == 160 == 160`** (대칭차집합 `0`건; 정규 `132` + 가이드/인덱스/특강 `28`) | `0` | **PASS** |
| 로컬 링크 · 앵커(`#id`) · 이미지/스크립트 경로 무결성 | `160`페이지 | 깨진 로컬 `href`/`src`/`#id` **`0`건** (문서 4종 내 백틱 경로 참조 누락도 `0`건) | `0` | **PASS** |
| **HTML 태그 스택(`StrictHTMLAuditor`) 및 `.layout > main` 컨테이너 무결성** | `160` HTML + `static/index.html` | **`161 / 161` 태그 스택 오류 `0`건** · 전 레슨 페이지 `layout.contains(main) === true` & `main.contains(footer) === true` 확인 | **`0`** | **PASS** |
| `.code-hl` 강조 스팬 무결성 (`data-tip` 누락 · `<15`자 · 내부 `\n`) | `1,575`개 스팬 | 누락 `0` · `<15`자 `0` (최소 `57`자, 평균 `158.9`자) · 내부 `\n` `0` · 코드 동일 문구 `0` | `0` | **PASS** |
| Node `v26.10.0` + `jsdom` 전수 `160`페이지 팝업 · `‹/›` · 3탭 · 클립보드 복사 순수성 (Round 2 재실행) | `160`페이지 (`1,348` 코드블록 · `1,468` 그룹 · `691` 복사 버튼) | 초기화·조작 전후 텍스트 변형 `0` · 레이아웃 이탈 `0` · `1,468` 그룹 오픈 및 `512` 다중 그룹 `‹/›` 이동 오류 `0` · `13`개 3탭 동기화 오류 `0` · **`691 / 691` 복사 시 `data-tip` 누출 `0`건(원문 100% 일치)** | `0` | **PASS** |
| 커리큘럼 시수(`336h + 264h = 600h`, 총 `960h`) & 패키지 잠금 불변 | 문서 4종 + 웹 가이드 + `pyproject.toml`/`uv.lock` | 전반부 `336h` + 후반부 `264h` = 정규 `600h` (총 `960h`) 불변; `pyproject.toml`·`uv.lock` 바이트 불변 | `0` | **PASS** |
| 학생 노출 HTML·노트북 내부 QA 마커(`V8`, `V9`, `V10`, `V11`, `P0`, `P1`, `Raw-Exact`) 유출 | `160` HTML + `132` NB + `24` SVG | 내부 QA 마커 유출 **`0`건** *(참고: `03-14b` 표 출력의 `프레시패스 P1...`은 `프레시패스 P100`의 말줄임표 절단 문자열임 확인)* | `0` | **PASS** |

### 4.2 단원별 `.code-hl[data-tip]` 해설 분포표 (`160` HTML · `1,575` 스팬)

| 단원 | HTML 페이지 수 | `.code-hl` 스팬 수 | 최소 `data-tip` 길이(자) | 평균 `data-tip` 길이(자) | 누락 / `<15`자 / 내부 개행 |
|---|---:|---:|---:|---:|---:|
| `guide` | 3 | 2 | 166 | 181.5 | `0 / 0 / 0` |
| `unit-01` | 16 | 126 | 82 | 168.3 | `0 / 0 / 0` |
| `unit-02` | 14 | 103 | 120 | 172.9 | `0 / 0 / 0` |
| `unit-03` | 20 | 155 | 87 | 180.0 | `0 / 0 / 0` |
| `unit-04` | 12 | 92 | 116 | 188.8 | `0 / 0 / 0` |
| `unit-05` | 14 | 109 | 103 | 177.9 | `0 / 0 / 0` |
| `unit-06` | 11 | 117 | 65 | 137.4 | `0 / 0 / 0` |
| `unit-07` | 7 | 75 | 138 | 196.7 | `0 / 0 / 0` |
| `unit-08` | 18 | 230 | 66 | 120.8 | `0 / 0 / 0` |
| `unit-09` | 10 | 99 | 84 | 186.2 | `0 / 0 / 0` |
| `unit-10` | 9 | 102 | 87 | 160.6 | `0 / 0 / 0` |
| `unit-10b` | 4 | 42 | 62 | 129.4 | `0 / 0 / 0` |
| `unit-11` | 9 | 154 | 57 | 122.5 | `0 / 0 / 0` |
| `unit-12` | 13 | 169 | 122 | 168.6 | `0 / 0 / 0` |
| **합계** | **`160`** | **`1,575`** | **최소 `57`자** | **`158.9`** | **`0 / 0 / 0`** |

---

## 5. Audit 4 상세 결과: 5대 자동화 앱 & 회귀 테스트 스위트 증적 (Round 1 실측 + Round 2 실행 코드·데이터 해시 100% 불변 확인)

- **실측 시점 및 범위 구분**: 아래 5대 자동화 스위트는 **Round 1 전수 감사에서 직접 라이브 구동하여 전수 Exit Code `0`을 실측**했다. 이후 수리는 순수 정적 마크업 2개 파일(`web/post-mid/unit-09/05-...html` 및 `06-...html`의 잉여 `</div>` 3줄 제거)에만 한정되었으며, Round 2 재검증에서 **`notebooks/**`, `src/**`, `data/**`, `apps/**`, `tests/**`, `scripts/**`, `deploy/**`, `.github/**`, `pyproject.toml`, `uv.lock` 및 나머지 `197`개 `web/**` 파일까지 총 `581/581`개 파일의 SHA-256 해시가 Round 1과 100% 동일함**(§6.1 표 참조)을 검증했다.

| 번호 | 실행 명령 (Round 1 라이브 실측) | 통과 항목 및 핵심 검증 결과 | 소요 시간 | 종료 코드 | 판정 |
|---:|---|---|---:|---:|---|
| 1 | `.venv/bin/pytest tests/test_care_service_smoke.py -v` | **`6 passed`** (프레시마켓 4대 비즈니스 테이블 · `401/403/404` · `HITLRequest` 재시작 복원 · `execute_refund_ticket` `edit` `400` 차단 · 동시 재개 `[200, 409]` · `reject` 무변경 · 다중 인스턴스 `pg_try_advisory_lock` · PII/인젝션 방어) | `7.73s` | `0` | **PASS** |
| 2 | `.venv/bin/python scripts/run_deploy_gate.py` | **`"decision": "DEPLOY_ALLOW"`** (`checked_cases: 2`, `p95_latency_sec: 0.1018`, `avg_cost_per_1k_usd: 0.1706`, `reasons: []`) | `< 1.0s` | `0` | **PASS** |
| 3 | `PYTHONPATH=apps/daypilot/backend/src .venv/bin/pytest apps/daypilot/backend/tests -v` | **`27 passed`** (3대 에이전트 가드/훅 · FastMCP · 멀티테넌트 `401/403/404` · `bulk_confirm` 6중 동시 `[200, 409×5]` 원자성 · SSE 브리핑 · 도메인 TDD) + 보조 `check_api_types.py` `3 enums & 14 models 100% synchronized` (`exit 0`) | `1.97s` | `0` | **PASS** |
| 4 | `cd apps/daypilot/frontend && npm run build` | **`tsc --noEmit && vite build` 성공** (`35 modules transformed`, 프로덕션 번들 정상 생성) | `0.39s` | `0` | **PASS** |
| 5 | Streamlit `AppTest` 스모크 검증 (`unit-03` · `unit-04` · `unit-05` 3종) | • [01_rag_chatbot.py](../../apps/unit-03/01_rag_chatbot.py): `P100 v2.0` `14일` 출처 인용 답변 · 사이드바 메트릭 즉시 갱신 · 스마트 냉장고 앱 미기재 질문 `보류` · 대화 초기화 **PASS** (`15.84s`)<br>• [01_workflow_inspector.py](../../apps/unit-04/01_workflow_inspector.py): 올리브 키친 `라우팅`(`clarification_branch`, 누락 슬롯 3종 추출) 및 서울숲 피크닉 `프롬프트 체이닝`(3단계 추적) **PASS** (`9.10s`)<br>• [01_langgraph_rag_app.py](../../apps/unit-05/01_langgraph_rag_app.py): 프리셋 ①(`generated`, `P100 · v2.0`, `14일`) 및 프리셋 ③(`abstained`, `보류`) **PASS** (`20.64s`, 저장소 `data/` 오염 방지를 위해 바이트 동일 임시 사본에서 구동) | `45.58s` | `0` | **PASS** |

---

## 6. SHA-256 소스 무변경 증명 (Immutability Proof) & 임시 자원 정리

Round 2 재검증 착수 직전과 본 보고서 갱신 직후에 보호 대상 전체 **`583`개 파일**(`node_modules`, `dist`, `__pycache__`, `.pytest_cache` 등 런타임 캐시 제외)의 SHA-256 해시를 전수 산출·대조한 결과 **Round 2 재검증 중 추가 `0`건 · 삭제 `0`건 · 바이트 변경 `0`건**이며, 동시에 Round 2 매니페스트에서 `09-05.html`과 `09-06.html` 2개 파일의 해시만 Round 1 값으로 대입하면 Round 1 전체 통합 해시(`19a30cf7b79ab1985d6c26a120ff6530f6669e98e9a76d1428889165d0868799`)가 정확히 복원됨으로써 **나머지 `581/581`개 모든 파일이 Round 1과 100% 동일함**을 수학적으로 증명한다.

### 6.1 Round 1 대비 수리 범위 및 Round 2 감사 전·후 SHA-256 대조표

| 보호 대상 경로 | 파일 수 | Round 1 SHA-256 | Round 2 재검증 전 SHA-256 | Round 2 재검증 후 SHA-256 | Round 1 대비 / Round 2 불변성 |
|---|---:|---|---|---|---|
| **전체 보호 대상 통합 매니페스트** | **`583`** | `19a30cf7b79ab1985d6c26a120ff6530f6669e98e9a76d1428889165d0868799` | `deb57f1df58ce24578a83da9560d7164b2fe2c63725f4ce5e668a7710e507142` | `deb57f1df58ce24578a83da9560d7164b2fe2c63725f4ce5e668a7710e507142` | `09-05`·`09-06` 2파일만 수리 · **R2 전·후 100% 동일 (`0`바이트 변경)** |
| `web/**` (`160` HTML + `24` SVG + CSS/JS/스크린샷) | `199` | `d32ac8438317b013f975bd9717e18309a648b24673e2af73ce5d54c782bc0e4c` | `6c9189f4138b4183824779ecd8fca18ac80fc0a672fd093e4883300da108485a` | `6c9189f4138b4183824779ecd8fca18ac80fc0a672fd093e4883300da108485a` | `09-05`·`09-06` 외 `197`파일 R1과 동일 · **R2 전·후 100% 동일** |
| `notebooks/**` (`132` `.ipynb`) | `132` | `6b0ff29ee7e3d669159d541df89312f69528f0c4a302aa09041c1beb7c213a1a` | `6b0ff29ee7e3d669159d541df89312f69528f0c4a302aa09041c1beb7c213a1a` | `6b0ff29ee7e3d669159d541df89312f69528f0c4a302aa09041c1beb7c213a1a` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `src/**` | `4` | `36444517f7eb281324e5734c21f85d4698ffa2db4895ce8c1181d904ebe38962` | `36444517f7eb281324e5734c21f85d4698ffa2db4895ce8c1181d904ebe38962` | `36444517f7eb281324e5734c21f85d4698ffa2db4895ce8c1181d904ebe38962` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `data/**` (`5` PDF + `28` ChromaDB + `1` FAISS + `eval/` + `skills/`) | `160` | `dee06f3bae086fea333f58b355ccdf834b11033b5ea5aab4e081fde4a074c88f` | `dee06f3bae086fea333f58b355ccdf834b11033b5ea5aab4e081fde4a074c88f` | `dee06f3bae086fea333f58b355ccdf834b11033b5ea5aab4e081fde4a074c88f` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `apps/**` (`10` 실행 앱 전체 소스) | `74` | `60aa0d2365bef02b3c5af4c8a70f3c0cc2aa156291022c858dbbf2f6820ae1b6` | `60aa0d2365bef02b3c5af4c8a70f3c0cc2aa156291022c858dbbf2f6820ae1b6` | `60aa0d2365bef02b3c5af4c8a70f3c0cc2aa156291022c858dbbf2f6820ae1b6` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `tests/**` | `1` | `c13c590159642ee9a350acaf151ead017ddca581b3f330ff9d074c408f9318f9` | `c13c590159642ee9a350acaf151ead017ddca581b3f330ff9d074c408f9318f9` | `c13c590159642ee9a350acaf151ead017ddca581b3f330ff9d074c408f9318f9` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `scripts/**` | `2` | `95bbb9ccb844783458531eda58cda8201dacba370aea79cd518eb2577a1a6f4d` | `95bbb9ccb844783458531eda58cda8201dacba370aea79cd518eb2577a1a6f4d` | `95bbb9ccb844783458531eda58cda8201dacba370aea79cd518eb2577a1a6f4d` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `deploy/**` | `4` | `52ca715596e607771addaeafb97f1d5efd0bfe529ae8e060c902a9343707abbc` | `52ca715596e607771addaeafb97f1d5efd0bfe529ae8e060c902a9343707abbc` | `52ca715596e607771addaeafb97f1d5efd0bfe529ae8e060c902a9343707abbc` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `.github/**` | `1` | `0180fa0f895cf9dfc8ba00574529bfd6fac37744814be95466052f2b2a2a2688` | `0180fa0f895cf9dfc8ba00574529bfd6fac37744814be95466052f2b2a2a2688` | `0180fa0f895cf9dfc8ba00574529bfd6fac37744814be95466052f2b2a2a2688` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `README.md` | `1` | `b43cc2dfc927d67946c7cb37697d43c4c9c5abeeda5b93981c3d058b003cb17d` | `b43cc2dfc927d67946c7cb37697d43c4c9c5abeeda5b93981c3d058b003cb17d` | `b43cc2dfc927d67946c7cb37697d43c4c9c5abeeda5b93981c3d058b003cb17d` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `docs/curriculum.md` | `1` | `37db1ba5cf773440d54e534f8da4a6b3564401ca29b4d5d368143c03042723a9` | `37db1ba5cf773440d54e534f8da4a6b3564401ca29b4d5d368143c03042723a9` | `37db1ba5cf773440d54e534f8da4a6b3564401ca29b4d5d368143c03042723a9` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `docs/pre-mid-textbook-plan.md` | `1` | `36e505706a3bc61377df72c663de201aadc8c1b911bd8f0a7e3e7e9e89420b50` | `36e505706a3bc61377df72c663de201aadc8c1b911bd8f0a7e3e7e9e89420b50` | `36e505706a3bc61377df72c663de201aadc8c1b911bd8f0a7e3e7e9e89420b50` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `docs/post-mid-textbook-plan.md` | `1` | `39fed82f038c4cce2fad0653f4902d0ca9f1b5bf2b1678214f9fc7b2a5bff76f` | `39fed82f038c4cce2fad0653f4902d0ca9f1b5bf2b1678214f9fc7b2a5bff76f` | `39fed82f038c4cce2fad0653f4902d0ca9f1b5bf2b1678214f9fc7b2a5bff76f` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `pyproject.toml` | `1` | `71ec85a4d084a4d565588315ea9879f22b77ceb15dc2010050f822aef3f0647e` | `71ec85a4d084a4d565588315ea9879f22b77ceb15dc2010050f822aef3f0647e` | `71ec85a4d084a4d565588315ea9879f22b77ceb15dc2010050f822aef3f0647e` | **Round 1 · R2 전 · R2 후 100% 동일** |
| `uv.lock` | `1` | `6fe47fb56fb841c59fd4f4f43df46a4c81e4aeec69d9c07a1939de8816b67982` | `6fe47fb56fb841c59fd4f4f43df46a4c81e4aeec69d9c07a1939de8816b67982` | `6fe47fb56fb841c59fd4f4f43df46a4c81e4aeec69d9c07a1939de8816b67982` | **Round 1 · R2 전 · R2 후 100% 동일** |

### 6.2 수리된 2개 HTML 파일 원시 SHA-256

| 파일 경로 | Round 1 SHA-256 | Round 2 감사 전·후 SHA-256 | 비고 |
|---|---|---|---|
| `web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html` | `2ab8769764a0ab58bb83bd1cb4c1cbfb084750a3b068ea449722344556c18552` | `e9a4aa2a6d918c9a1a4cabc2728ea17f7ca4ebde79af90b2df6fb274116b22eb` | `P1-01` 해소 (`L119` 잉여 `</div>` 제거) |
| `web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html` | `d25f278cf53567aa0060b6760eb9b8ebbc0078548ad78c683a05f4010af5d240` | `16f93051053e1149aa121bff92d6a818c1726575a9d1bffd3a357023951a70fc` | `P1-02` 해소 (`L161`·`L202` 잉여 `</div>` 제거) |

### 6.3 환경 및 임시 산출물 정리 확인

1. **PostgreSQL 회귀 테스트 임시 스키마 정리**: Round 1 회귀 테스트가 생성·사용했던 임시 스키마 `18`개는 Round 1 종료 시점에 전량 `DROP SCHEMA IF EXISTS ... CASCADE`로 제거 완료했으며, Round 2에서는 PostgreSQL에 어떠한 쓰기 작업도 수행하지 않았다.
2. **임시 스크래치 파일 전량 삭제**: 저장소 외부 아티팩트 스크래치 경로에 생성했던 Round 2 해시 매니페스트 등을 전량 삭제하고, 저장소 내 감사 산출물이 본 보고서(`docs/reviews/v11-everyday-examples-qa-review.md`) 단 1개뿐임을 최종 검증했다.
