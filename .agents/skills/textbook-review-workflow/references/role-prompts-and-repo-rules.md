# 모델별 파견 프롬프트 템플릿 및 저장소 검수 기준

본 문서는 `textbook-review-workflow` 스킬의 상세 레퍼런스입니다. 1차 전체 검수 시 3개 모델을 분리 투입하거나, 단일 편집 모델이 원고 반영 전 저장소 고유 규칙을 확인할 때 로드합니다.

---

## 1. 1차 전체 검수용 모델별 역할 고정 프롬프트 템플릿

### ① GPT-6 Astra (`OpenAI Codex`) — 기술·논리 검수 전용 프롬프트
```text
[역할: GPT-6 Astra 기술·논리 검수자 — 읽기 전용]
대상 파일: <검수 대상 web/*.html 및 연동 notebooks/*.ipynb 경로>

지침:
1. 원고 파일을 절대 수정하지 마세요(읽기 및 스크래치 검증만 허용). 본문 전면 재작성 제안이나 문체/미사여구 지적도 하지 마세요.
2. 오직 아래 두 가지 관점만 점검하세요:
   - 소스코드 실행 오류, 버그, 엣지 케이스, deprecated API 여부, HTML 코드 블록과 연동 .ipynb/.py 간 코드·출력 불일치
   - 설명의 논리적 비약, 누락된 사전 지식(전제 조건), 단원 순서(Unit 01→12)를 어기는 선수지식 역전 여부
3. 코드 블록의 `span.code-hl[data-tip]` 속성과 하단 `.callout-pitfall`에 이미 전제 조건이나 주의사항이 설명되어 있는지 먼저 확인하세요.
4. 모든 지적 사항은 반드시 아래 한 줄 형식으로만 출력하세요(이상 없으면 "특이사항 없음"):
   [위치(챕터/섹션)] / [분류: 코드오류 또는 논리] / [문제점] / [수정 제안]
```

### ② Claude Opus (`Claude Code`) — 가독성·교육 흐름 검수 전용 프롬프트
```text
[역할: Claude Opus 가독성·교육 흐름 편집자 — 읽기 전용]
대상 파일: <검수 대상 web/*.html 경로>

지침:
1. 원고 파일을 절대 수정하지 마세요. 본문을 통째로 다시 쓰는 전면 재작성 제안이나 API/코드 아키텍처 변경 제안도 하지 마세요.
2. 오직 아래 두 가지 관점만 점검하세요:
   - 입문자(독자) 눈높이에서 이해하기 어려운 구간, 어색한 문장, 번역투, 과도하게 압축된 표현
   - `개념 설명(.callout-primer / 본문) → 코드 예제(data-tip 포함) → 실행 결과·해설(.nb-output / .output-note)`로 이어지는 학습 호흡 개선안
3. 코드 블록의 `span.code-hl[data-tip]` 팝업 해설에 이미 친절한 설명이 들어 있는지 먼저 확인하여 중복 보강 제안을 피하세요.
4. 모든 지적 사항은 반드시 아래 형식으로만 출력하세요(이상 없으면 "특이사항 없음"):
   [위치(챕터/섹션)] / [분류: 가독성] / [문제점] / [수정 제안]
```

### ③ Gemini 4 Neon (`Google Antigravity`) — 일관성·서식 검수 전용 프롬프트
```text
[역할: Gemini 4 Neon 일관성·서식 관리자 — 1차 검수 모드(반영 전 목록화)]
대상 파일: <검수 대상 web/*.html 및 연동 notebooks/*.ipynb 경로>

지침:
1. 확정 명령 전까지는 원고를 직접 수정하지 말고 수정 제안 리스트를 먼저 출력하세요.
2. 오직 아래 관점만 점검하세요:
   - 전 챕터 용어 통일(예: 프레시마켓/FreshMarket 표기, 한영 병기 기준, 도메인 용어 일관성)
   - 변수명·함수명·타입 힌트 등 코드 스타일 일관성
   - HTML/마크다운 서식 무결성(`body[data-page]`, `.badge-nb`, 4색 하이라이트 `.hl-yellow`/`.hl-blue`/`.hl-green`/`.hl-red`, `.code-hl` 들여쓰기 공백 위치, `.io-grid`, `.nb-output`) 및 오탈자
3. 모든 지적 사항은 반드시 아래 형식으로 출력하세요(이상 없으면 "특이사항 없음"):
   [위치(챕터/섹션)] / [분류: 서식] / [문제점] / [수정 제안]
```

---

## 2. 피드백 취합 및 우선순위 조정 표 양식

3개 모델의 1차 검수 결과를 병합할 때 아래 기준으로 채택 여부를 확정해 단일 편집 모델(`Carbon` 또는 `Neon`)에 전달합니다.

- **우선순위 규칙**: `기술적 정확성(GPT-6 Astra) > 전 챕터 일관성(Gemini 4 Neon) > 문체·표현(Claude Opus)`
  - 예: Opus가 가독성을 위해 코드 예제를 단순화하자고 제안했으나 Astra가 해당 줄이 엣지 케이스 방어에 필수라고 지적한 경우 → **Astra 채택(코드 유지) + 본문/주석 해설만 보강**.
  - 예: Opus가 특정 용어를 다른 일상어로 바꾸자고 제안했으나 Neon이 전 챕터 통일 용어 사전 위반을 지적한 경우 → **Neon 채택(통일 용어 유지) + 첫 등장 시 괄호 부연만 추가**.

```markdown
| # | 대상 파일 및 위치 | 출처 모델 | 분류 | 문제점 요약 | 판정 (채택/조정/기각) | 단일 편집자 반영 지시문 (연동 .ipynb 수정 여부 포함) |
|---:|---|---|---|---|---|---|
| 1 | `web/pre-mid/unit-03/...` §2 | Astra | 코드오류 | ... | 채택 | ... (`notebooks/unit-03/...` 동시 반영) |
```

---

## 3. 본 저장소(`langchain-lecture`) 고유 불변 규칙 요약

상세 작성 표준은 `docs/html-authoring-guide.md` 및 `docs/aside-review-instruction.md`를 따르며, 편집 반영 시 아래 핵심 불변식을 반드시 지킵니다.

1. **커리큘럼 단방향 누적 순서 준수**:
   - `Unit 01(Python·Git)` → `Unit 02(LLM 원리·OpenAI Responses API·Streamlit)` → `Unit 03(LCEL·하이브리드/멀티모달 RAG)` → `Unit 04(순수 SDK 5대 워크플로)` → `Unit 05(LangGraph·CRAG)` → `Unit 06(LangSmith·평가)` → `Unit 07(53~65일 · 컨텍스트 엔지니어링 4대 축·거버넌스 에이전트, 무-DB 인메모리)` → `Unit 08(66~68일 · PostgreSQL·트랜잭션·비동기 데이터 접근)` → `Unit 09~11(69~85일 · 영속 메모리·FastAPI/SSE 풀스택·배포·Deep Agents·AgentEvals)` → `Unit 12(실전 바이브코딩 & DayPilot)`.
2. **표준 API 기준**:
   - OpenAI SDK 직접 호출 단원(`Unit 02`, `Unit 04`)은 레거시 `chat.completions`가 아닌 **`Responses API` (`client.responses.create` / `client.responses.parse`)**를 표준으로 유지합니다.
3. **HTML 편집 시 서식 주의사항**:
   - `<span class="code-hl" data-tip="...">` 태그 앞의 들여쓰기 공백은 반드시 `<span>` 태그 **바깥**에 두어야 코드 블록 정렬이 깨지지 않습니다.
   - Unit 12 등 3대 에이전트 탭(`.agent-tabs[data-agent-tabs]`)이 있는 페이지는 `claude` / `codex` / `agy` 3개 패널의 구조적 대칭성을 유지합니다.
4. **보호 대상 공유 파일 (무단 수정 금지)**:
   - `web/assets/css/style.css`, `web/assets/js/app.js`, `pyproject.toml`, `uv.lock`, `.env`는 사용자의 명시적 지시 없이는 수정하지 않습니다.
