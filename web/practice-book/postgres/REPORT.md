# Unit08 PostgreSQL 별책 제작·검증 보고

소유 경로: `web/practice-book/postgres/`. 기존 본문·다른 작업자 폴더·공용 설정은 수정하지 않았습니다.

## 제공물

- `index.html`: 초보자 시작, 설치, 18개 독립 미션, 복구, 다운로드, 실측 증거.
- 3일 × 8시간: 미션 18개 × 80분. 조회부터 JOIN, 집계, 이력, 순수납액, 출석, 제약, 트랜잭션, 동시 마지막 좌석, 재시도, 비동기 풀, 운영 인수인계까지.
- 8개 CSV: 공방 3, 회원 240, 수업 12, 회차 192, 예약 1976, 사건 3700, 결제/환불 2207, 출석 1313. 기간 2026-01-01~07-11. 고정 seed 8012026, example.invalid 합성 메일만 사용.
- `dictionary.html`, `schema.sql`, `generate_data.py`, `data/manifest.json`: 열별 의미·키·NULL·제약과 재현 해시.
- `starter/day1~3.ipynb`, 미션별 SQL, `starter/experiments.py`: 실행 가능한 학생 관찰 예제와 확장 작업 공간. 빈 함수 과제는 starter/exercise_skeletons.py로 보존.
- `starter/`와 `answers/day1~3.ipynb`: 실제 PostgreSQL + OpenAI 실행 후 저장. `students.html`과 `solutions.html`은 각각 소스·출력을 그대로 렌더링.
- `lab.py`: 고유 표식 컨테이너, localhost 임의 포트, tmpfs, 전용 DB 검증, 시작/초기화/상태/종료.
- `answers/explorer.py`: 실제 DB 읽기 전용 조회, 월·상태 필터, CSV 다운로드. 실제 화면 `evidence/explorer.png`.
- `postgres-workshop.zip`, `data.zip`, `outputs.zip`: 비밀번호와 가상환경 제외. `README.md` 재실행·복구·종료 안내.

## 실제 실행 결과

- PostgreSQL 16.16, Python 3.12.15, psycopg 3.3.10, psycopg-pool 3.3.4. 별도 전용 컨테이너의 127.0.0.1 임의 포트를 사용했습니다.
- 학생·해설 노트북 6개 / 코드 셀 242개 / 노트북 오류 0 / 실제 OpenAI 호출 36회. 각 노트북 후 8개 표 전체 값 해시가 기준과 동일했습니다.
- CSV 생성 재실행 해시 동일. SQL 결과를 CSV에서 독립 계산한 상태 건수·공방 순수납액과 비교했습니다. 순수납액 총합 68,975,000원.
- 서로 다른 두 PostgreSQL 연결 PID를 만들고 `pg_blocking_pids`로 B가 A의 좌석 행 잠금을 실제 기다리는 것을 확인했습니다. 최종 결과 committed 1 / sold_out 1 / 좌석 0 / 예약 1.
- 좌석 차감 후 결제 CHECK 실패는 SQLSTATE 23514이며 좌석 복원·결제행 0을 확인했습니다.
- 중복 request_key 실패 후 좌석 원복, 같은 예약 번호 조회, READ COMMITTED의 미확정 변경 비노출과 commit 후 노출을 확인했습니다.
- AsyncConnectionPool 2개 물리 연결에서 작업 12개 실행, 오류 뒤 SELECT 42 성공, pool_closed=true.
- 일부 값을 고의 변경한 뒤 reset: 8개 표 전체 해시 복원.
- Streamlit 초기 1976건, 6월 필터 312건, 실제 클릭해 받은 CSV 312행. 390px 웹 별책 가로 넘침 없음.
- 모든 로컬 HTML 링크, 노트북 코드/출력과 해설 HTML 일치, ZIP 내부 현재 파일과 비밀 제외를 검증합니다 (`evidence/book-validation.json`).

## 근거 파일

`evidence/verification.json`, `evidence/ui-verification.json`, `evidence/book-validation.json`, `evidence/query-plan.txt`, `evidence/shared-before.json`, `evidence/shared-after.json`, `evidence/resource-cleanup.json`, `outputs/m01~m18.json`.

## 한계와 운영 경계

이것은 합성 실습 장부입니다. 취소 전액 환불·한 예약 한 좌석·대기 무결제를 단순화했습니다. 모든 쓰기 경로가 좌석 트랜잭션 규칙을 따라야 하며 직접 INSERT까지 DB가 자동 막는 설계는 아닙니다. 실제 결제 API, event outbox, 최소 권한 계정, 재시도 본문 일치, 대규모 부하·장애 복구는 후속 구현 범위입니다. Windows 네이티브 실행은 검증 대기입니다. 공용 컨테이너는 ID·포트 목록만 비교했고 운영 데이터와 볼륨에 접근하지 않았습니다.

실행용 DB 컨테이너와 Streamlit 프로세스는 검증 후 종료합니다. 다시 실행하려면 README의 start → reset을 사용합니다. 공용 서비스 보호 증거는 resource-cleanup.json입니다.

## 배포 파일 재실행과 자원 정리 추가 증거

전체 ZIP을 실제로 임시 폴더에 풀고 두 번째 전용 PostgreSQL에서 학생·해설 6개와 실제 API 36회를 전부 다시 실행해 완료했습니다 (`evidence/portable-verification.json`). `.runtime.json`의 컨테이너 표식을 일부러 다르게 준 경우 접속 가드가 거부했고, 실제 데이터 경로는 tmpfs이며 Docker volume mount는 0개였습니다 (`evidence/isolation.json`). 검증용 두 컨테이너와 Streamlit을 종료했고 원래 실행 중이던 공용 컨테이너 6개의 ID·이미지·포트가 동일합니다 (`evidence/resource-cleanup.json`).

## API 키 필수 정정과 모델 대조

모든 M01~M18 학생·해설에 실제 OpenAI 분석을 추가했습니다. 모델에는 실행 결과와 검토한 실험 소스만 보내며 DB 도구를 제공하지 않습니다. 모델 생성 SQL은 실행하지 않습니다. API 키는 공식 프로젝트 .env에서 OPENAI_API_KEY의 단일 값만 프로세스에 읽었고 출력·복사·기록·번들에 넣지 않았습니다. 학생은 숨김 입력을 사용합니다.

초기 실 실행에서 6개 노트북의 DB·API는 모두 완료했지만 최종 검증기가 모델 인용 불일치를 발견해 실패했습니다. 실패 종류는 model_evidence_mismatch이며 API 인증·통신 실패는 없었습니다. 불일치를 지우지 않고 경로/JSON 문자열 표현 문제로 분류한 뒤 검증기를 불일치 보고 방식으로 수정했습니다. 추가 과금 없이 이미 실행된 출력의 감사(--audit-saved)를 수행했으므로 verification.json의 saved_output_audit_only는 true입니다. ZIP 재실행은 수정된 검증기로 새 DB와 새 API 요청을 수행합니다.

저자 결과의 인용 불일치는 해설 M15, 학생 M07·M14·M15 총 4개 미션입니다. 해설 M07은 인용값이 맞아도 정상 JOIN에 대한 설명이 근거 부족하므로 스키마·독립 CSV 검산으로 반박합니다. model-review-notes.md를 함께 읽으세요. 기계적 일치 검사와 학생의 의미 검토는 구별되며 직접 판단·확장 과제는 여전히 학생이 작성해야 합니다.

실제 응답 ID·토큰·입력/결과 해시: outputs/{answers,starter}/mNN-model.json. 모든 실행 출력과 HTML은 동기화했습니다. M13 정상 대조와 M15 불일치 화면을 학생·해설 각각 캡처했고 390px 모바일 가로 넘침과 실제 Streamlit 필터/CSV 내려받기도 확인했습니다. 키 단일 로드·키 누락·거짓 근거·문자열 표현 경계의 오프라인 테스트 4개는 API 실 실행 증거와 별도로 기록했습니다.

portable-source-manifest.json은 실제 재실행한 ZIP 해시와 실행 소스 해시를 기록합니다. 최종 ZIP은 최신 문서·검증·화면을 덧붙이므로 실행 소스 해시 일치로 같은 구현임을 확인합니다. Windows 네이티브와 학생의 의미 판단은 검증 대기입니다.

36개 응답의 주장·사유를 추가 검토해 M01 과잉 보장, M02 정렬 표현, M03 경계 검증 범위, M06 no_show 누락, M07 JOIN 근거 부족, M08 함수명, M10 분모, M11 rollback 사유, M18 순액 0 해석을 교사 검토 노트에 정정했습니다. M06·M10·M18은 추가 실제 DB 조회로 각각 no_show 122, 전체 예약 1976 대 출석 1313, 취소 charge/refund 각 411행을 확인했습니다. 모델 출력 자체는 실제 증거로 보존합니다.

최종 ZIP 이식 실행 완료: 새 전용 DB, 노트북 6개, 242셀, 실제 API 36회, 인용 계약 불일치 5개 미션을 기록했습니다. 작성 실행과 합쳐 API 72회이며 각 실행은 고유 응답 ID를 갖습니다. 이식 실행의 원본 결과는 evidence/portable-outputs에 보존했습니다.

## 2026-12-14 기본 모델 전환 (`gpt-6-luna`)

구형 모델 API 종료(2027-01-14)에 대비해 `model_review.py`의 모델을 `gpt-4.1-mini`에서 `gpt-6-luna`로 바꾸고 Responses API 호출에 `reasoning={"effort": "none"}`을 추가했습니다. 전환 후 `review_result`를 실제 API로 한 번 호출해 `gpt-6-luna` 응답, strict JSON 스키마 통과, 추론 토큰 0을 확인했습니다. 이 스모크 결과는 outputs에 넣지 않았습니다.

위 검증 기록과 outputs/·evidence/의 mNN-model.json, model-audit.json, verification.json, portable-verification.json, model-review-notes, 노트북 저장 출력, HTML은 모두 전환 전 `gpt-4.1-mini` 실행 기록이며 새 모델로 다시 실행하지 않았습니다. source-sha256.json과 portable-source-manifest.json의 `model_review.py`·`README.md`·`REPORT.md` 해시와 ZIP 해시도 전환 전 값입니다. `gpt-6-luna`로 72회 전체 재실행(verify.py, check_portable.py)과 교사 검토 노트 갱신은 검증 대기입니다. ZIP은 바뀐 소스로 다시 만들었습니다.
