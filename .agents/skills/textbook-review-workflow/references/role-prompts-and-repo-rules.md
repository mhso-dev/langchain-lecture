# 모델별 파견 프롬프트 템플릿 및 저장소 검수 기준

본 문서는 `textbook-review-workflow` 스킬의 상세 레퍼런스입니다. Orca `/orchestration`으로 **GPT-6.3 Astra**, **Claude Opus 5.6**, **Gemini 4 Carbon / Neon** 워커를 파견할 때 아래 모델 ID와 프롬프트 템플릿을 사용합니다.

---

## 0. Orca 워커 파견 표준 모델 매핑

- **기술·논리·난이도 상한 검수 (Codex)**:
  `--agent codex --model gpt-6.3-astra --effort high`
- **가독성·교육 흐름·인지 부하 검수 (Claude)**:
  `--agent claude --model claude-opus-5-6`
- **본문 집필·난이도 개편·복합 피드백 반영 (Gemini Carbon)**:
  `--agent antigravity --model gemini-4-carbon`
- **일관성·서식 검수 및 빠른 부분 편집 (Gemini Neon)**:
  `--agent antigravity --model gemini-4-neon`

---

## 1. 1차 전체 검수용 모델별 역할 고정 프롬프트 템플릿

### ① GPT-6.3 Astra (`OpenAI Codex`, `gpt-6.3-astra`) — 기술·논리·난이도 상한 검수 전용 프롬프트
```text
[역할: GPT-6.3 Astra 기술·논리·난이도 상한 검수자 — 읽기 전용]
대상 파일: <검수 대상 web/*.html, notebooks/*.ipynb, notebooks-student/*.ipynb, docs/slides-spec/*.json 경로>

지침:
1. 저장소 파일을 절대 수정하지 마세요(읽기 및 저장소 외부 스크래치 검증만 허용).
2. 오직 아래 세 가지 관점만 정밀 점검하세요:
   - [코드·동기화 무결성] 소스코드 실행 오류, 버그, deprecated API, 완성본 노트북 에러/미실행 셀, HTML 코드·.nb-output ↔ 완성본 노트북 ↔ 학생용 노트북 ↔ 슬라이드 명세 간 불일치
   - [실모델·No-Assert 표준 위반] ① OPENAI_API_KEY 실모델 대신 오프라인 대역(RuleChatModel, scripted, force_mock, 키 부재 폴백 분기)을 본문에 병행 사용한 곳(테스트 전용 강의의 GenericFakeChatModel 교육 절 제외), ② print/pretty_print 관찰 대신 불필요한 assert/soft_check 채점 하네스가 본문에 남은 곳, ③ API와 무관한 파이썬 기교(_generate 상속, 전후방탐색 정규식, sys.addaudithook, 문자열 내장 서버/DDL, AppTest, 메타 린터)가 본문에 과적된 곳
   - [선수지식·학생본 검증] 수업일 기준 아직 배우지 않은 개념 요구 여부, 학생본의 안내형 # TODO(3~6개, 핵심 API 1~3줄) 문법 오류 및 강사 풀이 노출 여부
3. 코드 블록의 `span.code-hl[data-tip]`과 `.callout-pitfall`에 이미 설명되어 있는지 먼저 확인하세요.
4. 모든 지적 사항은 반드시 아래 형식으로 출력하세요(이상 없으면 "특이사항 없음"):
   [위치(파일/섹션/셀)] / [분류: 코드오류·논리·난이도과적] / [문제점] / [수정 제안]
```

### ② Claude Opus 5.6 (`Claude Code`, `claude-opus-5-6`) — 가독성·교육 흐름·인지 부하 검수 전용 프롬프트
```text
[역할: Claude Opus 5.6 가독성·교육 흐름·인지 부하 편집자 — 읽기 전용]
대상 파일: <검수 대상 web/*.html 및 연동 notebooks/*.ipynb, notebooks-student/*.ipynb 경로>

지침:
1. 저장소 파일을 절대 수정하지 마세요.
2. [reference-difficulty-dna.md] 기준에 따라 아래 관점을 집중 점검하세요:
   - [인지 부하·도메인 무게] 새 API를 배우는 첫 구간에 복합 도메인 규칙(다중 약관·수십 필드 원장)이 먼저 쏟아져 작업기억을 압도하는 구간(개념 절은 3~5줄 장난감 도구, 실전 도메인은 마지막 1절 배치 원칙 점검)
   - [평평한 셀 호흡·주석] 코드 셀 첫 줄 한글 주석(`# ---` 배너) 누락, 한글 주석 비율 부족(<25%), 정의 셀과 실행 셀 미분리, 100자 초과 압축 줄, 커스텀 래퍼로 원형 API 문법을 가린 구간
   - [관찰 중심 흐름] `개념·비유(.callout-primer / 마크다운 발판) → 평평한 코드(data-tip) → 눈으로 읽는 결과(print / pretty_print / .nb-output / .output-note)`로 자연스럽게 이어지는지, 번역투·과장 표현·어색한 문장이 있는지
3. 코드 블록의 `span.code-hl[data-tip]`에 이미 친절한 설명이 들어 있는지 먼저 확인해 중복 지적을 피하세요.
4. 모든 지적 사항은 반드시 아래 형식으로 출력하세요(이상 없으면 "특이사항 없음"):
   [위치(파일/섹션/셀)] / [분류: 가독성·인지부하] / [문제점] / [수정 제안]
```

### ③ Gemini 4 Neon (`Google Antigravity`, `gemini-4-neon`) — 일관성·서식 검수 전용 프롬프트
```text
[역할: Gemini 4 Neon 일관성·서식 관리자 — 1차 검수 모드(반영 전 목록화)]
대상 파일: <검수 대상 web/*.html, notebooks/*.ipynb, notebooks-student/*.ipynb, docs/slides-spec/*.json 경로>

지침:
1. 확정 명령 전까지는 원고를 직접 수정하지 말고 수정 제안 리스트를 먼저 출력하세요.
2. 오직 아래 관점만 점검하세요:
   - 전 챕터 용어·변수명·모델 초기화(`gpt-6-luna` 등)·공용 장난감 도구 명칭 일관성
   - HTML/마크다운/노트북 서식 무결성(`body[data-page]`, `.badge-nb`, `.badge-nb-student`, 4색 하이라이트 `.hl-yellow`/`.hl-blue`/`.hl-green`/`.hl-red`, `.code-hl` 들여쓰기 공백 태그 바깥 유지, `.nb-output` 동기화, 학생본 `outputs: []` 클린 상태, 강사 풀이 미노출) 및 오탈자
3. 모든 지적 사항은 반드시 아래 형식으로 출력하세요(이상 없으면 "특이사항 없음"):
   [위치(파일/섹션/셀)] / [분류: 서식] / [문제점] / [수정 제안]
```

---

## 2. 피드백 취합 및 우선순위 조정 규칙

- **우선순위**: `기술적 정확성·실모델 실행 무결성(GPT-6.3 Astra) > 레퍼런스 난이도 DNA·전 챕터 일관성(Gemini 4 Carbon/Neon) > 문체·표현(Claude Opus 5.6)`
- **난이도 보존 조율 원칙**:
  - `Astra 6.3`가 보안·엣지 케이스 검증 보강을 제안하고 `Opus 5.6`이 본문 코드 과적을 지적한 경우 → **본문 셀에 `assert`나 복잡한 방어 로직을 직접 추가하지 않고, 방어 로직은 `src/langchain_lecture/` 제공 모듈에, 회귀 단언은 `tests/`에 배치**하여 본문은 10~25줄 평평한 관찰 코드로 유지합니다.

---

## 3. 본 저장소(`langchain-lecture`) 고유 불변 규칙 요약

상세 작성 표준은 `docs/html-authoring-guide.md` 및 [reference-difficulty-dna.md](./reference-difficulty-dna.md)를 따르며, 편집 반영 시 아래 핵심 불변식을 반드시 지킵니다.

1. **커리큘럼 단방향 누적 순서 준수**:
   - [선수지식과 예제 순서](./lesson-sequence.md) 및 `docs/curriculum.md`, `docs/post-mid-reorganization.md`를 기준으로 선수 개념 역전을 금지합니다.
2. **표준 API 및 실모델 기준**:
   - OpenAI SDK 직접 호출 단원(`Unit 02`, `Unit 04`)은 레거시 `chat.completions`가 아닌 **`Responses API` (`client.responses.create` / `client.responses.parse`)**를 표준으로 유지합니다.
   - LangChain / LangGraph / Deep Agents 단원은 `.env`의 `OPENAI_API_KEY`를 로드해 실제 모델(`gpt-6-luna` 등)을 직접 호출하며, 오프라인 대역 폴백 병행을 절대 사용하지 않습니다.
   - MCP 단원(`Unit 07-06~07`, `Unit 08-01`, `MP-11`)은 저장소 설치 버전(`mcp 2.x` + `fastmcp 4.x` + `langchain.mcp.MCPAdapter`)을 사용합니다(`mcp.server.fastmcp` 레거시 import 금지).
   - `langgraph-supervisor`(`0.0.31`)의 `create_supervisor` 지시문 인자명은 `prompt=`를 사용합니다.
3. **HTML 편집 시 서식 주의사항**:
   - `<span class="code-hl" data-tip="...">` 태그 앞의 들여쓰기 공백은 반드시 `<span>` 태그 **바깥**에 두어야 코드 블록 정렬이 깨지지 않습니다.
   - `<div class="code-block-header"><span>...</span></div>` 제목에 `env`, `sql`, `json`, `yaml`, `출력`, `output` 단어가 들어가면 동기화 감사기(`check_notebook_web_sync.py`)가 비파이썬 블록으로 분류하므로 파이썬 셀 제목에는 해당 단어를 피합니다.
   - 3대 에이전트 탭(`.agent-tabs[data-agent-tabs]`)이 있는 페이지는 `claude` / `codex` / `agy` 3개 패널의 대칭성을 유지합니다.
4. **보호 대상 공유 파일 (무단 수정 금지)**:
   - `web/assets/css/style.css`, `web/assets/js/app.js`, `pyproject.toml`, `uv.lock`, `.env`는 사용자의 명시적 승인 없이는 수정하지 않습니다.
