# SPEC-001 작업 목록

한 줄이 한 번의 작업 단위입니다. 끝나면 검증 명령을 돌려 확인한 뒤 `[x]`로 바꿉니다.
새 세션을 열어도 이 파일의 체크 표시만 보면 어디까지 했는지 알 수 있습니다.

- [ ] T1 기본 지침 — `AGENTS.md` · `CLAUDE.md` 작성 · 검증: `check_acceptance.py --stage S1`
- [ ] T2 명세 — `spec.md`의 요구사항 13개를 EARS 문장으로 · 검증: `python scripts/spec_tools.py lint`
- [ ] T3 RED 확인 — 테스트가 실패하는 것을 눈으로 확인 · 검증: `uv run pytest tests -q` (실패가 정상)
- [ ] T4 테스트 잠금 — `python scripts/agent_guards/stop_quality_gate.py --lock` · `BOARD_LOCK_TESTS=1`
- [ ] T5 도메인 구현 — `board/domain.py` · 검증: `uv run pytest tests/test_domain.py -q`
- [ ] T6 저장소 구현 — `board/store.py` · 검증: `uv run pytest tests/test_store.py -q`
- [ ] T7 가드 — `pre_tool_guard.py` · `stop_quality_gate.py` · 훅 등록 · 검증: `check_acceptance.py --stage S5` · `S6`
- [ ] T8 추적표 — 요구사항마다 테스트가 있는지 · 검증: `python scripts/spec_tools.py trace`
- [ ] T9 인수 — 화면 확인, `HANDOFF.md` 작성 · 검증: `check_acceptance.py`
