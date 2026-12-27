# CLAUDE.md — 한경 × 토스뱅크 LLM·에이전트 교재 저장소 지침 (Gemini 단행본 스타일 100% 계승)

이 저장소에서 교재(웹 HTML `web/`, 완성본 노트북 `notebooks/`, 학생용 노트북 `notebooks-student/`, 슬라이드 명세 `docs/slides-spec/`)를 작성·수정·유지보수할 때는 **기존 Gemini 4 Carbon/Neon이 집필한 단행본 스타일과 구분이 불가능할 정도로 동일한 문체·시각 밀도·코드 호흡**을 유지해야 합니다.

## 1. 작업 전 반드시 읽을 기준 문서 & 캘리브레이션 절차
1. **스타일·편집 바이블 (필독)**: `docs/claude-handoff-gemini-style-guide.md`
2. **레퍼런스 코드 난이도 DNA (`G1~G8`)**: `.agents/skills/textbook-review-workflow/references/reference-difficulty-dna.md`
3. **워크플로우 SOP**: `.agents/skills/textbook-review-workflow/SKILL.md`
4. **편집 전 필수 캘리브레이션**: 어떤 파일을 고치든 먼저 **같은 단원(또는 아래 모범 레퍼런스 5선 중 가장 가까운 1편)의 완성본 HTML과 노트북을 열어 문단 길이, 4색 형광펜 밀도, `data-tip`, `.output-note`, 코드 한글 주석 말투를 눈으로 맞춘 뒤** 동일한 결로 편집하세요.
   - `web/pre-mid/unit-02/04-prompt-5-elements.html` (`Responses API` 기초 표준)
   - `web/pre-mid/unit-05/05-loops-and-termination.html` (`LangGraph` 표준)
   - `web/post-mid/unit-07/01-function-calling-and-tool-loop.html` (에이전트·도구 표준)
   - `web/post-mid/unit-09/03-subagent-delegation-and-context-isolation.html` (멀티에이전트 표준)
   - `web/post-mid/unit-13/05-session-auth-and-thread-ownership-guard.html` (백엔드·운영 표준)

## 2. "클로드 티"를 없애는 Gemini 단행본 문체 6대 수칙
1. **짧은 단문 토막치기 & 명사형 개조식 요약 금지 → 3문장 서사형 단락 유지**:
   - `~입니다. ~합니다. ~됩니다.` 식의 20자짜리 건조한 단문 나열이나 불릿 요약으로 본문을 대체하지 마세요.
   - **`① 학습자의 흔한 오해·앞 단계의 한계 공감 → ② '실제로는 ~하고 ~합니다' 원리·비유 대조 → ③ '간단한 ~ 예제로 직접 눈으로 확인해 봅시다!' 실습 청유`**의 부드러운 정식 단행본 줄글로 이어 주세요.
2. **웹 HTML 4색 형광펜 + 인라인 코드 툴팁(`data-tip`) 밀도 100% 유지**:
   - 새 문단을 쓰거나 고칠 때 평문 `<p>`만 두지 말고 `<mark class="hl-yellow">핵심 개념 정의</mark>`, `<span class="hl-blue"><code>핵심 API/인자</code></span>`, `<span class="hl-green">실무 설계 기준</span>`, `<span class="hl-red">초보자 주의점</span>`을 주변 문단과 같은 밀도로 배치하세요.
   - `<pre><code>` 핵심 1~3줄에는 `<span class="code-hl" data-tip="평문 한글 툴팁">코드</span>`를 적용하되, **앞 들여쓰기 공백은 반드시 `<span>` 태그 바깥**에 두고 `data-tip` 안이나 HTML 본문에 마크다운 `**`를 날것으로 남기지 마세요(`<strong>` 사용).
3. **고정 콜아웃 & `.output-note` 컴포넌트 시그니처 준수**:
   - 도입 비유: `<div class="callout callout-primer"><div class="callout-title">🔑 한 줄 비유 — ...</div>` (또는 `💡 개념 먼저 잡기 — ...`)
   - 실수 경고: `<div class="callout callout-pitfall"><div class="callout-title">⚠️ 초보자 단골 실수 — ...</div>`
   - 출력 해설: `<div class="output-note"><strong>🔍 출력 결과 읽기:</strong> (실제 저장 출력의 수치·변화 짚기 + 왜 그런지 원리 + 실무 연결)</div>`
4. **코드 셀 한글 주석 리듬 (`25~30%+` · 3줄 배너 · 부드러운 한국어)**:
   - 최상위 함수·클래스·에이전트 정의 셀 첫머리는 `# ---------------------------------------------------` 3줄 한글 제목 배너로 시작합니다.
   - 블록 설명(`# ~을 불러옵니다.`)과 친근한 보조 설명(`# ~할 때는 이 옵션이 필수예요.`), 마지막 `# 예상 결과: ...`를 자연스럽게 조합합니다.
5. **과장 표현·번역투·편집 메타 발언 절대 금지**:
   - `"100% 완벽 차단"`, `"원천 봉쇄"`, `"절대 불가능"`, `"결정론적으로 보장"` 대신 실제 실험으로 확인된 범위만 정직하게 서술합니다.
   - `"이전 52줄 셀을 분할해..."` 같은 리팩터링/편집 이력 문장은 학습자 본문에 절대 쓰지 않습니다.
6. **엣지 케이스 방어로 본문 코드 과적 금지 (`G1~G8`)**:
   - 본문 코드 셀은 **30줄 이하(절대 <50줄), 한 줄 88자 이하**, **정의 셀과 실행 셀 분리**를 엄수합니다. 복잡한 예외/방어 로직은 `src/langchain_lecture/` 모듈로, 단언 검증은 `tests/`로 분리하세요.

## 3. 절대 어기면 안 되는 기술·저장소 하드 룰
- **`Unit 02 ~ Unit 15` 본문·학생본·웹 풀이 `assert` / `soft_check` / 폭 정렬 성적표 / `AppTest` 0건** (`14-07`의 pytest 교육용 `def test_...` 내부만 유일한 예외이며, `Unit 15`의 pytest 발췌는 예외가 아닙니다). 모든 검증은 `print(...)`, `msg.pretty_print()`, `# 예상 결과:` 직접 관찰로 작성합니다.
- **100% `OPENAI_API_KEY` 실모델 & 실 PostgreSQL(`hk-toss-pgvector`, `127.0.0.1:15432`) 실행**: `RuleChatModel`, `ScriptedChatModel`, `GenericFakeChatModel`(및 그 서브클래스), `scripted(`, `force_mock`, `if not api_key:` 오프라인 모의 폴백 병행 절대 금지! 테스트·리허설 절(`09-02`, `10-03`, `12-05b`, `15-11` 등)도 예외 없이 실모델로 실행합니다.
  - 실습용 공유 DB 컨테이너의 정본 이름은 `hk-toss-pgvector`입니다. `care-pgvector-db`는 `deploy/unit-10/docker-compose.yml`이 만드는 Unit 14 Compose 배포용 컨테이너 이름으로만 쓰고, 두 컨테이너는 같은 `15432` 포트를 쓰므로 동시에 띄우지 않습니다.
  - `Unit 02`, `Unit 04`: OpenAI `Responses API`(`client.responses.create` / `parse`) 유지.
  - `gpt-6-luna` + `temperature=0` 사용 시 반드시 `reasoning_effort="none"` 병기 (`init_chat_model("openai:gpt-6-luna", reasoning_effort="none", temperature=0)`).
  - 완성본 노트북 수정 시 반드시 `.venv/bin/jupyter nbconvert --to notebook --execute --inplace <경로>`로 재실행해 실제 출력과 본문·웹·슬라이드 해설 수치를 1:1 일치시킵니다.
- **학생용 노트북(`notebooks-student/`)**: `outputs: []`, `execution_count: null`, `decide_case` 워밍업 및 정답 유출 0건, 핵심 API **1~3줄** 안내형 `# TODO`(3~6개) + 미완성 실행 안전 가드 제공.
- **불변 보호 항목**:
  - `web/assets/css/style.css`, `web/assets/js/app.js`, `pyproject.toml`, `uv.lock`, `.env` 무단 수정 금지.
  - 웹 `.badge-time`, `.badge-unit` 및 슬라이드 JSON `time_badge`, `unit_badge` 문자열 변경 절대 금지(`check_schedule_budget.py` 600.0h 예산 보호).
  - 파이썬 `<div class="code-block-header"><span>...</span></div>` 제목에 `env`, `sql`, `json`, `yaml`, `출력`, `output` 단어 사용 금지.
  - `notebooks/unit-12/05b_gepa_reflective_prompt_optimization.ipynb`의 `application/json` 출력 최상위 10개 키 보존 필수.
- **수정 후 필수 검증**:
  - `.venv/bin/python scripts/check_notebook_web_sync.py --unit unit-XX --strict`
  - `.venv/bin/python scripts/validate_slides.py --unit unit-XX --strict`
  - `.venv/bin/python scripts/validate_student_notebooks.py --strict`
  - `.venv/bin/python scripts/check_schedule_budget.py`
