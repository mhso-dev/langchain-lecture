# 인수인계 보드 · 작업 지침

코딩 에이전트(Claude Code · Codex)와 사람이 함께 읽는 문서입니다. 여기에는 **매번 필요한 것만** 적습니다.

## 프로젝트
- 달빛미디어센터 운영팀의 인수인계 글(`data/handover/*.md`)에서 '미결' 항목을 모아 보여 주는 보드입니다.
- 무엇을 만드는지는 `specs/SPEC-001-handover-board/spec.md`, 어디까지 했는지는 같은 폴더의 `tasks.md`에 있습니다.
- 인수 브리핑(실제 OpenAI 모델이 쓰는 글)은 `specs/SPEC-002-ai-brief/spec.md`에 따로 있습니다.
- 구조: `board/domain.py`(순수 규칙) → `board/store.py`(SQLite) → `board/briefing.py`(모델의 글을 검증) → `app_handover_board.py`(Streamlit 화면).

## 명령
- 테스트: `uv run pytest tests -q`
- 명세 검사: `uv run python scripts/spec_tools.py lint`
- 추적표: `uv run python scripts/spec_tools.py trace`
- 인수 기준: `uv run python check_acceptance.py` (S9는 실제 모델을 부르므로 API 키 필요. 키 없이 볼 단계는 `--stage S1` ~ `S8`)
- 화면: `uv run streamlit run app_handover_board.py --server.port 8676`

## 금지
- `tests/`와 `tests.lock`은 고치지 않습니다. 테스트가 실패하면 구현을 고칩니다.
- `data/`는 읽기 전용입니다. 실습 데이터를 고치거나 지우지 않습니다.
- `.env`와 비밀키 파일은 읽지도 출력하지도 않습니다. 키는 실행 중인 앱의 `board/brief_model.py`만 읽습니다.
- 명세에 없는 기능을 더하지 않습니다(범위 밖: 로그인, 알림, 브리핑을 근거로 한 자동 처리).
- 모델의 답을 미리 써 둔 문장으로 바꿔 끼우지 않습니다. 키가 없거나 모델이 실패하면 실패로 둡니다.
- `git push --force`, `git reset --hard`를 쓰지 않습니다.

## 작업 방식
- 한 번에 `tasks.md`의 한 줄만 합니다. 끝나면 검증 명령을 돌리고 체크합니다.
- 정책이 분명하지 않으면 지어내지 말고 `[NEEDS CLARIFICATION: 질문]`으로 묻습니다.
- 규칙 판단은 `domain.py`에, 한 번만 기록돼야 하는 것은 `store.py`의 SQL 한 문장에 둡니다.

## 완료 기준
- `uv run pytest tests -q`가 건너뜀 없이 모두 통과합니다.
- `tests/`의 지문이 `tests.lock`과 같습니다.
- 한 일, 확인한 것, 확인하지 못한 것을 `HANDOFF.md`에 적습니다. 확인하지 않은 것을 확인했다고 쓰지 않습니다.
