# 전·후반 스타일 평준화 및 체감 난이도 개선 Handoff (Gemini 작업용)

> 작성일 2026-12-25 · 기준 커밋 `7d3f9a5e` · 감사는 읽기 전용으로 수행했고 교재는 아직 한 줄도 고치지 않았습니다.
> 이 문서는 5개 모델 감사(Gemini Carbon·Neon, GPT Astra 6.3, Claude Opus 5.6·Fable 5.2)의 결론을 **작업 단위(Wave)** 로 정리한 인수인계 문서입니다.
> 바로 붙여 넣을 프롬프트는 `docs/gemini-handoff-style-difficulty-prompts.md`에 있습니다.

## 0. 먼저 읽을 것

| 문서 | 용도 |
|---|---|
| `CLAUDE.md` | 저장소 하드 룰(불변 보호 항목, 실모델 재실행, 필수 검증 4종) |
| `docs/claude-handoff-gemini-style-guide.md` | 문체·시각 밀도 기준 |
| `.agents/skills/textbook-review-workflow/references/reference-difficulty-dna.md` | 코드 난이도 기준 `G1~G8` |
| `docs/reviews/2026-12-25-style-difficulty-audit/` | 감사 보고서 원문 5편(파일·줄 번호·인용 근거) |

감사 보고서 5편의 역할은 다음과 같습니다.

| 파일 | 내용 | 작업 중 찾아볼 때 |
|---|---|---|
| `report-w1-carbon-style.md` | 웹 문체·시각 밀도, 튀는 절 목록 | Wave 1 전체 |
| `report-w2-opus-code-style.md` | 코드 셀 리듬, 해설 숫자 불일치 표 | Wave 0의 숫자 교정 |
| `report-w3-astra-difficulty.md` | 난이도 곡선, 절벽·선수지식 누락 | Wave 2 |
| `report-w4-fable-student.md` (+ `w4-appendix/`) | 학생 시점 워크스루, 실행을 깨는 불일치 | Wave 0·2 |
| `report-w5-neon-metrics.md` | 단원별 정량 지표 표 | 수정 전후 수치 비교 |

## 1. 감사 결론 요약

1. **코드 셀은 Unit 02~15가 균일합니다.** 셀 길이 중앙값 16줄/19줄, 한글 주석 32%/35%, 정의 셀 배너 98%/98%입니다. 코드 스타일 전면 개편은 필요 없습니다.
2. **웹 본문은 전·후반이 아니라 단원 묶음별로 갈립니다.** Unit 07~10·12가 가장 안정적인 기준선이고, Unit 11·13·14와 Unit 05 후반(11·12·12b)이 다른 책처럼 읽힙니다.
3. **읽기 난이도는 오르지만 쓰기 난이도는 Unit 03~14 내내 평평합니다.** 학생용 `# TODO`는 주석의 정답 줄을 옮겨 적는 수준이고, 미니 프로젝트는 직전 강의보다 쉽습니다.
4. **중간 경계(06→07)는 절벽이 아닙니다.** 가장 큰 낙차는 Unit 01→02이고, 절벽은 단원 안쪽(05-07, 06-04, 11-01, 12-01, 15-03↔04)에 있습니다.
5. **가장 급한 것은 정확성 결함입니다.** 깨진 툴팁, 출력과 어긋난 해설 숫자, 학생 실행을 깨는 코드 불일치가 주로 전반부에 있습니다.

## 2. 작업 전에 알아야 할 함정

- **`data-tip`을 정규식으로 일괄 치환하지 마세요.** Unit 06의 `\1\1\1` 파손 55건이 바로 그 사고입니다. 툴팁은 한 건씩 손으로 고칩니다.
- **`data-tip` 안의 `**`와 백틱은 화면에서 깨져 보이지 않습니다.** `web/assets/js/app.js:523`의 `formatTipBodyHtml`이 `<strong>`·`<code>`로 변환합니다. 기존 473건을 일괄 제거할 필요가 없습니다. 새로 쓰는 툴팁만 `CLAUDE.md` 규칙대로 평문으로 씁니다.
- **모범 레퍼런스 5선 중 2편은 캘리브레이션에 쓰지 마세요.** `02-04`는 형광펜 0건, `13-05`는 `data-tip` 0건에 트레이스백이 저장돼 있습니다. 고쳐지기 전까지는 `05-05`, `07-01`, `09-03`과 함께 `10-03`, `12-01`을 기준으로 삼습니다.
- **시수·배지·강의 수를 바꾸는 해법은 쓰지 않습니다.** `.badge-time`, `.badge-unit`, 슬라이드 `time_badge`·`unit_badge`는 불변이고 `check_schedule_budget.py` 600.0h를 지켜야 합니다. 분량 조정은 강의를 쪼개지 말고 "선택 읽기"로 내리는 방식으로 합니다.
- **동기화 감사기가 못 잡는 손상이 있습니다.** 해설 문장 속 숫자, 깨진 `data-tip`, 저장된 stderr, 셀 중복·순서 뒤섞임은 `--strict` 0건이어도 남습니다. 수정한 파일은 눈으로 한 번 더 대조합니다.
- **완성본 노트북을 고치면 반드시 재실행합니다.** 실모델(`OPENAI_API_KEY`)과 실 PostgreSQL로 `nbconvert --execute --inplace` 후, 웹·슬라이드 해설의 수치를 새 출력과 1:1로 맞춥니다. 실행마다 변하는 값은 숫자 대신 "초안보다 짧아져 통과" 같은 관계로 서술하면 다시 어긋나지 않습니다.

## 3. Wave 0 — 정확성 결함 (즉시)

학습자가 틀린 내용을 보거나 실행이 깨지는 항목입니다. 구조 변경 없이 고칠 수 있습니다.

| # | 위치 | 문제 | 조치 방향 |
|---|---|---|---|
| 0-1 | `web/pre-mid/unit-06/05, 06, 06b, 07, 08, 09, 10` | `data-tip` 55개가 `\1\1\1…`로 깨짐(7+9+3+9+11+7+9) | `git show 7d3f9a5e^:<경로>`에서 원래 문구를 되살리고, 그 뒤 코드가 바뀐 줄만 새로 씀. `unit-03/index.html:130`, `unit-06/index.html:158`의 어미가 잘린 툴팁도 함께 |
| 0-2 | `notebooks-student/unit-05/05_loops_and_termination.ipynb` 셀 [12] | `format_messages(draft=…)`인데 프롬프트 변수는 `{summary}` → TODO를 맞게 채워도 `KeyError` | 완성본 셀 [12]와 같은 인자 조합으로 맞춤 |
| 0-3 | `web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html:267, :646` | `run_single_call` 정의에 없는 `check_spring` 인자를 호출부에서 넘김 | 웹 정의를 노트북과 일치 |
| 0-4 | Unit 04~06 웹 해설 숫자 | 저장 출력과 불일치: `04-06:214`, `04-08:469·485·689`, `04-09:283·285·483·506·527`, `04-11:956`, `05-02:600`, `05-05:167·683·779·807·839`, `06-01:441`, `06-08:84·723`, `06-09:516`, `06-10:365·791·991` | 현재 저장 출력에 맞춤. 전체 표는 `report-w2` (d-1) |
| 0-5 | `05-05` 노트북·웹 | 설명은 12자 상한, 코드는 `max_chars: 2` / 설명은 52자, 코드는 `> 55` | 한 값으로 정하고 노트북·웹·슬라이드를 함께 맞춤 |
| 0-6 | `notebooks/unit-04/09…` 코드28 | 예상은 "2~3회차 합격", 저장 출력은 40→60→65점으로 끝내 불합격인데 해설 없음 | 불합격 결과를 그대로 해설하거나 조건을 다듬어 재실행 |
| 0-7 | `13-05` 노트북 #11, 웹 `:265~324` | `RuntimeError: Event loop is closed` 트레이스백과 로컬 절대 경로(`/Users/…`) 저장 | 연결 종료를 정리해 재실행. `14-07`의 `close_store_task` 참고 |
| 0-8 | `web/post-mid/unit-13/mp13-…html:79~83` | 학생용 셀에 정답 노출 | `# TODO` 빈칸으로 복원 |
| 0-9 | `web/post-mid/unit-14/01~06` 백지 훈련 | 정답 코드가 접기 없이 평문 노출 | `.callout-blank-drill` + `<details class="blank-solution">` 구조로 감쌈 |
| 0-10 | `notebooks/unit-07/00_python_bridge.ipynb` 셀 48(코드21) | 미실행 50줄 셀에 `assert` 3줄, 100자 초과 줄 4개 | 정의/관찰 셀로 나누고 `print` 관찰로 전환, 재실행 |
| 0-11 | `web/post-mid/unit-15/03:157~184`, `04`, `11:835` | `soft_check` 16회, `ScriptedChatModel` 1회 | `print`/일반 pytest 패턴과 현행 용어로 교체 |
| 0-12 | `web/post-mid/unit-15/03:479~480` ↔ `04:450~455` | 첫 커밋 조건 충돌(답변 함수 2/2 통과 대 청크 검사만) | "규칙 커밋 → 청크 검사 → 답변 검사" 순서로 일치 |
| 0-13 | Unit 11 기동 안내 | `reading-guide.html:46`은 `docker run`, `unit-11/index.html:236`은 `docker compose up -d`(compose 파일 없음). 컨테이너 이름 `hk-toss-pgvector` 대 `care-pgvector-db` | 한 절차·한 이름으로 통일. 어느 이름이 정본인지는 §7 결정 사항 |
| 0-14 | `web/pre-mid/unit-02/03…html:70~80` | `.env.example` 자리표시자 키가 `bool(os.getenv(…))` 확인에서 True로 통과 | 자리표시자 여부까지 확인하고 인증 오류 대처 한 단락 추가 |
| 0-15 | `web/post-mid/unit-07/01~07`, `web/pre-mid/unit-03/01:400` | 출력에 ANSI 제어문자 `\x1b[1m` 노출 | 출력 블록 정제 |
| 0-16 | 그 밖의 소결함 | `06-08:723` "포함되었습왔습니다", `05-07b:309·323` "실행 횟수 확인로/를", `12-02:546` `{{'PASS': 3}}`, `ui_06` 절 번호 3→5, 학생본 `06-10` 셀 6 "원천 봉쇄", 미정의 CSS 클래스(`.io-card`, `.callout-tip`, `.callout-info`), `unit-13/index.html:248~255` 태그 교차, `unit-14/06:57~85` 목록 번호 리셋 | 건별 수정 |

## 4. Wave 1 — 웹 스타일 평준화

목표 골격은 Unit 07~10·12입니다: 3문장 `lesson-lead` → 절 도입 2~3문장 서사 → 셀 앞 1문장 안내 → 핵심 1~3줄 `data-tip` → 주요 출력 뒤 `.output-note` → 절 말미 `callout-pitfall` → 하단 백지 훈련.

| # | 대상 | 현재 상태 | 조치 방향 |
|---|---|---|---|
| 1-1 | Unit 11 `01~07` (7편) | `lesson-lead` 0/7, 본문 형광펜 0%, `.output-note` 0/52, 백지 훈련 0, 절마다 1줄 비유·실수 박스 기계 반복 | 서사 리드 복원, 핵심 출력(제약 위반·롤백·SQL 검사)에 `.output-note`, 반복 박스는 핵심 지점으로 압축 |
| 1-2 | Unit 13 `01, 02, 03, 03a, 04` (5편) | `<h4>셀 N · …</h4>`, 난수 ID, 한 `<p>`에 비유+실수 접합, `.output-note` 0 | 수제 골격으로 재작성. `04b~07`에도 `data-tip`·`callout-pitfall` 보강 |
| 1-3 | Unit 13·14 전체 (21편) | `data-tip` 0개 | 강의당 핵심 줄 6~8개 |
| 1-4 | Unit 14 `01~11` | 코드 헤더에 주석 문장 통째 복사, 본문 형광펜 0(색상 범례만 있음), `08~11`은 250줄대 요약 | 헤더를 명사구 제목으로, 본문 형광펜 배치, `08~11`에 도입 서사·출력 해설 보충 |
| 1-5 | `05-11`, `05-12`, `05-12b`, `03-13b`, `03-14b` | 본문 서술 `<p>` 0~6개, 코드 셀 8~17개 연속 나열 | 셀 사이 1~2문장 브리지와 `.output-note`. Unit 05 전체 `data-tip`(편당 1.3개) 보강 |
| 1-6 | `09-01`, `01b`, `01c` | 부록형 카드 템플릿으로 `09-03~07`과 이원화 | `09-03` 골격에 맞춤 |
| 1-7 | 덧댄 단문 패치 | `05-07c:45`, `04-05:69`, `06-01:35` 등 서사 문단 위에 무강조 단문이 붙어 내용 중복 | 아래 서사 문단과 한 호흡으로 합침 |
| 1-8 | `02-04`, `13-05` (모범 레퍼런스) | 기준 문서와 실제 파일 괴리 | 보강하거나 `CLAUDE.md` 목록에서 교체(§7 결정 사항) |

후반부 `.output-note`는 전반부 수준(편당 9.7개)으로 되돌리지 않습니다. 직관에 어긋나거나 모양이 낯선 출력에만 붙이고, "준비되었습니다"류의 빈 해설은 지웁니다. 후반부 본문이 가벼운 것 자체는 `07-01`, `07-04`, `08-07`, `08-09`에서 좋게 작동합니다.

## 5. Wave 2 — 체감 난이도 조정

모두 기존 실습의 제시 순서·빈칸·완료 조건 조정입니다. 시수와 강의 수는 그대로 둡니다.

| # | 대상 | 문제 | 조치 방향 |
|---|---|---|---|
| 2-1 | 미니 프로젝트 `MP-05, 08, 09, 11, 13, 14` | 3단계 × 한 줄 TODO. MP-11은 MCP 조회 한 번, MP-14는 `str(2 + 3)` 수준 | 현재 과제는 워밍업 단계로 남기고, 직전 강의 부품 2개 이상을 조립하는 단계 추가. 규모는 §7 결정 사항 |
| 2-2 | 학생용 TODO 힌트 (Unit 05 이후) | 처음부터 끝까지 정답 줄 안내 | 단원 안에서 앞 절은 정답 줄, 중반은 "어느 셀 패턴 참고", 마지막 정규 절은 방향만. 정답 유출 0건 규칙은 유지 |
| 2-3 | 힌트 없는 큰 TODO | `02-08 send_turn`(약 12줄), `03-13b`, `06-10` TODO 5, `07-00` TODO 3·4 | 본보기 호출 1개와 미완성 가드 추가 |
| 2-4 | `05-07` 셀 24~42 | `@tool → bind_tools → ToolNode → ToolMessage`가 07-01보다 먼저 등장 | 공지 그래프(셀 18~22)로 이력 조회·복원까지 닫고 도구 결재는 07-03 이후 재방문. 셀 46~52와 학생 TODO 5도 함께 변경 |
| 2-5 | `06-04` 셀 12~20 | 학생이 동기화 함수 두 개를 빈 상태에서 구현 | 직렬화 뼈대 제공, 학생은 중복 1건·누락 1건 설명 |
| 2-6 | `11-01` 셀 14~15 | SELECT 기초보다 부분 고유 인덱스·롤백 검산이 먼저 | FK/CHECK 실패 관찰은 유지, 롤백 설명은 11-05와 연결 |
| 2-7 | `12-01` 학생 셀 4 TODO 1 | 과정 첫 자기 재귀 함수 | 문자열 → 목록 한 단계 → 중첩 사전 순서로 예시, 학생은 한 분기만 |
| 2-8 | `10-01` 셀 9·14·17 | 경로·지침·체크포인트·공유 저장소를 한 번에 추가 | 경로 추가, 공용 지침 읽기, 새 스레드 관찰을 분리 |
| 2-9 | `06-10` | 1.5시간 배정에 평문 약 5만 자, 첫 셀 import 약 25개 | 반례 테스트·경계값 점검을 선택 읽기로 내림 |
| 2-10 | Unit 01→02 | 분량 2~4배, 채점이 `assert`에서 눈 대조로 전환, 예고 없음 | Unit 01 끝에 예고, 02-03의 예외 5종·`__mro__`를 선택 읽기로, 셀 번호 표기 통일 |
| 2-11 | 선수 링크 오류 | `04-05`가 "01-11 비동기 기초"를 가리키나 01-11에 비동기 없음 / `15-11:407`이 09-03을 결정론 테스트로 참조(실제는 09-02·10-03) / `04-08` 셀 6과 웹 `:146~160` 빈 응답 분기 불일치 | 링크와 분기 정정 |
| 2-12 | Unit 13·14 | 통과는 하지만 직접 만드는 경험이 없음(`14-07`에서 테스트 함수를 한 줄도 쓰지 않음) | 13에 uvicorn 실기동 1회, 14-07에 테스트 함수 TODO 1개. 13-05 백지 훈련 전에 `Depends`를 본문에서 다룸 |
| 2-13 | `06-01` | LangSmith 가입·키 발급 절차 없음, 키 없을 때 라벨이 "무료 한도 초과" | 가입→발급→`.env`→확인 4단계 추가, 라벨 정정 |

## 6. Wave 3 — 다듬기

- **용어**: `문맥`↔`컨텍스트`, `안전장치`↔`가드레일`, `스레드`↔`대화방`. 단원 첫 등장 시 1회 병기 후 단원 안에서는 하나로 고정.
- **콜아웃 제목**: `⚠️ 초보자 단골 실수`(CLAUDE.md 표기)로 통일. Unit 11의 `.callout-title` 누락 26건 복원.
- **`.output-note` 접두어**: 5종 → `<strong>🔍 출력 결과 읽기:</strong>` 하나로. Unit 14의 `<p class="output-note">`는 `<div>`로.
- **`# 예상 결과` 위치**: 셀 끝으로 통일.
- **과장 표현**: "원천 차단" 18건(전반 5, 후반 13 — `08-01:87`, `08-06:54`, `08-09:215·394·449`, `10-04:194·195`, `15-05:156·671`, `15-10:79`, `15-11:236`, `15/index:253·335` 등)을 실제 방어 범위가 드러나는 표현으로.
- **편집 메타 발언**: 분반·폴더 번호·정본 생략 안내(Unit 13·14·15), `05-10:913`, `06-05:259`, `06-07:297~298`의 편집 이력 문장.
- **옛 단원 번호**: 그림 번호(`그림 9-0`, `10-0`, `12-*`), `01강 C9` 같은 편집 약어. 학생이 입력하는 경로(`apps/unit-09`, `deploy/unit-10`, `doctor.py --stage unit08`)는 폴더 이동 대신 읽기 가이드에 대조표 한 곳.
- **`P100` 뜻 충돌**: 03·05·06·12·14는 배송 등급, `09-03`만 상품 코드 → `09-03`을 `P101` 계열로.
- **지표 이름**: `06-05`의 `keyword_completeness`와 `06-09`의 `keyword_accuracy` 통일 또는 관계 명시.
- **모델 생성 전환**: `ChatOpenAI` → `init_chat_model` 전환 이유를 07-01에 한 문장.
- **낡은 예고 문구**: `unit-02/index.html:114·185`, `unit-04/index.html:298`, `unit-05/index.html:281`의 `AppTest`, Unit 07 index의 "상용 MCP 4종"·"Streamable HTTP".

## 7. 작업 전 결정이 필요한 것

착수 전에 저자 확인이 필요한 항목과, 답이 없을 때의 기본값입니다.

| 결정 사항 | 기본값 |
|---|---|
| PostgreSQL 컨테이너 정본 이름 | **결정됨(2026-12-28)**: 실습용 공유 DB는 `hk-toss-pgvector`. §10-1 참조 |
| 미니 프로젝트 재설계 규모 | 기존 3단계 유지 + 조립 단계 1개 추가 |
| `05-07` 도구 그래프를 07-03 뒤로 옮길지 | 옮기지 않고 "07-01에서 다시 조립합니다" 예고와 선택 표시만 추가(셀 46 TODO 5 의존성 때문) |
| 모범 레퍼런스 `02-04`, `13-05` 처리 | 파일을 보강하고 `CLAUDE.md` 목록은 유지 |
| `data-tip` 마크다운 규약(가이드는 금지, 렌더러는 지원) | 신규 툴팁은 평문, 기존 것은 그대로 둠 |

## 8. 수정 후 검증

Wave 하나를 마칠 때마다 건드린 단원에 대해 실행합니다.

```bash
.venv/bin/python scripts/check_notebook_web_sync.py --unit unit-XX --strict
.venv/bin/python scripts/validate_slides.py --unit unit-XX --strict
.venv/bin/python scripts/validate_student_notebooks.py --strict
.venv/bin/python scripts/check_schedule_budget.py
```

감사기가 못 잡는 항목은 아래 명령으로 따로 확인합니다.

```bash
# 깨진 툴팁이 남아 있지 않은지 (0이어야 함)
grep -rc 'data-tip="\\1' web/pre-mid web/post-mid | grep -v ':0$'
# 저장된 트레이스백·로컬 경로
grep -rln 'Event loop is closed\|/Users/' web/pre-mid web/post-mid
# 금지 패턴
grep -rn 'soft_check\|ScriptedChatModel\|RuleChatModel\|force_mock' web notebooks notebooks-student
# 단원별 밀도 (수정 전 값은 report-w5 (b)-1 표)
for u in 11 13 14; do echo "u$u tip=$(cat web/post-mid/unit-$u/[0-9]*.html | grep -o 'data-tip=' | wc -l) note=$(cat web/post-mid/unit-$u/[0-9]*.html | grep -o 'class="output-note"' | wc -l)"; done
```

수정 전 기준값: Unit 11 `data-tip` 42 / `.output-note` 0, Unit 13 0 / 33, Unit 14 0 / 23.

## 9. 감사의 한계

- 정량 계측은 웹·완성본·학생본 전수이지만, 원문 정독은 웹 약 90편, 노트북 36편, 학생본 약 38편입니다. 표본 밖 절에도 같은 유형의 결함이 있을 수 있습니다.
- 슬라이드(`docs/slides-spec/`, `web/slides/`), 부록, 별책, `apps/` 내부, 노트북 재실행 결과는 감사하지 않았습니다.
- 난이도 점수는 모델의 판단이며 실제 수강생 조사가 아닙니다.
- 이 문서의 줄 번호는 커밋 `7d3f9a5e` 기준입니다. 앞선 Wave에서 파일을 고치면 줄 번호가 밀리므로 인용 문구로 다시 찾으세요.

## 10. Wave 4 — 저자 결정 3건 반영 (2026-12-28)

Wave 0~3 뒤 저자가 내린 결정입니다. `CLAUDE.md`, `docs/claude-handoff-gemini-style-guide.md`, `.agents/skills/textbook-review-workflow/`의 규칙 문구는 이미 이 결정에 맞춰 고쳐 두었고, 교재 본문은 아직 그대로입니다.

### 10-1. 컨테이너 이름: 실습용 공유 DB는 `hk-toss-pgvector`

두 이름은 원래 서로 다른 컨테이너입니다. `hk-toss-pgvector`는 읽기 가이드의 `docker run`으로 66일차에 만들어 Unit 11~15와 부록, 별책이 계속 쓰는 DB이고, `care-pgvector-db`는 `deploy/unit-10/docker-compose.yml`이 Unit 14 배포 실습에서 만드는 컨테이너입니다. 둘 다 `127.0.0.1:15432`를 쓰므로 동시에 뜨지 않습니다. Compose의 `container_name`을 바꾸면 이미 있는 컨테이너와 이름이 충돌하고, 반대로 책 전체를 `care-pgvector-db`로 바꾸면 `README.md`, `scripts/doctor.py`, 읽기 가이드, 별책 증거 JSON까지 고쳐야 하므로, 이름은 둘 다 두고 쓰임새를 나눕니다.

- "지금 실습 PC에서 떠 있는 DB"를 가리키는 문장은 모두 `hk-toss-pgvector`로 씁니다.
- `care-pgvector-db`는 Compose 명세를 읽거나 Compose로 띄운 환경(EC2 런북 포함)을 말할 때만 씁니다.

고칠 곳입니다.

| 위치 | 현재 | 고칠 내용 |
|---|---|---|
| `web/appendix/13-postgresql-pgvector-recursive-graphrag.html:86`, `:185`, 슬라이드 명세 `appendix/13…json:194` | 로컬 실습 DB를 `care-pgvector-db`라고 부름(같은 파일의 다른 줄은 `hk-toss-pgvector`) | `hk-toss-pgvector`로 통일 |
| `14-03` 4절(완성본·학생본 노트북 제목·주석, 웹 `:93`, `:278~287`, 슬라이드 명세 `:220~222`) | "실행 중인 로컬 `care-pgvector-db`" 실측 | Compose를 띄우지 않은 학생이 접속하는 DB는 `hk-toss-pgvector`입니다. "지금 `15432`에 떠 있는 DB(기본은 `hk-toss-pgvector`)"로 고치고, Compose를 실제로 띄운 경우에만 `care-pgvector-db`라고 안내 |
| `14-04` 사전 지식(완성본·학생본 `:30`, 웹 `:108`) | "로컬 `care-pgvector-db`" | 위와 같은 기준 |
| `14-04` 완성본·학생본 | `PG_CONTAINER` 대상 안내가 도전본에만 있음 | 도전본 `:19`, `:432`의 "공유 DB는 `hk-toss-pgvector`, Compose는 `care-pgvector-db`" 안내를 같은 결로 맞춤 |
| `14-06:431`(웹), 노트북 `db_backup_cmd` | `docker exec care-pgvector-db pg_dump …` | EC2에서 Compose로 띄운 환경의 명령이므로 유지. 로컬에서 따라 할 때는 이름이 다르다는 한 줄만 추가 |
| `web/post-mid/unit-13/index.html:248` | `docker compose … up -d db` 한 줄만 실행하라고 안내 | 이미 `hk-toss-pgvector`가 떠 있으면 포트가 충돌합니다. `unit-11/index.html:266`처럼 `docker start hk-toss-pgvector` 안내로 교체 |
| `scripts/doctor.py:655~657` | "Unit 08~11 표준 공유 DB", "Unit 10 Docker Compose DB" | 옛 단원 번호를 현재 번호(Unit 11~15 공유 DB, Unit 14 Compose DB)로 수정 |
| `README.md:252`, `web/post-mid/reading-guide.html:137` | 두 이름을 `/`로 나란히 적음 | "공유 DB `hk-toss-pgvector`, Unit 14 Compose 실습 중에는 `care-pgvector-db`"로 구분해 표기 |

`web/practice-book/postgres/evidence/*.json`은 실제 수집한 증거이므로 손대지 않습니다.

### 10-2. 대역 모델 전면 금지: 테스트·리허설 절도 실모델로

`GenericFakeChatModel`, `ToolFakeChatModel`, `TinyScriptedModel`, `RuleChatModel`, `ScriptedChatModel`처럼 대본대로 답하는 모델은 주제가 테스트인 절에서도 쓰지 않습니다. 각 절은 실모델(`gpt-6-luna`, `reasoning_effort="none"`, `temperature=0`)을 호출하고, 저장된 실제 출력으로 궤적·실행 건수·장부 상태를 확인하는 내용으로 다시 씁니다. "API 비용 `$0`", "수 밀리초", "결정론적 리허설" 같은 문구도 함께 사라져야 합니다.

| 강의 | 대역이 쓰인 곳 | 다시 쓸 방향 |
|---|---|---|
| `09-02` 3절 (완성본 셀 11~13, 학생본 TODO 4, 도전본, 웹, 슬라이드) | `ToolFakeChatModel` 3턴 대본으로 궤적·장부 리허설 | 같은 `ORD-102` 요청을 실모델 에이전트로 실행해 `extract_trajectory`와 장부를 확인. 학습 목표 4번, 핵심 요약 3번째 줄, 학생본 TODO 4도 교체 |
| `10-03` 2절 전체와 백지 훈련 (셀 12~18, 웹, 슬라이드, `web/post-mid/unit-10/index.html`, `10-02`의 다음 강의 예고) | `ToolFakeChatModel` + `save_limit`으로 승인 전 0건 → 승인 후 1건 | `save_limit` 도구와 `interrupt_on`은 그대로 두고 모델만 실모델로. 강의 제목의 "결정론적 테스트", 준비 안내("2절은 `GenericFakeChatModel` 대본으로"), 학습 목표 3번도 수정 |
| `12-05b` (완성본·학생본·도전본 리허설 셀, 웹 `:30`, `:343~374`, 슬라이드) | `fake_reflector`로 `make_reflection_lm` 배선 확인 | 실모델로 어댑터를 한 번 호출해 반환 형태를 확인. `application/json` 출력의 최상위 10개 키는 보존 |
| `12-04` 도전본 `:19`, `:324` | `RuleChatModel`로 승인 순서·DB 부작용 감사 | 실모델 에이전트로 교체 |
| `12-04b` 도전본 `:113`, `:799~817` | `GenericFakeChatModel`로 2·3번째 턴 고객 대사 고정 | 실모델 고객 시뮬레이터로 교체 |
| `14-04` 도전본 `:60~63` | `TinyScriptedModel` | 완성본과 같은 실모델 경로로 교체 |
| `09-06` 도전본 `:1002` 부근 | 핑퐁만 하는 `scripted` 대본 모델로 `recursion_limit` 중단 확인 | 실모델 에이전트 구성으로 같은 중단을 관찰하도록 교체 |
| `15-11` 웹 `:461`, `:486~488`, `:889` | `DeterministicDayPilotChatModel` 기본 모드, "`GenericFakeChatModel` 기반 $0 결정론적 테스트" 완료 관문 | 실모델 실행을 기본으로 서술하고 완료 관문 문구 교체. `apps/daypilot/backend/src/daypilot/agents/planner_agent.py`의 기본 모드도 함께 판단 |
| 그림 | `focus-u10b-03-zero-cost-hitl-test-spotlight.svg`, `mermaid-u10b-03-interrupt-on-hitl-graph.svg`, `anim-u10-pytest-smoke-suite.svg` | 대본 모델·`$0` 문구 교체 |
| 학생이 실행하는 앱 | `apps/unit-07/04_handoff_desk_chatbot.py`, `apps/unit-09/care_agent_api_lite.py`, `apps/unit-10b/01_deep_agent_streamlit_studio.py`, `apps/unit-11/01_multiturn_sim_and_gepa_studio.py`, `apps/mini-projects/mp13_sales_hitl_console_app.py` | `RuleChatModel` 데모 모드를 걷어 내고 실모델만 사용 |
| 공용 모듈 | `src/langchain_lecture/fakes.py`, 다운로드 표의 `fakes.py` 링크(`12-05b` 웹 `:67`) | 위를 다 고친 뒤 참조가 0건이면 모듈과 링크 삭제 |
| 검사기 | `scripts/check_notebook_web_sync.py:49` `FAKE_MODEL_RE` | 지금은 대역 셀을 `assert` 검사에서 빼 주는 용도입니다. 대역이 0건이 되면 "대역 모델 발견 시 실패"로 바꿈 |

재실행이 필요한 완성본은 `09-02`, `10-03`, `12-05b`입니다(`12-05b`는 GEPA 탐색 비용이 큽니다). 실모델은 응답이 매번 조금씩 달라지므로 해설은 저장된 출력의 실제 수치에 맞추고, "항상 같은 결과"를 전제로 한 문장은 남기지 않습니다.

저장소 내부 회귀 테스트(`tests/`, `apps/daypilot/backend/tests/`)에서 쓰는 대역은 학생이 읽는 교재가 아니므로 이번 범위에 넣지 않았습니다. 여기까지 금지할지는 저자 확인이 필요합니다.

### 10-3. `Unit 15` pytest 발췌에서 `assert` 제거

`14-07` 예외를 `Unit 15`로 넓히지 않습니다. 테스트 코드의 단언 줄을 싣는 대신, 그 테스트(또는 같은 요청)를 실제로 실행한 출력을 보여 주고 해설합니다.

| 위치 | 현재 | 고칠 내용 |
|---|---|---|
| `15-06` 웹 `:364`, `:665`, `:699`, `:713` | pytest 발췌의 `assert` 줄 | 요청을 보내 상태 코드·겹침 분 수를 `print`한 실행 결과와 `.output-note` 해설로 교체 |
| `15-11` 웹 `:743`, `:757` | 소유권 `403`, 동시 승인 6건 중 `200` 1건·`409` 5건 단언 | 실제 실행 출력(상태 코드 목록)과 해설로 교체 |
| `15-02:132`, `15-06:134`, `:232` | 에이전트가 테스트를 고치는 사례를 설명하며 `assert …` 식을 인용 | 사례 설명 자체는 필요하므로, 식 인용을 "기대값 `409`를 `200`도 허용하도록 고친다"처럼 풀어 씀 |

`14-07`의 기존 예외는 이번 결정의 대상이 아니라고 보고 그대로 두었습니다.

