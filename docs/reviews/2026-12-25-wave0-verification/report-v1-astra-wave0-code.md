# V1 · Wave 0 코드·실행·수치 재검증과 Wave 2 착수 판정

|항목|판정|한 줄 근거|
|---|---|---|
|0-2|해결|05-05 학생 [9,12]에서 `{summary}`에 `summary=state["summary"]`를 전달하며 나머지 세 인자도 일치한다.|
|0-3|해결|04-01 W267–284와 N/S[10], J142, H154–170 모두 `check_spring: bool = True`를 받는다.|
|0-4|부분 해결|지정된 웹 수치가 바로잡혔으나 02-03 SVG의 총 193, 06-01 SVG의 334 등 현재 출력과 다른 수치가 남았다.|
|0-5|해결|05-05 N[23,33], S[23,31], W633·943, J185·278에서 극단적 요약은 2자, 별도 홍보 문구는 55자다. 초안 길이 설명은 별도 결함이다.|
|0-6|부분 해결|04-09 N[52]의 “회차마다 점수가 오르며”와 40→60→60이 충돌한다. 세 번 불합격한 이유를 W782에서 다뤘다.|
|0-7|부분 해결|13-05 N·W 오류 잔재 0건, 정상 종료 흐름 타당. API 파일이 49줄 늘어 15 UI-09의 집계 출력·해설이 새로 틀렸다.|
|0-10|해결|07-00 N[48,49] 30·25줄, 전체 22개 코드 셀 실행 번호 연속, 최장 85자, assert 0건이다.|
|0-14|부분 해결|02-03 W70–88과 N/S[1]은 예시 키를 걸러내고 웹은 401 복구까지 안내한다. J71은 “설정 여부만 확인”하며 판별식은 덱에 없다.|
|2-1|미해결|MP 6편 모두 S[4,6,8]의 3단계에서 끝난다. MP-11은 TODO 4개지만 조립 단계가 없다.|
|2-2|미해결|09-07 S[24], 10-04 S[12], 12-05b S[20] 등 마지막 정규 절에도 구체 호출식·수치가 주어진다.|
|2-3|부분 해결|02-08 S[9], 06-10 S[35] 등 기존 미완성 가드는 있다. 07-00 S[37]은 미구현 함수를 그대로 호출한다.|
|2-4|미해결|05-07 N[24–40] 도구 그래프와 S[45]의 `hitl_graph.get_state_history` 의존이 남았다.|
|2-5|미해결|06-04 S[11,13]의 `return {}, {}`, `return {}, []`, `return ""`부터 구현한다.|
|2-6|미해결|11-01 N[13,14], W317–381에서 부분 고유 인덱스와 롤백 검산까지 진행한다.|
|2-7|미해결|12-01 S[3]에서 “dict, list, tuple이면 각 원소에 … 재귀 적용”을 한 번에 요구한다.|
|2-8|부분 해결|10-01 N[13,17]에 2경로와 새 스레드 관찰은 분리돼 있으나 [16]에서 공유 경로·지침·체크포인터·스토어를 동시에 추가한다.|
|2-9|미해결|06-10 W278·766의 반례·경계값 점검이 본 실험에 그대로 묶여 있다.|
|2-10|미해결|02-03 W489–594의 예외 5종과 `__mro__`가 본 과정에 있고 W55와 N[0]의 시작 번호도 다르다.|
|2-11|미해결|04-05 W30, 15-11 W407의 참조가 그대로이고 04-08 W159–160에서 파싱 실패 분기가 빠졌다.|
|2-12|미해결|13-04b W81–83은 터미널 대안, 13-05 W421–426은 의존성 작성부터 요구, 14-07 S[18]은 이미 작성된 테스트 실행이다.|
|2-13|미해결|06-01 W30·100·123은 발급 절차 없이 로컬 수집을 “무료 한도 초과”로만 표시한다.|

**요약**　`7d3f9a5e` → `8a7c42a8`의 현재 파일 기준으로 Wave 0은 해결 4건·부분 해결 4건이다. **Wave 2 신규 착수 근거는 확인되지 않았다.** 현재 상태는 부분 해결 2건·미해결 11건이다. 2-3과 2-8의 부분 충족은 이전부터 있던 예시·가드·셀 분리다. 02-03 인증과 07-00 마지막 셀을 고쳐도 해당 난이도 과제는 남아 있다.

N은 완성본, S는 학생본, W는 교재 HTML, J는 슬라이드 JSON, H는 렌더된 슬라이드 HTML이다. **[숫자]는 마크다운 포함 0부터 센 노트북 셀 인덱스**이며 W·J·H 뒤의 숫자는 파일 줄 번호다. 강의별 실제 경로는 끝의 색인에 있다. ‘—’는 해당 실측값을 싣지 않은 경우다. 독립된 연출 예시와 동일 실행으로 표시한 숫자를 구분했다.

## 0-4 · 원 지적 위치와 현재 저장 출력 대조

왼쪽의 ‘구’는 핸드오프 §3과 `docs/reviews/2026-12-25-style-difficulty-audit/report-w2-opus-code-style.md` d-1의 이전 웹 줄 번호다. 04-11, 06-08, 06-10 일부는 핸드오프에서 추가한 지점이다.

|강의·구 위치|현재 N 저장 출력|현재 W 본문·출력 해설·도식|현재 J / H|일치 여부|
|---|---|---|---|---|
|04-06 구214|[7] 5,900→2,130ms, 63.9% 단축. [13] 종합 2,743ms|215·386–387 동일|J64·70·114·201 / H77·150·259 동일|일치|
|04-08 구469|[28] 673·686·814·702자, 3,580.5·3,769.1·4,157.0·3,860.7ms|469의 673~814자, 3.6~4.2초. 585의 합 15,367.3ms|—|일치, 초 단위 반올림|
|04-08 구485|[30] 입력 4,627 / 출력 4,590, 전체 18,765.9ms 중 합성 9,360.2ms|485의 4,627 / 4,590, 18.8초 중 9.4초. 651에 정확한 ms|—|일치|
|04-08 구689·표|[38] 2명 14,960.0ms·3,149+2,825=5,974, 4명 17,172.3ms·4,352+4,156=8,508|686–691·708–715의 15.0→17.2초, 5,974→8,508(+42.4%)|J195–205 / H272·276 동일|일치|
|04-09 구283·285|[7,15] 44자, 35점 false|192·281–299의 44자·35점, 65는 하드 규칙 위반 상한|J110–112 / H154–163의 35점 false|일치, 누락 목록은 덱에서 축약|
|04-09 구483|[32,34,36] 102자·45 FAIL → 145자·96 PASS|457–469·478–487·502–505·552–568 동일|J132·136 / H199–202의 45→96, 145자|일치|
|04-09 구506|[38] 모호한 피드백 96, True, []|525–527의 96 PASS|—|일치|
|04-09 구527|[40] 구체적 피드백 96, True, []|546–548의 96 대 96|—|일치|
|04-11 구956|[18] 백엔드 ① Step 3, 35자 유실 테스트, SPRING·25,000원·볼링장 누락, 3단계|956 동일|J210 / H278 동일|일치. [8,14]는 다른 시연|
|05-02 구600|[31] “요약 글자 수 … 61 자”|601의 61자|—. J139·183 / H187·261의 63자·17어절은 정제 원문|일치|
|05-05 구167|[23,28] 상한 2자·최대 2회, 131→11자|167·253–288, 633·674 동일|J185·195 / H288–292 동일|일치|
|05-05 구683|[23] 112≤160, 55≤80, 11>2로 2/2회 종료|681–683·709–723 동일. 세 경로 SVG 84·131도 일치|J193–199 / H288–297 동일|일치|
|05-05 구779|[26] 130→59자, 50자 초과·55자 이상 감축 요청|734–741·771–779 동일|J42·136–137 / H59·194–198 동일|일치|
|05-05 구807|[28] 112자 1건, 127→55·131→11 각 2건|796–807 동일. 상태 추적기 172–231, 242–288도 동일|J193–197 / H288–292 동일|일치, 별도 구조 그림은 아래 참조|
|05-05 구839|[30] 상한 50자, 110→30자, 2회|832–839 동일|—|일치|
|06-01 구441|[13,23,27] 276+39=315, 루트 1,283.3ms·LLM 1,280.8ms|442·621·678–686 동일. W309 SVG는 277+57=334·1,426ms|J78·168 / H84·203은 315, J88 / H103은 같은 SVG|본문 일치, 공용 도식 수치 다름|
|06-08 구84|[29] k=2→5, keyword .875→1, cite .812→.938, MRR 1 유지, 907→1,836(+929), 1.561→1.855초|84·109–123 동일. controlled-experiment SVG 88·109도 907→1,836|J135–164 / H178–182 동일|일치. Δ.125는 반올림 전 값 기준|
|06-08 구723|[31] k=4 Q02 [1], Q03 p3@1·p2@4, 인용 [2]·[3]|701–713·723 동일|—. J119·164는 k=2→5 Q04 회귀|일치|
|06-09 구516|[19] Q03·04 인용 .50→.50, Q06 세 칸 개선, tok_delta 1,040~1,293|506–517 동일|J87–89 / H100은 평균 .969, 1.546초·1,918만 표기|해당 지점 일치, 후보 A 그림은 별도 차이|
|06-10 구365|[11] .875→.969, 회귀 없음, 1.482초·1,911.4, PROVISIONAL_SHIP|359–365 동일|J134–136 / H175는 Dev 조건부 통과·VETO 0건|일치|
|06-10 구791|[33] 실험명 끝 c1736015, 데이터셋 683a5e48-…|784–791 동일, 점수는 다음 단계|—. J146 / H175는 [37]의 Holdout 4/4·1.433초·1,809.5|일치|
|06-10 구991|[43] 출처 5건, [1,2,3], 보류 False, 1.247초·1,885|983·992 동일|—|일치|

### 재실행 5편의 나머지 해설 수치

저장된 숫자와 해설·시각 자료의 대응을 추가로 확인했다. 장표 순번·타이머·강의 시간·레이아웃 좌표는 실험값에서 제외했다.

|강의와 N|W 대조|J / H 대조|판정|
|---|---|---|---|
|02-03 [1,3,5,7] 키 True, 첫 답변 2문장, 비교 240→128토큰·3문장|78·108–114·147–185 동일|J69–71·100–120 / H97·125–163에서 2문장 및 약 47% 절감(112/240)|일치|
|02-03 [9,11,13,15,17] completed, None, message/assistant, True. 입력 40+20=60 대 API 70, 로컬 출력 124 대 128, API 합 198|244·270–288·306–343·369–376·400–428 일치|J90·144–145 / H198–202의 60·70·+10·198 일치. **W41, J78 / H113의 공용 SVG는 71+122=193, +11**|SVG 불일치|
|02-03 [19,23,25,27] 변환 7행, 정상 1문장, 404, 기본 read 600초·connect 5초, 상속 True|489·566–604 일치. 30초는 운영 설정|J153·204–225 / H249–269의 7항목·404·600.0초·True. connect 값 생략|값 일치|
|02-03 [29,31,34] 52+56=108, 여행 in 56 / out 98·2문장|648–651·714–716 동일|J272는 훈련 지시만 제공|일치|
|04-09 [44,46] 17자·10 FAIL→143자·94 PASS, 2회|628–658 동일|J136 / H203의 2회차 94 PASS|일치|
|04-09 [52] 25·125·124자, 40→60→60, 모두 False|775–782 동일. W770의 예상은 “회차마다 점수가 오르며”|해당 뉴스레터 점수 없음|출력 해설 일치, 예상 불일치|
|05-05 [5] langgraph 1.2.25, limit 8 예외|140–145 동일|J110 / H149–152 동일|실측 일치. 기본값은 아래 참조|
|05-05 [9,23,26,28,30] 요청 100~132자, 초안 112·127·131·130·110자|367–372 일치. **32–33의 100~107자와 98자 사례**, W525 그림의 98→36은 현재 시연과 다름|J161 / H251도 98→36 도식. J53 / H77 도식은 retry_count로 46→28→19의 별도 사례|도입 수치 잔존. 연출과 실측 구분 필요|
|05-05 [33,34] 홍보 기준 55자·3회, 111→43자, 해시태그 포함 2회 done|896·939–944·971·984–985 동일|J278 / H404 기준 55자|일치|
|07-00 [10,12,14,19,23,28,35,37] 카운터 1·2·3, 매번 crm 3개 대 서로 다른 3개, 2+3=5, 2번 재시도 후 3번째 성공, 장부 500000, 허용값 3개·키 1개|대응 강의 없음. N[11,18,22,26,33,36] 설명·입력과 일치|—|일치|
|07-00 [42,44,46,49] 0.2초×3, 순차 0.60초·동시 0.20초, 실행 중 True, R-301 대여·사용·반납, 한도 2·3회 호출 [True, True, False]|N[41,43,45,47,49]와 S[48,49]의 예상대로다. [5,7,30,32] 입퇴장·신원·동결도 확인|—|일치|
|13-05 [2,3,6,8] 스키마 care_u13_05·스레드 2건, 예시 금액 68,000원, 200/401/403·티켓/스레드 +0|115·163–176·204–209 동일|J77·89–96 / H106·150·168–176 동일. 발표자 노트에서 ID 한 자리 누락|값 일치, 경로 오기|
|13-05 [10–12,14,15] 스트림 200, 가로채기 403·보존 True, 본인 승인 200, 404/403/403, 무단 interrupt False|237·265–268·287·318–320·345–348 동일|J105·119 / H215·261–263에 403·True와 404/403/403|일치|
|13-05 [17,19] ORD-2026-1001 티켓 1건(id 3), 미등록 0건, chloe→bob 403|382–384·405 동일|J133·136 / H305–311에 1·3·0|일치|

04-09 W50–64의 60→95·60→60→60은 “교육용 모사 (API 호출 없음)”이라고 명시했다. 65점 상한, 85점 합격선, N[36]·W495의 “예: 65점 → 90점 이상”과 J78의 62점 퀴즈도 실제 점수와 구분했다. 05-05 W204의 “52자 이상 줄이세요”는 초과분 47자에 5자를 보탠 감축 요청이다. 홍보 문구 최대 길이와 관계가 없다.

## 항목별 상세 근거

### Wave 0

- **0-2**　05-05 N/S[9]의 짧게 고치는 프롬프트에 `feedback, max_chars, char_count, summary` 네 변수가 있다. 두 [12] 모두 같은 이름으로 상태를 읽는다. [11]에서 만든 요약을 [14]가 검사해 길이·피드백·다음 동작을 기록한다. S[12] TODO 2에 N의 `llm.invoke(msgs).content.strip()`과 `attempts + 1`을 적용하고 [14] TODO 3에서 길이 통과를 우선, 다음으로 시도 상한을 검사하면 [15]가 `next_action`을 돌려준다. [17]의 임시 직행을 조건부 간선과 재검사 간선으로 대체하면 rewrite만 [12]로 돌아가며 나머지 두 결과는 END로 간다. [3,5]의 TODO 1은 별도 무한 반복 시연이다. 모델 응답 자체의 길이는 보장하지 않는다.
- **0-3**　04-01 N/S[10]과 W267–284, J142 / H154–170에서 공통으로 `(raw_request: str, temperature: float = 0.5, check_spring: bool = True)`를 사용한다. 호출은 양쪽 [11,26,27]과 W292·618·649의 `RAW_REQUEST, temperature=0.5`, `STRESS_REQUEST`, `MY_REQUEST, temperature=0.4, check_spring=False` 세 가지다. 마지막은 검사 결과를 None으로 둔다. 덱에는 실행 호출 없이 정의와 TODO 문구(J277 / H344)만 있다.
- **0-4**　위 두 표 참조. 02-03 `web/assets/images/anim-u02-responses-api-flow.svg:133–135,153`은 “03강 셀 7 실측”으로 명시해 현재 출력과 충돌한다. 06-01 `anim-u06-trace-span-waterfall.svg:66,99`는 01~02강 공용 그림으로 다른 실행의 334를 표시한다. 06-09 `anim-u06-ship-hold-veto-gate.svg:41–44`는 “후보 A (cand_ship)”에 .96·1.70초·1,920을 표시한다(W46, J54 / H77). N[32,34]·W772–778·J87–89 / H100은 .969·1.546초·1,918이다. 예시인지 현재 실행인지 표시하고 동일 실험이면 원본 SVG도 고친다.
- **0-5**　독서 요약 상한은 시나리오별 160/80/2자, 자유 실험 50자다. 극단 사례 N/S[20,23]의 `max_chars=2`, `max_attempts=2`와 `web/assets/images/mermaid-u05-05-three-exit-paths.svg:84,131`의 “2자: 상한(2/2, 11자)”가 맞는다. 홍보 문구 S[31]은 “55자 이하”, N[33]은 `len(txt) > 55`일 때 위반이다. N[31]은 숫자를 생략했다. 별도 `recursion_limit=12`는 실행 스텝 제한이다.
- **0-6**　04-09 N[50–53]에서 뉴스레터는 세 번 실패했다. 마지막 60점은 둘째와 같다. [53]과 W782에는 상한 종료 후 `passed` 확인 안내가 생겼다. [51]은 점수·길이만 출력하므로 실제 감점 원인은 미확인이다. [52]와 W770을 “첫 회보다 오르고 2·3회는 60점으로 같아 상한에서 종료”로 정리하면 된다.
- **0-7**　13-05 N의 코드 12개 전체에서 stderr·error 출력이 없고 N 원문과 W 모두 `Event loop is closed`, `Traceback`, stderr 및 사용자 홈·임시 디렉터리 등 로컬 절대 경로가 검색되지 않았다. W265–268에는 403과 보존 True만 나온다. 아래 앱 검토에서 Unit 15 수치 회귀를 확인했다.
- **0-10**　07-00 N/S는 총 50개 중 코드 22개이며 코드 위치가 동일하다. 완성본 실행 번호 1~22에 누락·중복이 없다. [3,17,21,26,40,48]은 정의 셀이라 출력이 없고 **나머지 16개**는 출력이 저장돼 있다. [48]은 30줄/57자, [49]는 25줄/65자다. 전체 완성본 최대 30줄/85자, 학생본 12줄/88자, 양쪽 assert 0건이다. 학생본에는 실행 번호나 저장 출력이 없다. 웹·덱에 00 전용 파일은 없다.
- **0-14**　`.env.example:10`의 `sk-proj-replace-with-your-openai-api-key`는 N/S[1]과 W70–73의 `bool(api_key) and "replace-with" not in api_key.lower()`에서 False다. 공백도 strip 후 False다. W83–88에 401, 키 교체, 커널 재시작, 재확인이 있다. 이는 판별 결과를 표시하는 코드이며 False여도 [1]의 `OpenAI()`와 [3] 첫 요청을 자동으로 막지는 않는다. 형식만 다른 잘못된 키는 True가 될 수 있다. J39·71 / H59·97은 “설정 여부만 확인”하고 바로 첫 호출을 다룬다. 덱에도 False일 때 다음 호출을 보류하라는 기준을 적는다.

### 0-7 · 앱과 후속 강의

- `apps/unit-09/care_agent_api.py:210–220,250–259,725–729,787–789,995–1001,1213–1247`에서 앱마다 채팅 모델·임베딩을 보관하고 동일한 임베딩을 적재와 검색에 재사용한다. 지역 인스턴스는 별도 finally로 닫는다. 앱 종료 시 이벤트 루프가 살아 있을 때 `root_async_client`와 임베딩의 `async_client._client`를 닫고 미완료 store 작업을 취소한 뒤 기다린다. 이후 바깥 DB 컨텍스트가 종료된다. 설치본 `.venv/lib/python3.12/site-packages/langchain_openai/chat_models/base.py:1592–1604`, `embeddings/base.py:449–455`의 객체 구성과 맞는다. 앱마다 비동기 클라이언트를 다시 만드는 정상 흐름은 타당하다.
- 13-03 W250–261, 13-04 N[12]·W123·186·210, 13-05 N[8,10–12]는 `with TestClient(care_api.app)`의 진입·종료에 맞는다. 14-02 W99의 `care_agent_api:app` 계약도 유지됐다. 14-07 N[8,9,11]·W198–201·231·272는 lifespan 뒤에 `not task.done()`을 확인한다. 15 UI-08 N[4]·W148–169는 내부에서 먼저 취소하고 대기한다. 앱 쪽도 done 여부를 봐서 정상 종료된 작업을 다시 취소하지 않는다.
- 예외 경로에는 한계가 있다. 앱 1233–1247의 정리 동작이 한 finally에 순서대로 있어 첫 close가 예외를 내면 후속 정리가 건너뛰어진다. `_task`, `_client`는 비공개 속성이다. 정리 동작을 각자 보장하고 종료 실패·재진입은 별도 실행 검증 대상에 둔다. **실제 이벤트 루프·DB·모델 종료는 재현하지 않았다.**

### Wave 2

**2-1 · 미해결.** 아래 경로는 `notebooks-student/` 기준이다. 여섯 편 모두 기존 3단계 다음에 별도의 조립 과제가 없다. 현재 단계를 워밍업으로 두고 직전 강의에서 배운 두 부품을 학생이 연결해 한 결과물을 내는 과제를 덧붙이는 쪽이 맞다.

|학생본|셀과 학생 동작|단계 / 번호 TODO|
|---|---|---|
|`unit-03/mp05_hr_policy_hybrid_rag_citation_chatbot.ipynb`|[4,6,8] “k=1” 검색, 본문·질문 삽입, 출처 제목|3 / 3|
|`unit-05/mp08_self_verifying_legal_policy_graph_advisor.ipynb`|[4,6,8] choose 조건, 분기 함수 자리, “준비물” 입력|3 / 3|
|`unit-06/mp09_rag_audit_ragas_and_ship_hold_report.ipynb`|[4,6,8] 제목 비교, lost 분기, 비었을 때 SHIP|3 / 3|
|`unit-09/mp11_mcp_multi_agent_research_team.ipynb`|[4,6,8] list_tools, 도구명·“부산” 채우기, schedule 조회|3 / 4|
|`unit-13/mp13_sales_text2sql_and_fastapi_sse_console.ipynb`|[4,6,8] “student-1”, 요청 인자, token 골라 붙이기|3 / 3|
|`unit-12/mp14_csv_eda_deep_agent_and_ci_deploy_gate.ipynb`|[4,6,8] “2와 3” 합의 str, 프롬프트, expected 비교|3 / 3|

- **2-2 · 미해결.** Unit 05~14의 앞·중간·마지막 정규 학생본 표본과 Unit 15 UI 과제를 보았다. 05-13 S[14]는 “InMemorySaver 체크포인터로 … 저장하고 복원”처럼 방향 위주인 사례다. 반면 09-07 S[24]는 `create_supervisor(..., prompt=...).compile()`, 10-04 S[12]는 `HumanMessage(prompt)`와 `.invoke(...)`, 12-05b S[20]은 `round(ho_b - ho_s, 4) < 0.20`까지 지정한다. 15 UI-09 S[34]는 “아래 두 감사 함수 본문을 완성”하라고 한다. 뒷부분일수록 점차 힌트를 줄이는 공통 설계는 확인되지 않았다. 마지막 절은 입력·결과를 남기고 정확한 식을 별도 힌트로 내린다.
- **2-3 · 부분 해결.** 02-08 S[7]의 `send_turn`은 N[7]의 요청·상태 확인·이력 추가를 두 줄 지시로 대체했다. S[9]에 `if usage_t1 is None` 가드는 있다. 03-13b S[23,34,36]은 RRF 누적, `return []`, 세 지표의 `0.0` 초기값이 남고 [26]에는 “BM25 결과가 비어 있습니다” 안내가 있다. 06-10 S[35]는 “TODO 5 미완성” 기본 표를 제공하지만 N[35]의 다인자 `build_final_release_summary_table` 호출을 직접 복원해야 한다. 07-00 S[10] TODO 3은 호출과 예외 처리만 있고 “핵심 로직 구현”으로 끝난다. S[35,37] TODO 4의 `NotImplementedError`는 직접 호출에서 잡히지 않는다. S[3,5]의 borrow도 같은 위험이 있다. 큰 빈칸을 작게 나누고 미완성 시 중단되는 곳에 안내를 붙인다. 이번 07-00 수정은 [47–49]에 집중됐고 06-10 학생본 수정은 [6] 표현 변경이다.
- **2-4 · 미해결.** 05-07 N[24,26,30,38,40]의 `@tool → bind_tools → ToolNode → ToolMessage`와 [45,47,51] 이력·재실행·반려가 이어진다. S[45] TODO 5가 `hitl_graph` 이력을 직접 요구한다. W560 “선택 데모”는 Streamlit 공지 실습이고 W653–663·770의 도구 결재를 선택화하지 않는다. §7 기본안인 07-01 재방문 예고와 선택 표시도 보이지 않는다. 공지 예제로 이력을 끝내거나 후속 의존까지 함께 분리한다.
- **2-5 · 미해결.** 06-04 S[11,13]은 7개 필드 직렬화, `plan_dataset_sync`의 중복·잉여 구분과 해시까지 빈 반환값이다. [15]의 동기화 함수가 이 결과를 소비하고 [17]도 기존·신규 등록을 요구한다. 직렬화와 호출 골격을 제공하고 누락·중복 사례 각각 하나씩을 설명하게 한다.
- **2-6 · 미해결.** 11-01 N[9] FK·CHECK 관찰 후 [11]에는 SELECT와 반환 타입 예시가 이미 있다. 독립적인 조회 연습 전 [13–14]에서 인덱스 원문과 중복 삽입·롤백까지 다루고 S[14] TODO 4도 두 번째 INSERT다. W317–381 “자동 롤백 후 … 0 건”에 11-05 연결이 없다. 제약 위반 관찰 뒤 롤백 해석을 후속 절로 넘긴다.
- **2-7 · 미해결.** 12-01 S[3]은 문자열 마스킹만 완성된 상태다. 사전 컴프리헨션을 힌트로 보여 주고 list·tuple까지 구현시킨 뒤 [4]에서 확인한다. 단일 컨테이너부터 중첩 자료까지 단계별로 보여 주고 한 분기만 비운다.
- **2-8 · 부분 해결.** 10-01 N[8]은 디스크 경로와 `response_format`, [13]은 상태+작업 디스크 2경로, [16]은 `/memories/` 추가와 AGENTS.md 등록, `memory`, `checkpointer`, `store`가 함께 들어간다. [17]에서 audit-thread-1과 2를 대조한다. 기존 분리는 유지하고 [16]만 경로 추가와 지침 읽기로 나눈다.
- **2-9 · 미해결.** 06-10 웹은 HTML 파서의 공백 구분 가시 텍스트 기준 약 4.73만 자다. N[1]은 25줄이며 AST로 센 import 이름은 33개다. N[7]·W273–295의 `run_evaluator_negative_tests` 및 N[33]·W762–766의 `run_gate_boundary_negative_tests`는 여전히 앞 단계다. W30의 “선택 대시보드”는 이 둘과 별개다. 테스트 내부 해설·수동 재현과 필수 호출을 구별한다.
- **2-10 · 미해결.** `web/pre-mid/unit-01/13-github-pr-conflict-repro.html:283–301`은 충돌 처리와 남은 변경 확인, `mp01-cli-expense-splitter-and-git-mission.html:117–136`은 3단계 풀이로 끝나며 Unit 02 분량·관찰 방식 전환 예고가 없다. 02-03 W93은 우유 주문 JSON과 SDK만 연결한다. N[21,27]·W489–604 “운영 필수 함정”의 예외·MRO는 선택으로 빠지지 않았다. N[0]·J71은 첫 설정을 셀 2, W55·88은 셀 1로 센다. 표기 기준과 전환 안내를 맞춘다.
- **2-11 · 미해결.** 04-05 N[0] “01-11 (비동기 기초)”와 W30 “모듈·비동기 맛보기”가 남았다. `web/pre-mid/unit-01/11b-python-reading-bridge.html:36`은 “비동기 실행은 … Unit 04-05강에서 따로”라고 명시한다. `web/post-mid/unit-15/11-daypilot-fullstack-backend-and-agent.html:407`은 여전히 “Unit 09-03 … 결정론적 테스트”다. 실제 예시는 09-02 W36과 10-03 W24·44다. 04-08 N[5]에는 `if parsed.output_parsed is None: raise RuntimeError(...)`가 있고 W159–160은 경과 시간 직후 곧장 반환한다. 04-08 수치 정정과 이 분기는 별개다. 참조 두 곳을 바꾸고 웹에 빈 응답 검사를 복원한다.
- **2-12 · 미해결.** Unit 13 index W115에 `Depends(require_user_session)`, W253–254에 서버 명령, 04b W81–83에 “실제 터미널 두 개로 띄울 때”라는 대안은 있다. 13-05 본문은 TestClient로 소비하는 단계에서 W421–426의 `require_user` 의존성과 양쪽 경로 연결 과제로 바로 간다. 14-07 S[4,6,9,18]은 기댓값 변경·요청·실행이며 `async def test_care_auth_isolation()`도 이미 완성돼 있다. 서버를 직접 띄운 뒤 확인할 응답 한 개, 가드 연결 예시, 테스트 함수 한 개 작성으로 보완한다.
- **2-13 · 미해결.** 06-01 W30은 “04강부터 LangSmith 키가 필요”, W90–100·123은 “무료 한도 초과 → 로컬 수집기 사용”으로만 설명한다. `src/langchain_lecture/eval_utils.py:713–734`는 키가 없거나 요청 예외가 나도 로컬로 간다. 또한 응답은 429 여부만 비교하므로 Cloud 표시만으로 인증 성공을 확정할 수 없다. 가입·발급·환경 설정·확인 순서를 넣고 원인 미확정 상태에서는 로컬 수집 사실만 표시한다.

## 새로 발견한 문제와 남은 주변 결함

1. **이번 변경으로 발생한 후속 실습 회귀**　`apps/unit-09/care_agent_api.py`가 1,489→1,538줄이 됐다. `apps/unit-09/static/index.html`은 353줄이다. 15 UI-09 N[1]의 `len(...splitlines())` 방식으로 읽으면 합계 **1,891줄**이다. N[1] 저장 출력, W108–123의 출력·해설, J41·146·149 / H58·160–161은 1,489·1,842다. 집계 출력과 덱을 갱신하거나 본문은 줄 수 관계만 적는다.
2. **공용 SVG와 도입 예시**　02-03의 “실측” 표기, 06-01의 공용 waterfall, 06-09 후보 A 그림은 위 표의 수치 차이가 남는다. 05-05 W32–33은 요청 100~132자를 100~107자로 소개하고 바로 98자 사례로 넘어간다. `web/assets/images/mermaid-u05-05-loop-structure.svg:125–137`도 98→36이다. W41의 `anim-u05-loop-termination.svg:48`은 46→28→19로 다른 카운터를 시연한다. 독립 예시에는 표시를 달고 같은 실험은 하나의 저장 이력을 쓰도록 한다.
3. **05-05 기본값과 반복 횟수**　N[3]·W104의 `config.get("recursion_limit", 25)`에서 25는 키 누락 시 대체값이다. J102 / H143의 “프레임워크 기본값(25)”은 설치된 LangGraph 1.2.25에서 부정확하다. `.venv/lib/python3.12/site-packages/langgraph/_internal/_config.py:42–43,347`은 환경 변수 미지정 시 10007을 넣고 `langgraph/pregel/main.py:2863,3283`이 해당 설정을 사용한다. LangChain Core의 별도 기본값은 `langchain_core/runnables/config.py:171`에서 25다. W49–50의 약 7스텝은 여유 계산으로는 가능하나 [11,12,14]에서 초안도 시도에 포함하므로 3회 한도에서 실제 최대 노드 방문은 초안 1+검사 3+재작성 2=6이다. 명시적 limit 8 실습은 영향이 없다.
4. **슬라이드·웹의 실행 예시**　13-05 J96 / H176의 발표자 노트만 `th_alice_01`이다. 실행 코드 J89 / H150 및 N[8]의 `th_alice_001`로 맞춘다. 02-03 W285는 “LLM(대규모 언어 모델)은 … 정보를 찾는 데 중점을 둡니다”를 최종 결과로 인용하지만 N[7]·W173은 “가장 큰 차이는 검색엔진이 … 조교와 같습니다”이다. 해당 인용을 새 출력에 맞춘다.
5. **주변 잔재**　04-09 N[1]·W113–114, 05-05 N[1]·W73–74에는 로컬 `/Users/…` 경로가 남는다. 13-05의 검사 결과와 구분한다. 05-05 S[14]는 주석·공백 포함 31줄이다. TODO 조건 안내를 줄여 30줄 안에 맞출 수 있다. 02-03 W301의 `data-tip`에는 마크다운 `**`가 남는다. 이 항목들은 이번에 새로 발생했다고 단정하지 않는다.


## 확인 범위·미확인 범위 및 작업 트리

- HEAD `8a7c42a8`에서 지정된 Wave 0 8항목과 Wave 2 13항목을 확인했다. 비교 기준은 `7d3f9a5e`이며 전체 차이는 119개 파일이다. 원문·저장 출력·학생 빈칸·웹 코드와 설명·출력 블록·툴팁·관련 SVG 텍스트·슬라이드 코드와 발표자 노트를 정적으로 대조했다. 검수 기준은 `CLAUDE.md`, `docs/claude-handoff-gemini-style-guide.md`, `.agents/skills/textbook-review-workflow/references/reference-difficulty-dna.md`다.
- `.venv/bin/python scripts/check_notebook_web_sync.py --unit unit-XX --strict`는 02·04·05·06·07·13 모두 종료 코드 0, 출력 불일치 0건이었다. 노트북/짝 페이지 수는 각각 15/15, 14/14, 19/19, 12/12, 8/7, 10/10이다. 07-00은 별도 파일 대조로 검증했다. 감사기는 해설·참조 그림의 실측값이나 모든 코드 분기 동등성을 보장하지 않는다.
- 미확인 범위는 모델 응답 재현성, 인증 서버 응답, 실제 DB 연결과 종료, 앱 동시 요청·종료 실패, 브라우저에서 움직이는 그림과 레이아웃, 모든 학생본 TODO의 힌트 강도 전수 분류다. 노트북 실행·API 호출·DB 쓰기·저장소 변경은 하지 않았다. 키 판별은 예시 파일과 소스 기준이다.
- 시작과 종료의 `git status --short`는 모두 출력 0줄이었다. 임시 대조 자료는 `/tmp/textbook-audit-v2/scratch/v1/`에만 두었다.

### 근거 경로 색인

아래 N/S는 각각 `notebooks/`, `notebooks-student/`를 파일 경로 앞에 붙인다. W는 표의 경로를 그대로 사용한다. J는 W의 첫 `web/`을 `docs/slides-spec/`로 바꾸고 확장자를 `.json`으로 바꾼다. H는 W의 첫 `web/`을 `web/slides/`로 바꾼다. 예를 들어 04-09 J는 `docs/slides-spec/pre-mid/unit-04/09-evaluator-optimizer-loop.json`이다. 그림은 `web/assets/images/` 기준이다. 이 표는 인용 경로를 풀기 위한 색인이며 모든 행을 4면 전수 감사했다는 뜻은 아니다.

|강의|N/S 상대 경로|W 경로|
|---|---|---|
|01-11|`unit-01/11_modules_typing_async_intro.ipynb`|`web/pre-mid/unit-01/11-modules-typing-async-intro.html`|
|02-03|`unit-02/03_first_responses_api.ipynb`|`web/pre-mid/unit-02/03-first-responses-api.html`|
|02-08|`unit-02/08_multiturn_conversation.ipynb`|`web/pre-mid/unit-02/08-multiturn-conversation.html`|
|03-13b|`unit-03/13b_hybrid_search_bm25_and_rrf.ipynb`|`web/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html`|
|04-01|`unit-04/01_single_call_vs_prompt_chaining.ipynb`|`web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html`|
|04-05|`unit-04/05_python_async_for_llm.ipynb`|`web/pre-mid/unit-04/05-python-async-for-llm.html`|
|04-06|`unit-04/06_parallelization_and_partial_retry.ipynb`|`web/pre-mid/unit-04/06-parallelization-and-partial-retry.html`|
|04-08|`unit-04/08_workers_execution_and_synthesis.ipynb`|`web/pre-mid/unit-04/08-workers-execution-and-synthesis.html`|
|04-09|`unit-04/09_evaluator_optimizer_loop.ipynb`|`web/pre-mid/unit-04/09-evaluator-optimizer-loop.html`|
|04-11|`unit-04/11_streamlit_workflow_inspector.ipynb`|`web/pre-mid/unit-04/11-streamlit-workflow-inspector.html`|
|05-02|`unit-05/02_nodes_edges_first_graph.ipynb`|`web/pre-mid/unit-05/02-nodes-edges-first-graph.html`|
|05-05|`unit-05/05_loops_and_termination.ipynb`|`web/pre-mid/unit-05/05-loops-and-termination.html`|
|05-07|`unit-05/07_checkpointer_and_threads.ipynb`|`web/pre-mid/unit-05/07-checkpointer-and-threads.html`|
|05-13|`unit-05/13_streamlit_graph_path_app.ipynb`|`web/pre-mid/unit-05/13-streamlit-graph-path-app.html`|
|06-01|`unit-06/01_langsmith_setup_and_first_trace.ipynb`|`web/pre-mid/unit-06/01-langsmith-setup-and-first-trace.html`|
|06-04|`unit-06/04_golden_dataset_design.ipynb`|`web/pre-mid/unit-06/04-golden-dataset-design.html`|
|06-08|`unit-06/08_controlled_experiment.ipynb`|`web/pre-mid/unit-06/08-controlled-experiment.html`|
|06-09|`unit-06/09_ship_hold_decision_gate.ipynb`|`web/pre-mid/unit-06/09-ship-hold-decision-gate.html`|
|06-10|`unit-06/10_regression_registration_and_midterm_bridge.ipynb`|`web/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html`|
|07-00|`unit-07/00_python_bridge.ipynb`|—|
|09-02|`unit-09/02_agent_trajectory_and_state_assertion_intro.ipynb`|`web/post-mid/unit-09/02-agent-trajectory-and-state-assertion-intro.html`|
|09-07|`unit-09/07_supervisor_and_hierarchical_agent_teams.ipynb`|`web/post-mid/unit-09/07-supervisor-and-hierarchical-agent-teams.html`|
|10-01|`unit-10/01_deep_agents_virtual_fs_and_composite_backend.ipynb`|`web/post-mid/unit-10/01-deep-agents-virtual-fs-and-composite-backend.html`|
|10-03|`unit-10/03_harness_guardrails_hitl_and_deterministic_testing.ipynb`|`web/post-mid/unit-10/03-harness-guardrails-hitl-and-deterministic-testing.html`|
|10-04|`unit-10/04_pandas_eda_data_analysis_agent.ipynb`|`web/post-mid/unit-10/04-pandas-eda-data-analysis-agent.html`|
|11-01|`unit-11/01_postgres_setup_and_relational_schema.ipynb`|`web/post-mid/unit-11/01-postgres-setup-and-relational-schema.html`|
|12-01|`unit-12/01_service_end_to_end_trace_and_version_manifest.ipynb`|`web/post-mid/unit-12/01-service-end-to-end-trace-and-version-manifest.html`|
|12-05b|`unit-12/05b_gepa_reflective_prompt_optimization.ipynb`|`web/post-mid/unit-12/05b-gepa-reflective-prompt-optimization.html`|
|13-03|`unit-13/03_fastapi_async_lifespan_and_pydantic_contracts.ipynb`|`web/post-mid/unit-13/03-fastapi-async-lifespan-and-pydantic-contracts.html`|
|13-04|`unit-13/04_sse_streaming_and_hitl_resume_endpoints.ipynb`|`web/post-mid/unit-13/04-sse-streaming-and-hitl-resume-endpoints.html`|
|13-04b|`unit-13/04b_a2a_remote_agent_delegation.ipynb`|`web/post-mid/unit-13/04b-a2a-remote-agent-delegation.html`|
|13-05|`unit-13/05_session_auth_and_thread_ownership_guard.ipynb`|`web/post-mid/unit-13/05-session-auth-and-thread-ownership-guard.html`|
|14-02|`unit-14/02_dockerfile_layer_caching_and_api_image.ipynb`|`web/post-mid/unit-14/02-dockerfile-layer-caching-and-api-image.html`|
|14-07|`unit-14/07_pytest_api_and_agent_smoke_suite.ipynb`|`web/post-mid/unit-14/07-pytest-api-and-agent-smoke-suite.html`|
|15-ui-08|`unit-15/ui_08_hitl_approval_card_and_end_to_end_ui.ipynb`|`web/post-mid/unit-15/ui-08-hitl-approval-card-and-end-to-end-ui.html`|
|15-ui-09|`unit-15/ui_09_frontend_scope_and_project_boilerplate_guide.ipynb`|`web/post-mid/unit-15/ui-09-frontend-scope-and-project-boilerplate-guide.html`|
