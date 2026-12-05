# v14 전수 검수 정밀 반영 보고서 (Aside 172페이지 정적 검토 기반 · 안 A)

- **작성일**: 2026-12-05
- **기준점 커밋(Baseline)**: `c1dda75` (`chore: snapshot textbook baseline before Aside review surgical fixes`)
- **적용 원칙**: 안 A (정규 600시간 전 구간 필수 위상 및 학습 호흡 보존 + 기술·스펙 오류, 보안·게이트 Fail-open, 코드↔저장출력↔해설 불일치, 과장 단정 수사 외과수술식 정밀 교정)
- **오케스트레이션 실행(`run_6b7543f8a1bd`)**: GPT(`codex`) 4개 태스크(`W2`, `W3`, `W5`, `W7`) + Claude(`claude`) 4개 태스크(`W1`, `W4`, `W6`, `W8`) 총 8개 격리 태스크 DAG 완주

---

## 1. 우선순위 핵심 수정 요약

### 1순위: 보안 과장 교정 · 훅 누락 보완 · 판정기 Fail-open 원천 차단
- **Unit 12-10 (`qa-security-auditor`)**: `Bash` / `run_command` 도구가 허용된 감사 서브에이전트를 `"쓰기 권한 완전 박탈"`이라 부르던 과장 수정 → 파일 편집 도구(`Edit`·`Write`·`MultiEdit`) 제거에 따른 **역할 분리 규약**과 OS 수준 쓰기를 막는 **읽기 전용 샌드박스(`sandbox_mode = "read-only"`)·명령 정책**을 본문·`data-tip`·3대 에이전트 설정 파일 전체에서 명확히 구분.
- **Unit 12-09 (`pre_tool_guard.py` · `stop_quality_gate.py`)**:
  - Antigravity 파일 쓰기 도구명(`write_to_file`, `multi_replace_file_content`)을 `WRITE_TOOLS`에 추가하고, `DAYPILOT_LOCK_TESTS=1` 상태에서 미등록 도구 우회 및 `git push origin main --force` 변형까지 차단.
  - `stop_quality_gate.py`에서 테스트 파일 삭제 시 해시 검증을 우회하던 `exists()` 구멍을 차단하고, 재진입 루프 방지 허용 동작과 로컬 보조 제동 vs 독립 CI 병합 차단 게이트의 책임을 정합화.
  - Claude `.claude/settings.json`의 `.env.*` 차단과 `.env.example` 공개 템플릿 허용 정책 일관화.
- **Unit 09-04 (`KoreanPIIStreamMasker`)**: 토큰/청크 조각마다 정규식을 독립 적용할 때 경계에 걸친 개인정보가 빠져나갈 수 있는 문제를 해결하기 위해 `post_mid_db.py`·`care_agent_api.py`·`care_agent_api_lite.py`에 슬라이딩 버퍼(`feed`/`flush`) 기반 스트리밍 PII 마스커를 도입하고 12,937건 경계 분할 회귀 테스트(`tests/test_streaming_pii_and_lifecycle.py`)로 검증.
- **Unit 10-02 · 10-08 (`uv` 잠금 정책)**: 공식 `uv` 문서 동작에 맞춰 잠금 파일 정합성 검증이 생략되는 `--frozen` 대신 `pyproject.toml`↔`uv.lock` 불일치를 즉시 차단하는 **`uv sync --locked` / `uv run --locked`**로 `deploy/unit-10/Dockerfile`, `.github/workflows/care-agent-ci.yml`, `deploy/unit-10/ci-cd-workflow.yml`, 노트북 감사기·본문을 일괄 통일.
- **Unit 06-09 · Unit 11 (`04b`·`05`·`05b`·`07`·`08`) · `scripts/run_deploy_gate.py`**:
  - 빈 후보/미등록 후보명·필수 페르소나 누락(`11-04b`), `NaN`/`Inf`/`bool` 비정상 수치(`06-09`, `11-05`, `11-05b`, `11-08`), 알 수 없는 `alert_status` 승격(`11-07`), 음수 지연값(`11-08`, `run_deploy_gate.py`)이 통과하던 모든 Fail-open 경로를 Fail-closed 검증으로 차단.

### 2순위: 코드 · 저장 실행 출력 · 본문 해설 불일치 및 실험 계약 수리
- **홈 · 가이드 (`G-01~03`)**: 전반부 가이드 `<title>` `88강 → 91편` 수정, 고정 제어 경로와 LLM 출력 비결정성 구분, 후반부 6종 문법 브리지의 자가 점검 성격 명확화.
- **Unit 01 ~ 02**: `01-03` `append` 반환값 재할당 구분, `01-07` 유한 리스트 `IndexError` vs 무한 루프 구분, `01-12` Factory 인스턴스 직접 등록 `TypeError` 교정, `02-05` 상한별 토큰 표·출력·해설 단일 실측 일치 및 `incomplete_details.reason` 분기, `02-06` 개행 우회 정규식 수정, `02-07` `None`/`ValidationError` 가드, `02-08·09·13` 응답 완료 확인 후 이력 저장 통일 및 `02-09` `"연속된 세 양의 홀수"` 전제 명시, `02-12` 초기화 가드 카드 보완.
- **Unit 03 ~ 04**: `03-02` 3줄 지시 일치, `03-05` 구판 표 항목(`신선도 보장 기간`) 보강, `03-08` 단위벡터 정규화 및 $d=\sqrt{2(1-\cos\theta)}$ 단조 역방향 관계 정정, `03-13c` 쪽 범위·`cached_tokens` 보존, `03-14·16` 리랭커·인용 포맷 설명 정합화, `03-14b` 표 행 누락·범주 오분류 실패 검수 명시, `04-00` `os.environ` 설명 교정, `04-02` 원문 외 전화번호 환각 실패 분리, `04-08` 수치 통일, `04-09·10` `max_chars=200`·`trace["draft"]`·제약 입구 검증, `04-11` `4개 패턴` 통일.
- **Unit 05 ~ 06**: `05-04` 단일 분기 vs `Send` 구분, `05-07` 모의 결제 원장 명시, `05-10·11` `verify_aspect_sufficiency` 직접 인용 가드 연결, `05-13` iOS 질문 `rewrite_strategy` 오염 수리, `06-03` `default` 모드 공정 인용 계약 부여, `06-08` `p95` 오름차순 95백분위 정의 교정, `06-10` 수리판 3가지 변경점(`use_model_filter=True` 포함) 명시.
- **Unit 07**: `07-02` `"가능" in "불가능"` 부정문 오판 수정 및 정규식 정화 한계 명시, `07-04·05` 스킬 선행 스텝 검증 및 `issue_code`별 요금표 일치, `07-06` `RemoveMessage`의 활성 상태 제거 vs 체크포인트 이력 잔존 구분 및 요약 출력 해설 일치, `07-08` 논리적 네임스페이스 격리 정정, `07-10·12b·12c` 응답 모순·미등록 주문 오류 처리, `07-13` `resolve()` 경로 탈출 차단, `07-14·15·16` 이메일 마스킹·원장 검증·`GRP-2026-102` 프롬프트 인자 버그 수정.
- **Unit 08 ~ 10B**: `08-01~06` SQL `NULL`·표준 `FILTER`·`Lost Update` 구분 및 `count_heartbeats_during` `try/finally` 정리, `09-01` 코사인 `-1~1`·오픈소스 `pgvector` 정정, `09-06·07` `4시간` 시수 통일 및 DOM 전체 재렌더링·경량 SSE 파서 범위 명시, `10-01·03·04·07` `HEALTHCHECK`·`db:5432` 라우팅·`pg_dump` fail-fast·`pytest` 종료코드 검증, `10B-01~03` 토큰 절감 비교 범위·프롬프트 설명 일치·`worktree cd` 누락 수정.
- **Unit 11 ~ 12**: `11-01~04` Trace 마스킹 vs 반환값 구분·양판본 인용 및 무근거 첫 쪽 fallback 제거·좌석 매처 정규화, `12-00~08·11·12` SSE 청크 정의·프롬프트 인젝션 경계·TS `strict` vs 명시적 `any`·Codex 동일 폴더 `AGENTS.override.md` 대체 규칙·`git restore .` 범위·EARS 정상 인용 vs `ABSTAIN` 분리·`math.ceil` 소수 초 올림·TOML 하이픈 문법·`guards.ts` 런타임 응답 검증 및 `apps/daypilot` 정본 발췌 39블록 완전 동기화.

---

## 2. 전역 무결성 검증 결과
- `scripts/check_notebook_web_sync.py --strict`: **145개 노트북 · 172편 HTML 오류 0건, 출력 불일치 0건 (`exit 0`)**
- 전 HTML `<span class="code-hl">` 태그 내부 선행 공백 오염: **172편 전수 검사 0건**
- 보호 공유 파일(`web/assets/css/style.css`, `web/assets/js/app.js`, `pyproject.toml`, `uv.lock`, `.env`) 변경: **0건**
- `scripts/run_deploy_gate.py`: 정상 후보 `DEPLOY_ALLOW (exit 0)` / 비유한 지표 변이 `DEPLOY_BLOCK (exit 1)` 확인
- `pytest tests/ -q`, `apps/daypilot` 백엔드 `pytest` · `check_api_types.py` · 프론트엔드 `tsc --noEmit`: 전 항목 통과

---

## 3. 2차 · 3차 회귀 재검토 반영 및 검수 사이클 최종 마감

- **2차 재검토 반영 (`104e5c4` · `run_2d3c3e1ee4bd`)**:
  - `02-13` 웹 코드 `OpenAIError` import 보완 및 미완료(`incomplete`) 질문·답변 쌍의 다음 턴 API 문맥 제외(`build_api_input`)
  - `03-14b` `P100` 3곳 복원, `03-15` 캐시 미적중 실측/적중 가정 비용 분리, `03-16` 12강 인용 형식 표기 정정, `03-05`·`04-01`·`10-02`·`11-01` 문구 정리
  - `11-05` `pareto_verdict_row` 비수치 거부 행 안전 포맷 보강 및 `Unit 12`(`09`·`10`·`12`) 교차 문구 통일
  - `Unit 05~06` 19개 페이지 97개 `.output-note` 친절 해설 복원·최신 수치 동기화 및 `06-07` `Q03` 과보류 트레이드오프 서론 반영
- **3차 최종 검토 반영 및 마감**:
  - 직전 우선 수정 3건 및 동반 수정 전량 `해결` 확인(신규 코드·수치 회귀 `0건`)
  - 잔여 문구 3곳(`05-07` `thread_id` 자동 복원 시 체크포인터 범위 한정, `06-05` `dev` 필터링 설명 통일, `06-03` 원인 계층 조사 완화)까지 최종 반영 후 프로덕션 배포 마감
