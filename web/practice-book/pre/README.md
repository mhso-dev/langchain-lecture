# 전반부 실습교재 · Unit 01–06

30개 미션을 해당 단원 학습 후 진행합니다. Unit 01은 미션 1~4를 키 없이 실행하고 멈춥니다. 미션 5는 본 교재 Unit 02의 03강을 마치고 진행합니다. **미션 5와 Unit 02~06은 실제 OpenAI API 키와 네트워크가 필요**합니다. API 호출에는 비용이 발생합니다. 키가 없으면 명확한 오류로 중단하며 모의 응답으로 진행하지 않습니다.

첫날에는 본 교재 01강 첫 셀의 `데이터 폴더 존재 여부: True`와 경계값 문제를 따로 확인합니다. 커널이 준비되지 않아도 1,199 · 1,200 · 1,201 중 1,200을 초과하는 값과 이상인 값을 골라 보세요. 별책의 첫 셀은 별도 CSV를 찾아 `데이터 준비: True`를 표시합니다.

## 학생 실행 순서

전체 ZIP을 풀고 `pre` 폴더에서 시작합니다. 노트북만 받으면 `labs`와 `data`가 없어 실행되지 않습니다.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ipykernel install --user --name pre-practice --display-name "Python (pre-practice)"
```

모델을 호출하는 실습에서는 `OPENAI_API_KEY`를 터미널 환경에 먼저 설정한 뒤 같은 터미널에서 `python -m jupyter lab notebooks`를 실행하세요. 값을 코드·노트북·로그에 넣거나 출력하지 마세요. 기본 생성 모델은 `gpt-6-luna`(추론 강도 `none`), 임베딩은 `text-embedding-3-small`입니다. 필요하면 `OPENAI_MODEL`로 생성 모델을, `OPENAI_REASONING_EFFORT`로 추론 강도를 바꿀 수 있지만 출력과 평가 결과도 달라질 수 있습니다.

키를 명령 기록에 남기지 않는 입력 예시입니다.

```sh
# macOS 기본 zsh에서 입력은 화면에 표시되지 않습니다.
read -s 'OPENAI_API_KEY?OpenAI API key: '
export OPENAI_API_KEY
python -m jupyter lab notebooks
```

Windows PowerShell은 `py -3.12 -m venv .venv`, `.venv\Scripts\Activate.ps1`로 환경을 만듭니다. Windows와 깨끗한 환경 설치는 검증 대기입니다. 보안 환경변수 입력은 수업 운영 환경의 안내를 따르세요.

학생용 작성 노트북은 TODO 과제입니다. Unit 01은 미션 5에서, 나머지는 시작 셀에서 키 유무를 확인하고 미션별로 코드를 작성합니다. `NotImplementedError`는 아직 작성하지 않은 미션의 표시입니다. 해설의 저장 출력은 실제 API로 실행한 결과이며 재실행 시 문장이 달라질 수 있습니다.

## 단원별 실제 호출과 결과 사용

| 단원 | 실제 API | 학생이 결과를 쓰는 곳 |
|---|---|---|
| 01 | 제공 함수 `make_handover`의 생성 요청 | 정제한 정상/거절 데이터와 인수인계 메모를 비교하고 파일 저장 |
| 02 | `Notice` 구조화 생성 | 본문 사실 검사, 사람 검수 기록, 최종 공지 JSON |
| 03 | 임베딩 API 및 생성 API | 검색 문맥/출처 비교, 실제 규정 답변과 근거 없는 질문의 보류 확인 |
| 04 | 구조화 라우터 + 비동기 검토 3개 | 안전·접근성·문구 보완 계획과 실제 오류/시도 수 확인 |
| 05 | A/B 대본 생성 | 대본을 읽고 승인/보류 후 스레드 교차 재개 |
| 06 | 배치 답변 생성 + 별도 LLM Judge | 정답/근거/보류/Judge를 함께 비교해 SHIP/HOLD 결정 |

Unit 02의 첫 호출을 마치고 분실물 미션 5로 돌아와 제공 함수의 입력과 반환 문자열을 비교합니다. `labs/live.py`에 실제 API 호출이 모여 있습니다. 모델은 정답을 보장하지 않으며 실패 결과도 숨기지 않습니다. Unit 04는 실제 일시 오류만 해당 작업을 한 번 재시도합니다. 이번 실행에서 오류가 없었다면 실패/재시도 경로는 미관찰로 기록합니다.

합성 `film-notices.json`과 `failure-traces.json`은 의미 반전과 실패 진단을 설명하는 보조 자료입니다. 실제 생성 결과를 대신하지 않습니다. Unit 06의 골든 정답은 생성 모델에 전달하지 않으며 Judge도 정답을 보지 않고 근거 충실성을 평가합니다.

## 앱 실행과 직접 조작

키가 설정된 터미널에서 각각 실행합니다. 버튼을 누를 때만 API를 호출합니다.

```sh
python -m streamlit run apps/unit02_notice.py
python -m streamlit run apps/unit03_boundary.py
python -m streamlit run apps/unit04_festival.py
python -m streamlit run apps/unit05_podcast.py
python -m streamlit run apps/unit06_evaluation.py
```

- Unit 02: 실제 API 공지 만들기 → LIVE 선택 → 원문 대조 → 확인/반려 기록 → F02로 이동했다가 LIVE로 복귀.
- Unit 03: 쪽별 분할 → 근거 확인 → 실제 임베딩/답변 관찰 → 공지 단위 연결 → 다시 확인.
- Unit 04: T01 검토 실행 → 세 실제 검토 내용과 시도 수 → T03 추가 질문.
- Unit 05: A 생성·중단 → B 생성·중단 → B 대본 검수·확인·재개 → A 상태 확인 → A 보류 재개.
- Unit 06: 기준선 dev → 후보 dev → 고정 후보 holdout. 실제 판정을 기록하며 SHIP을 강제하지 않습니다.

## 제작자 재검증

```sh
python scripts/verify.py
python scripts/render_html.py
python scripts/check_parity.py
# Chrome과 Node.js/Playwright가 필요합니다.
npm install --no-save playwright
python scripts/run_browser_checks.py
python scripts/package.py
```

`verify.py`는 해설 6권을 새로 실행하므로 유상 API 요청이 발생합니다. 브라우저 검증도 새 API 요청을 보냅니다. 성공 응답 ID·모델·usage만 `evidence/api-calls.jsonl`에 기록하며 키·요청 헤더·환경 덤프는 기록하지 않습니다. 노트북 실행 결과는 `evidence/verification.json`, UI 기록은 `evidence/browser.json`, 종합 범위는 `evidence/REPORT.md`에 있습니다.

검증 서버는 127.0.0.1의 18500, 18502~18506을 사용하며 사용 중이면 중단합니다. 시작한 서버만 종료합니다. `PLAYWRIGHT_MODULE`로 기존 설치 위치를 사용할 수 있습니다. `scripts/with_project_key.py`는 제작자의 공식 체크아웃에서 키 한 값만 자식 프로세스로 전달하는 로컬 검증 보조 도구이며 학생 배포 ZIP에는 포함되지 않습니다.

`build_book.py`는 학생/해설 노트북을 초기화합니다. 작성 중인 학생 파일에 실행하지 마세요. 원자료는 `data/provenance.json`으로 검증합니다. InMemorySaver와 Streamlit 세션은 재시작 영속성을 보장하지 않습니다. LangSmith 클라우드 업로드와 운영 배포는 수행하지 않았습니다.
