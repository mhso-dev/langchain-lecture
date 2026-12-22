# 후반부 개편 계획 — Gemini 담당 구역 (Unit 07 · Unit 10B)

기준 문서: `docs/post-mid-reorganization.md` (후반부 정규 53~85일 · 264h 유지, 그중 53~65일 13일 · 104h = Unit 07 96h + Deep Agents 10B 8h).

## 1. 학생 목표
- **53~54일차 (`Unit 07-01~03b`, 16h)**: `Function Calling` · `Retriever Tool` · `create_agent` · 6단계 미들웨어 훅으로 자율 에이전트의 뼈대를 세운다.
- **55일차 (`Unit 10B-01~03`, 8h · Deep Agents 선체험)**: DB·Docker 실행·배포 선수 조건 없이, 배터리 내장형 하네스(`create_deep_agent`)의 가상 파일 시스템 오프로딩·`AGENTS.md`/`SKILL.md`·`SubAgent`·`interrupt_on`·`$0` 단위 테스트를 먼저 체험해 후반부 전체 청사진을 잡는다.
- **56~65일차 (`Unit 07-04~16`, `MP-10·11`, 80h)**: 55일차에 체험한 하네스 부품을 바닥 원리부터 직접 조립한다(적시 스킬 → 기억 압축·Store → MCP → 멀티에이전트·서브에이전트 → `HumanInTheLoopMiddleware`와 제공 앱 검증(`13b` 2h) → 인젝션/PII 보안 → GEV 계약 검증 → 실행 궤적·외부 상태 단언).
- **부록 D · 선택 심화 (정규 시수 외 · 원위치 보존)**: `07-15b`, `07-15c`(TypeSafe `Jev`), `MP-12`, `10B-04`(Pandas EDA)는 파일 경로와 자료 번호를 유지한 채 정규 진도에서 분리하고 `/appendix-d/index.html`로 안내한다.

## 2. 53~65일차 재배치 시간표 (총 104.0h = Unit 07 96h + 10B 8h)

| 일차 | 정규 배정 구성 | 정규 합계 | 스터디 심화 · 도전 확장 (정규 외) |
|---|---|---:|---|
| 53일차 | 07-01강(4h) + 07-02강(4h) | 8.0h | — |
| 54일차 | 07-03강(3h) + 07-03a-2강(1h) + 07-03b강(4h) | 8.0h | 03a-2강 심화(1h) |
| **55일차** | **Deep Agents 10B-01강(2h) + 10B-02강(3h) + 10B-03강(3h)** | **8.0h** | 10B-04강(부록 D · 선택 심화) |
| 56일차 | 07-04강(5h) + 07-05강 전반(3h) | 8.0h | — |
| 57일차 | 07-05강 후반(2h) + 07-06강(6h) | 8.0h | — |
| 58일차 | 07-07강(5h) + 07-08강(3h) | 8.0h | 08강 심화(2h) |
| 59일차 | MP-10 필수(2h) + 07-09강(5h) + 07-09b강(1h) | 8.0h | 09b강 심화(1h) · MP-10 도전 확장 |
| 60일차 | 07-10강(6h) + 07-11강 전반(2h) | 8.0h | — |
| 61일차 | 07-11강 후반(4h) + 07-12강(4h) | 8.0h | — |
| 62일차 | 07-12b강(2h) + 07-12c강(3h) + 07-12d강(1h) + MP-11 필수(2h) | 8.0h | 12b·12d강 심화(각 1h) · MP-11 도전 확장 |
| 63일차 | 07-13강(6h) + **07-13b강(2h · 제공 Streamlit 앱 승인 검증)** | 8.0h | 13강 심화(1h) · 13b 앱 코드 확장 자율 |
| 64일차 | 07-14강(5h) + 07-15강 전반(3h) | 8.0h | — |
| 65일차 | 07-15강 후반(2h) + 07-16강(6h) | 8.0h | 07-15b·15c·MP-12(부록 D · 선택 심화) |

## 3. 선수관계 조정 및 브리지 설계
- **54일차 → 55일차 (`07-03b` → `10B-01`)**: `07-03b` 마무리에 55일차 Deep Agents(자료 10B) 선체험 안내 추가.
- **55일차 `Unit 10B` 미학습 개념 짧은 예습 보강 & 배포 뒤 전제 제거**:
  - `10B/index`: 아직 배우지 않은 4개념(`SKILL.md` 56일차 07-04 · `Store` 58일차 07-07 · `SubAgent` 60일차 07-11 · `interrupt_on` HITL 63일차 07-13)의 1분 예습 박스 추가, "Unit 07 수동 구현 완료·Unit 10 배포 완료" 과거형 전제 제거.
  - `10B-01`: `InMemoryStore`·파일 오프로딩 vs 요약 압축 짧은 예습 추가.
  - `10B-02`: `SKILL.md` 점진적 공개·`SubAgent` 격리 위임 짧은 예습 추가("56·60일차에 직접 구현할 원리 선체험").
  - `10B-03`: `HumanInTheLoopMiddleware`/`Command(resume=...)`·`Overwrite` 짧은 예습 추가. `DockerExecutionPolicy`는 실제 Docker 실행 없이 파이썬 설정 객체만 점검하고, `scripts/run_deploy_gate.py`·Unit 09 `/resume`·Unit 11 `AgentEvals`는 **앞으로 배울 후반부 예고**로 전환(설치·DB·배포 선수 조건 제거). 끝부분에 **56일차 `07-04` 복귀 안내** 추가.
- **56일차 복귀 (`07-04`~`16`)**: `07-04`·`12b`·`13` 등에서 `10B`를 미래형이 아닌 "55일차에 먼저 체험한 Deep Agents"로 정합화. `07-13b`는 기존 4h 구현에서 **사전 제공된 Streamlit 앱(`13b_step1~3_*.py`, `apps/unit-07/02_hitl_approval_chatbot.py`) 실행·조작·`AppTest` 검증 2h**으로 초점 정리(기존 코드·실습 셀·백지 훈련은 복습용으로 보존). `07-15` 마무리 다음 강의를 `07-16`(65일차)으로 직결하고 `15b·15c`는 부록 D 안내로 전환. `07-16`은 Unit 07 정규 완결 후 66일차 `Unit 08`(PostgreSQL) 진입 안내.
- **부록 D 4종 (`07-15b`, `07-15c`, `07-mp12`, `10b-04`)**: 원위치 유지, HTML·양쪽 노트북·슬라이드 JSON 배지에 `부록 D · 선택 심화` 반영, `/appendix-d/index.html`(`../../appendix-d/index.html`) 안내 배너 추가.

## 4. 편집 범위 및 검증 계획
- **편집 대상**: `web/post-mid/unit-07/*.html`, `web/post-mid/unit-10b/*.html`, `notebooks/unit-07/*.ipynb`, `notebooks-student/unit-07/*.ipynb`, `notebooks/unit-10b/*.ipynb`, `notebooks-student/unit-10b/*.ipynb`, `docs/slides-spec/post-mid/unit-07/*.json`, `docs/slides-spec/post-mid/unit-10b/*.json` (공유 파일·슬라이드 HTML 생성물·스크립트·git 조작 금지).
- **로컬 검증(자체 감사)**:
  1. `uv run python scripts/validate_student_notebooks.py --strict` (완성본↔학생용 대칭·문법·TODO 무결성)
  2. `uv run python scripts/check_notebook_web_sync.py` 대상 구역 점검 (웹 코드↔노트북 동기 유지 확인)
  3. Unit 07 + Unit 10B 전체 HTML·양쪽 노트북·슬라이드 JSON 간 일차/시수/부록 D 배지·`80일차` 잔존·배포 뒤 전제 잔존 자동 스캔
  4. `uv run pytest tests/test_notebook_web_sync.py tests/test_jev_lab.py -q` (로컬 무-DB 회귀 테스트)
