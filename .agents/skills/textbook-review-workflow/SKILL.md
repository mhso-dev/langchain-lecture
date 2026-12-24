---
name: textbook-review-workflow
description: >-
  본 프로젝트(한경 × 토스뱅크 LLM 교재)의 기술적 정확성·가독성·일관성·체감 난이도를 검증하고
  원고를 집필·개편·부분 반영하는 다중 모델 표준 워크플로우(SOP)입니다. 웹 교재(web/), 실습 노트북(notebooks/,
  notebooks-student/), 슬라이드(docs/slides-spec/), 실행 앱(apps/)을 Gemini 4 Carbon/Neon이
  집필·편집하고 GPT-6.3 Astra(Codex)와 Claude Opus 5.6이 교차 검수할 때 사용합니다. Unit 02~14의
  레퍼런스 코드 난이도 표준(assert 자제·실행 결과 직접 관찰·OPENAI_API_KEY 100% 실모델 실행)을 강제합니다.
---

# 기술 교재 집필 · 검수 · 편집 워크플로우 (`textbook-review-workflow`)

전체 교재의 집필과 원고 수정은 **Gemini 4 Carbon / Gemini 4 Neon**이 전담(Single Writer)하며, 기술·논리 검수는 **GPT-6.3 Astra (`OpenAI Codex`)**, 가독성·인지 부하·교육 흐름 검수는 **Claude Opus 5.6 (`Claude Code`)**이 맡습니다.

---

## 1. 모델별 역할 분담 및 Orca 실행 규격

각 모델은 지정된 관점에만 집중하며, 검수 모델(`Astra 6.3`, `Opus 5.6`)은 **어떠한 경우에도 원고 파일을 직접 수정하지 않습니다.**

| 모델 (Orca `--agent` / `--model`) | 담당 역할 | 핵심 점검·수행 범위 | 원고 직접 수정 권한 |
| :--- | :--- | :--- | :---: |
| **GPT-6.3 Astra**<br>(`--agent codex --model gpt-6.3-astra --effort high`) | **기술·논리·난이도 상한 검수자** | • 소스코드 실행 오류, 버그, 엣지 케이스, deprecated API, HTML↔노트북↔슬라이드 불일치 점검<br>• 선수지식 역전, 불필요한 `assert` 채점 하네스 잔존, 오프라인 대역(Mock) 혼입, API 외 파이썬 기교 과적 지적 | ❌ **금지**<br>(수정 제안 리스트만 출력) |
| **Claude Opus 5.6**<br>(`--agent claude --model claude-opus-5-6`) | **가독성·교육 흐름·인지 부하 편집자** | • 입문자 눈높이에서 막히는 구간, 번역투, 설명 없는 도메인 규칙 과적, 무주석 압축 코드 지적<br>• `개념·비유 → 평평한 정의 셀 → 실행·결과 관찰 셀(print / pretty_print)` 호흡 개선안 제시 | ❌ **금지**<br>(수정 제안 리스트만 출력) |
| **Gemini 4 Carbon**<br>(`--agent antigravity --model gemini-4-carbon`) | **본문 집필 · 난이도 개편 · 단일 편집자** | • 교재 본문·노트북·슬라이드 집필 및 레퍼런스 난이도 표준 개편<br>• `OPENAI_API_KEY` 실모델 `nbconvert --execute` 실행 및 복합 검수 피드백 일괄 반영 | ⭕ **허용**<br>(집필·단일 편집자 지정 시) |
| **Gemini 4 Neon**<br>(`--agent antigravity --model gemini-4-neon`) | **일관성·서식 관리자 & 빠른 부분 편집** | • 전 챕터 용어·변수명·4색 하이라이트·HTML DOM 무결성·오탈자 점검<br>• 확정된 수정사항의 빠른 반영 및 2차 이후 후속 정리 단독 처리 | ⭕ **허용**<br>(단일 편집자 또는 2차+ 정리 시) |

---

## 2. `Unit 02 ~ Unit 14` 레퍼런스 코드 난이도 6대 표준 (필수 준수)

파이썬·Git 기초(`Unit 00~01`) 이후 **`Unit 02 ~ Unit 14` 전 단원**을 집필·개편·검수할 때는 반드시 아래 6대 표준과 [레퍼런스 난이도 DNA 상세 수칙](./references/reference-difficulty-dna.md)을 적용합니다.

1. **채점(`assert`) 대신 실제 결과 관찰(`print` / `pretty_print` / `stream`)**
   - 본문과 학생 실습에서 `assert`, `soft_check`, 폭 정렬 ASCII 채점표 사용을 **최대한 자제**하고, 학습자가 `print(...)`, `msg.pretty_print()`, `stream_mode="updates"`, 그래프 시각화 출력과 `# 예상 결과:` 주석으로 **실제 실행 결과를 눈으로 직접 확인하는 코드**로 작성합니다.
   - `assert`는 `pytest`/테스트 코드 작성 자체가 학습 목표인 테스트 전용 강의(예: `14-07`)와 저장소 외부 `tests/` 회귀 테스트 스위트에만 한정합니다.
2. **무조건 `OPENAI_API_KEY` 100% 실모델 실행 — 오프라인 대역(Mock) 병행 절대 금지**
   - 모든 완성본 노트북(`notebooks/`)은 반드시 `.env`의 실제 `OPENAI_API_KEY`(과정 표준 모델 `gpt-6-luna` 등)로 실행해 실제 응답 출력을 저장합니다.
   - 본문에 `RuleChatModel`, `scripted(...)`, `force_mock`, `if not api_key:` 분기 같은 **오프라인 대역 병행·폴백 코드를 절대 넣지 않습니다.** (단, 대역 테스트 기법 자체가 수업 주제인 테스트 전용 절에서만 `GenericFakeChatModel` 원형을 교육 대상으로 다룰 수 있으며, 일반 강의 본문 연출용 가짜 모델은 전면 금지합니다.)
3. **도메인 무게 0 — 공용 장난감 도구 우선, 실전 도메인은 마지막 1절 & `MP-*`**
   - 새 API를 처음 배우는 개념 절에서는 배경 설명이 필요 없는 **3~5줄 단일 반환 공용 도구**(`get_weather`, `add_memo`, `calculate`, `send_email`, `search_docs` 등)를 단원 내내 재사용합니다.
   - 프레시마켓(`P100/B200`, 해동 예외 등) 복합 도메인은 강의 마지막 **`실전 적용` 1절(새 규칙 1개 이하)**과 미니 프로젝트(`MP-*`)에만 배치합니다.
4. **평평한 셀 호흡과 문법 상한선**
   - 모든 코드 셀 첫 줄은 한글 주석(정의 셀은 `# ---` 3줄 제목 배너), **한글 주석 비율 25~30% 이상**, 한 줄 **88자 이하**(100자 초과 0줄).
   - **정의 셀**과 **실행 셀**을 분리하고, 한 셀에 새 개념 1개만 담으며, 본문 코드 셀은 **30줄 이하**(감사기 하드 상한 **50줄 미만**)로 유지합니다.
   - 날것(Raw) API 문법(`Command(resume={"decisions": [...]})` 등)을 커스텀 래퍼로 가리지 않고 먼저 직접 노출하며, 다인자 API(`create_deep_agent` 등)는 최소 인자 성공 후 셀마다 인자 1개씩 점진 추가합니다.
   - API와 무관한 파이썬 기교(`ChatOpenAI._generate` 장애 상속, 전후방탐색 정규식, `sys.addaudithook`, 셀 내부 장문 서버/DDL 문자열 내장, YAML 메타 린터, 헤드리스 `AppTest`)는 본문에서 금지하고 외부 파일(`apps/`, `data/`, `src/langchain_lecture/`)과 `tests/`로 이관합니다.
5. **학생용 노트북(`notebooks-student/`) 안내형 `# TODO`**
   - 본문과 무관한 맨 앞 `decide_case` 산수 워밍업 셀과 `# [강사 참고 풀이 예시]` 답안 노출을 금지합니다.
   - 절마다 **오늘 배운 핵심 API 1~3줄** 자리에 안내형 `# TODO` **3~6개**를 분산 배치하고(파싱·출력 배관은 완성 제공), 구체적 힌트·참조 위치와 `# 예상 결과:` 관찰 셀을 함께 제공합니다.
6. **4면 동기화 (`notebooks/` ↔ `notebooks-student/` ↔ `web/` ↔ `docs/slides-spec/`)**
   - 노트북 코드·한글 주석·실제 실행 출력(`.nb-output`)과 슬라이드 코드 심볼을 1:1로 동기화합니다.

---

## 3. 검수 및 편집 운영 규칙 (Single Source of Truth)

1. **피드백과 반영의 분리**
   - `GPT-6.3 Astra`와 `Claude Opus 5.6`은 원고 파일(`web/`, `notebooks/`, `notebooks-student/`, `docs/slides-spec/`, `apps/`, `src/`)을 절대 직접 수정하지 않고 아래 형식의 **수정 제안 리스트**만 출력합니다.
   ```text
   [위치(챕터/섹션/셀)] / [분류: 코드오류·논리·난이도과적·가독성·서식] / [문제점] / [수정 제안]
   ```
   - 이상이 없는 구간은 `"특이사항 없음"`으로 보고합니다.

2. **의견 충돌 시 채택 우선순위**
   ```text
   기술적 정확성·실모델 실행 무결성(GPT-6.3 Astra) > 레퍼런스 난이도 표준·전 챕터 일관성(Gemini 4 Carbon/Neon) > 문체·표현(Claude Opus 5.6)
   ```
   - 단, 엣지 케이스 방어를 이유로 본문 셀에 복잡한 검증 하네스나 `assert`를 추가하자는 제안이 나오면 **본문에 넣지 않고 `src/langchain_lecture/` 제공 모듈 또는 `tests/` 회귀 테스트로 분리**해 정확성과 평평한 난이도를 동시에 달성합니다.

3. **최종 원고 반영 일원화 (Single Writer 원칙 및 Claude 대체 집필 호환)**
   - 집필·개편 및 검수 피드백 반영은 **파일 소유권이 분리된 단일 편집자(Single Writer)**만 수행합니다.
   - 기본 단일 편집자는 `Gemini 4 Carbon` / `Gemini 4 Neon`이나, **Gemini 쿼터 제한 등으로 `Claude Opus 5.6`이 단일 편집자(교재 수정·개편)를 맡을 때는 반드시 [docs/claude-handoff-gemini-style-guide.md](../../../docs/claude-handoff-gemini-style-guide.md)의 Gemini 단행본 문체·HTML 4색 하이라이트·레퍼런스 코드 난이도 DNA(`G1~G8`) 규격을 100% 그대로 준수**하여 스타일 파편화를 방지합니다.
   - 여러 모델이 같은 파일을 동시에 고쳐 문체와 코드 호흡이 파편화되는 것을 원천 차단합니다.

4. **라운드 운영 원칙**
   - **집필·난이도 개편 단계**: 파일 샤드별로 분리된 `Gemini 4 Carbon`(또는 `Neon`) 워커가 §2의 6대 표준에 맞춰 개편하고 `OPENAI_API_KEY`로 실제 실행·동기화합니다.
   - **1차 전수 교차 검수**: `GPT-6.3 Astra` + `Claude Opus 5.6` (+ 필요 시 `Gemini 4 Neon` 서식 검수)을 병렬 투입해 전수 점검한 뒤, Gemini 단일 편집자가 확정 피드백을 반영합니다.
   - **2차 이후 후속 작업**: 사소한 문구·서식·오탈자 정리는 **`Gemini 4 Neon` 단독**으로 처리합니다.

---

## 4. 단계별 실행 절차 (SOP)

### Step 1. 작업 라운드 및 현재 에이전트 역할 확인
- **개별 검수 워커(`GPT-6.3 Astra` / `Claude Opus 5.6` / `Gemini 4 Neon` 검수 모드)**: 담당 관점만 스캔하고 §3-1 형식의 수정 제안 리스트만 반환한 뒤 종료합니다(파일 쓰기 금지).
- **오케스트레이션 코디네이터**: 대상 단원 범위를 샤드로 나누어 Gemini 집필·편집 워커 또는 3대 검수 워커를 파견합니다. 파견 프롬프트 템플릿은 [role-prompts-and-repo-rules.md](./references/role-prompts-and-repo-rules.md), 난이도 세부 규격은 [reference-difficulty-dna.md](./references/reference-difficulty-dna.md), 선수지식 순서는 [lesson-sequence.md](./references/lesson-sequence.md)를 참조합니다(Orca 워커 파견 시 `orchestration` 스킬 준수).

### Step 2. 원고 스캔 시 중복 지적 방지 점검
- 웹 교재(`web/.../*.html`) 검수 시 본문 문단뿐 아니라 코드 블록 내 **`span.code-hl[data-tip]`**, **`.nb-output`**, **`.output-note`**, **`.callout-pitfall`**에 이미 설명되어 있는지 함께 확인합니다.

### Step 3. 피드백 병합 및 충돌 조정
- `GPT-6.3 Astra`와 `Claude Opus 5.6`(및 `Gemini 4 Neon`)의 지적을 위치별로 병합해 최종 반영 목록을 확정합니다.

### Step 4. Gemini 단일 편집 반영 및 무결성 검증
1. **정밀 반영 및 4색 하이라이트 보존**: Gemini 편집 워커가 확정 항목을 반영하며 `.hl-yellow`, `.hl-blue`, `.hl-green`, `.hl-red` 및 DOM 구조를 유지합니다.
2. **실모델 노트북 실행 및 4면 동기화**:
   - `.venv/bin/jupyter nbconvert --to notebook --execute --inplace <완성본_노트북경로>` (`OPENAI_API_KEY` 실모델 호출, 에러 0건 확인)
   - 대응 `notebooks-student/`(클린 상태·안내형 `# TODO` 3~6개·풀이 미노출), `web/`(코드·주석·`.nb-output` 일치), `docs/slides-spec/` 동기화
3. **전역 검증 게이트**:
   - `.venv/bin/python scripts/check_notebook_web_sync.py --unit <unit> --strict`
   - `.venv/bin/python scripts/validate_student_notebooks.py --strict`
   - `.venv/bin/python scripts/render_slide_decks.py --all && .venv/bin/python scripts/validate_slides.py --all --strict`
   - `.venv/bin/pytest -q`
   - 보호 대상 공유 파일(`web/assets/css/style.css`, `pyproject.toml`, `uv.lock`, `.env`)이 무단 변경되지 않았는지 `git status -s`로 최종 확인합니다.
