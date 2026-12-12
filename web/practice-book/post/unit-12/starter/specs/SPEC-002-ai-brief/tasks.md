# SPEC-002 작업 목록

SPEC-001을 인수한 다음 사람이 이어서 하는 일입니다(`HANDOFF.md`의 '다음 사람이 할 일'에서 시작). 한 줄이 한 번의 작업 단위입니다.

- [ ] U1 명세 읽기 — `spec.md`의 REQ-14 ~ REQ-18 (제공) · 검증: `check_acceptance.py --stage S9`의 첫 항목
- [ ] U2 보낼 것 — `board/briefing.py`의 `brief_payload` (열린 항목만 · 필요한 칸만 · 가린 글만)
- [ ] U3 검증 — `validate_brief` (빠뜨림 · 지어낸 번호 · 우선순위 규칙)
- [ ] U4 만들고 저장 — `write_brief` (한 번만 다시 묻기 · 거절 · 저장) · 검증: `check_acceptance.py --stage S9` (API 키 필요)
- [ ] U5 인수 — `HANDOFF.md`에 SPEC-002를 무엇으로 확인했는지, 무엇을 확인하지 못했는지
