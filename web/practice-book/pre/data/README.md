# 데이터 사전과 출처

모든 사람·기관·행사·문장·실패 기록은 수업용 합성 데이터입니다. 개인정보와 실제 예약은 없습니다.

| 파일 | 역할 | 주의 |
|---|---|---|
| lost-items.csv | 분실물 7행, 정상 3행/거절 4행 | ID 중복, 빈 이름, 정수 형식, 0 수량 |
| film-source.md | 영화제 원문 | 무료, 4월 10일 18시, 별관 2층 |
| film-notices.json | 공지 후보 3건 | F02는 키워드 통과지만 의미 반전 |
| 배포용-운영안내.md / 질문.csv | 사용자 제공 원본의 바이트 동일 사본 | provenance.json에서 SHA-256 확인 |
| room-rules.json | 위 원본을 구조화한 파생 규정 | ISO 날짜 포함 범위; 점검 구간은 [13:00,15:00) |
| golden.json | 질문 Q1~Q6 입력과 정답 | dev Q1/Q2/Q4, holdout Q3/Q5/Q6 |
| page-boundary-ko.pdf | 독립된 합성 공지 P-01, 한글 2쪽 | 원본에 없는 학교 연계 예외; 원본과 혼합 검색 금지 |
| page-boundary-source.md | PDF의 텍스트 원본과 쪽 구분 | 두 쪽 연결 시 조건과 120분을 함께 확인 |
| festival-requests.json | 공연/체험/추가 질문 분기 | T03 인원 누락 |
| podcast-episodes.json | A/B 스레드 분리 실험 | thread_id는 인증 수단이 아님 |
| failure-traces.json | 의도적으로 만든 세 가지 실패 기록 | LangSmith에서 수집한 실행 trace가 아님 |

`golden.json`의 `start_minute`는 자정부터 지난 분입니다. 13:00=780, 15:00=900입니다. `expected: null`은 요금 규정이 없어 답변을 보류한다는 뜻이며 예약 불가(false)와 다릅니다.

PDF는 Arial Unicode 한글 글꼴을 내장했습니다. 배포본 PDF를 읽는 데 글꼴 설치는 필요 없습니다. 재생성 시에는 `KOREAN_FONT`에 한글 지원 TTF 경로를 지정합니다. 이 글꼴 파일 자체는 교재에 포함하지 않습니다.
