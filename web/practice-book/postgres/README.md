# 공방 좌석예약 PostgreSQL 실습 별책

시작 페이지: [index.html](index.html). 3일 × 8시간, 독립 미션 18개. 합성 데이터만 사용하며 **모든 미션에서 OpenAI API 키가 필수**입니다. 학생·해설 각각 18회씩 실제 모델 분석을 수행합니다.

## 빠른 실행

터미널에서 이 폴더로 이동합니다. Docker Desktop과 Python 3.12, uv가 필요합니다.

```sh
cd web/practice-book/postgres
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python lab.py start
.venv/bin/python lab.py reset
.venv/bin/python lab.py status
```

`start`는 `postgres:16-alpine` 이미지가 없으면 Docker에서 내려받습니다. 127.0.0.1의 임의 포트, 고유 컨테이너 ID와 표식, tmpfs 저장소를 사용합니다. 공용 5432/5433/15432/25432 포트, 기존 컨테이너, Docker 볼륨은 쓰지 않습니다. `.runtime.json`은 비밀번호를 포함하는 로컬 파일(0600)이므로 공유하지 않습니다. 외부 DATABASE_URL은 받지 않습니다. 컨테이너 표식과 실제 포트를 매 연결에서 확인합니다.

## API 키와 모델 분석 (필수)

준비 셀에서 환경변수 `OPENAI_API_KEY`를 확인하고 없으면 `getpass`로 숨김 입력합니다. 키를 코드 셀에 쓰거나 출력하지 마세요. 저자 재검증은 `verify.py --key-file <공식 프로젝트의 .env 경로>`로 **OPENAI_API_KEY의 단일 값만** 해당 프로세스에 읽습니다. .env 전체를 source/load하지 않으며 다른 설정·DB 주소는 읽지 않습니다. 키와 .env를 복사·기록·ZIP에 넣지 않습니다.

`model_review.py`는 `gpt-6-luna`(`reasoning={"effort": "none"}`)로 실제 Responses API 요청을 보내고 SQL 출력과 실험 소스의 의미, 제약 실패 원인, 관찰 한계를 분석합니다. 호출마다 비용이 발생하며 새 응답을 받습니다. 키 미설정이나 API 실패를 저장된 응답으로 대체하지 않습니다. `verify.py`와 `check_portable.py`를 함께 돌리면 총 72회 호출합니다.

- SQL 실행 → 결과 출력 → 실제 API 분석 → 분석 출력 → 원본/인용 대조 → 학생의 동의·반박 기록 순서입니다.
- `outputs/{starter,answers}/mNN-model.json`: 실제 response_id, 모델명, 토큰 사용량, 입력·결과 해시, 분석, 인용값 대조. `students.html`과 `solutions.html`은 각 노트북 출력과 일치합니다.
- `value_matches`는 인용 문자열만 검사합니다. 해석의 타당성은 직접 SQL 근거를 읽어 판단하고 추가 조회와 확장 과제 결과를 제출해야 합니다.
- 모델에는 DB 도구가 없고 모델 출력은 SQL 실행 함수에 전달하지 않습니다. 사람이 검토·작성한 SQL만 실행합니다.
- API 실패: `missing_api_key`, `api_authentication`(401), `api_permission`(403), `api_model_access`(404), `api_rate_limit_or_quota`(429), `api_connection`(DNS/TLS/네트워크), `api_timeout`, `model_format`, `model_incomplete`. 비밀 없는 실패 종류만 보고합니다.

## 수업과 답

- 학생: 실행 가능한 관찰 SQL과 독립적인 `starter/experiments.py`를 제공합니다. 예측 → 관찰 → 직접 변경 → 모델 대조 순으로 진행하며 빈 함수 과제는 `starter/exercise_skeletons.py`입니다. 저장된 예제 실행은 학생의 과제 완료가 아닙니다.
- 학생: `starter/day1.ipynb` → `day2.ipynb` → `day3.ipynb`를 VS Code/Jupyter에서 엽니다. 커널은 `.venv/bin/python`을 선택합니다.
- 정답은 별도 `answers/day*.ipynb`, SQL은 `answers/m*.sql`, 트랜잭션 구현은 `answers/experiments.py`입니다.
- 웹의 [실행 해설](solutions.html)은 **실제로 실행한 노트북의 코드와 저장 출력**을 그대로 렌더링합니다.
- `outputs/mNN.json`과 읽기 SQL의 `outputs/mNN.csv`는 실행 결과입니다. `data/expected.json`은 같은 실행의 전체 기대값입니다. PID와 실행 시각은 재실행 때 달라집니다.
- 80분 권장 배분: 개념 10분 + 데이터 관찰 20분 + 직접 구현 30분 + SQL·모델 대조 10분 + 기록 10분. 휴식은 별도입니다.

## 다시 검증하기

```sh
.venv/bin/python verify.py
.venv/bin/python render_book.py
```

`verify.py`는 먼저 실습 DB를 초기화합니다. 학생·해설 노트북 6개를 실제 PostgreSQL과 OpenAI API(36회)에서 실행하고 CSV 결과와 증거 JSON을 저장합니다. 각 노트북 후 8개 테이블 전체 값의 해시가 동일한지 확인합니다. 마지막에는 이름 하나를 변경한 뒤 reset으로 전체 해시가 복원되는지 확인합니다. 작업한 SQL과 보고서는 먼저 다른 이름으로 저장하세요.

`generate_data.py`는 CSV를 같은 seed로 재생성합니다. `build_book.py`는 교재 원천 `curriculum.py`에서 학생/해설 노트북을 다시 만들며 **저장 출력을 지웁니다**. 저자가 원고를 수정할 때만 `build_book.py → verify.py → render_book.py → package.py` 순서로 실행합니다.

## 중간 복구

1. 잘못된 SQL 문장: transaction 블록 밖에서 예외를 처리하고, 직접 BEGIN을 썼다면 `ROLLBACK`합니다.
2. 데이터 값이 달라짐: `lab.py reset` 후 해당 미션만 재실행합니다. 전체 Python 커널 재시작이 필요하면 준비 셀부터 실행합니다.
3. 동시성 실험을 강제 중단함: `lab.py reset`으로 회차 9001 등의 임시 자료를 지웁니다. 잠금 때문에 reset이 실패하면 해당 커널을 종료하고 재시도합니다.
4. 컨테이너만 중지된 경우: Docker Desktop에서 **unit08-workshop-로 시작하며 .runtime.json의 ID와 일치하는 전용 컨테이너**만 다시 시작합니다. 임시 저장소 내용이 비어 있으므로 reset합니다.
5. 다른 컴퓨터로 옮기기: ZIP에는 .runtime.json이 없습니다. start → reset으로 새 전용 DB를 만듭니다.

## 데이터 탐색

```sh
.venv/bin/python -m streamlit run answers/explorer.py --server.address 127.0.0.1 --server.port 18581
```

18581이 사용 중이면 다른 비어 있는 포트를 고르세요. 실제 캡처는 `evidence/explorer.png`입니다. 월·상태 필터와 CSV 내려받기를 제공합니다. 읽기 전용 트랜잭션으로 조회합니다.

## 종료

```sh
.venv/bin/python lab.py stop
```

전용 컨테이너 ID와 표식이 일치하는 대상 하나만 제거합니다. tmpfs 데이터도 함께 사라집니다. CSV와 노트북은 남습니다. 기존 DB에 대한 DROP DATABASE나 docker compose down, volume prune을 실행할 필요가 없습니다.

## 범위와 한계

2026년 1월 1일~7월 11일 192회차, 240명, 공방 3곳, 수업 12개입니다. 7월 1일 00시를 기준으로 과거 완료/노쇼와 미래 확정 예약을 생성합니다. 회원 221~240은 의도적인 미예약 회원입니다. 모든 이름·메일은 합성이며 example.invalid는 발송 대상이 아닙니다. 취소는 전액 환불, 한 예약 한 좌석, 대기는 무결제라는 단순화가 있습니다.

PK/FK/CHECK는 행 제약을 검증하지만 환불 총액·최신 이벤트 일치·좌석 보존식은 자동 보장하지 않습니다. M08/M09/M18 감사 쿼리와 모든 쓰기 경로의 트랜잭션 규칙이 필요합니다. 마지막 좌석 예제는 좌석과 예약만 검증하며 결제 API, 이벤트 발행, 권한 분리까지 구현한 운영 서비스가 아닙니다. 재시도 예제는 같은 키 조회를 보여 주며 실제 서비스는 요청 본문 일치도 검사해야 합니다.

검증 환경은 macOS의 Docker Linux PostgreSQL입니다. Windows 네이티브 실행은 검증 대기입니다. 공용 서비스의 데이터는 읽거나 변경하지 않았고 컨테이너 ID·포트 목록만 전후 비교했습니다.

공식 참고: [PostgreSQL 16 잠금](https://www.postgresql.org/docs/16/explicit-locking.html), [트랜잭션 격리](https://www.postgresql.org/docs/16/transaction-iso.html), [psycopg 풀](https://www.psycopg.org/psycopg3/docs/advanced/pool.html).

## 선택 검증 도구

`check_portable.py`는 전체 ZIP을 임시 폴더에 풀고 **새 전용 PostgreSQL**을 시작해 학생·해설 노트북 6개와 실제 API 36회를 다시 실행한 뒤 그 컨테이너를 제거합니다. 작성 때 이 절차도 통과했습니다 (`evidence/portable-verification.json`).

`check_ui.py`는 실행 중인 18581 Streamlit을 Chromium에서 열어 월 필터·CSV 다운로드·모바일 별책을 확인합니다. 기본 수업에는 필요하지 않습니다. 실행하려면 별도로 `uv pip install --python .venv/bin/python playwright==1.65.3`과 `.venv/bin/python -m playwright install chromium`을 실행하세요. 검증한 전체 패키지 목록은 `requirements-lock.txt`에 있습니다.

`validate_book.py`는 로컬 HTML 링크, 저장된 노트북 코드·출력의 웹 일치, ZIP의 현재 파일·비밀 제외를 검증합니다. 책을 다시 묶을 때는 `package.py` 다음에 실행하세요.

## 실제 응답의 검토 결과

저자 실행의 36회 API 호출은 모두 응답을 받았습니다. 인용 계약 불일치는 4개 미션(해설 M15, 학생 M07·M14·M15)이며 경로 또는 JSON 문자열 표현 차이입니다. 해설 M07의 중복 위험 해석은 SQL·스키마 근거로 비판적으로 검토합니다. [모델 검토 노트](model-review-notes.md)를 읽고 실제 응답을 원본과 비교하세요. API 성공을 해석 정답으로 처리하지 않습니다.

`verify.py --audit-saved --key-file <경로>`는 이미 실행된 노트북·응답을 다시 감사하며 추가 API 호출은 없습니다. `saved_output_audit_only`를 기록하므로 새 실행과 구별됩니다. 최초 검증은 인용 계약 불일치에서 실패했으며 노트북 6개와 API 36회는 모두 완료됐습니다. 이후 감사기는 불일치를 별도 학습 결과로 보존합니다.
