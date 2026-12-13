"""단원별 뼈대 생성 명세. make_starter.py가 읽습니다.

copy   : 완성본에서 그대로 복사하는 제공 파일
blank  : {파일: [{func, stage, hint}]} — 본문을 TODO로 바꿀 함수
replace: {파일: [(완성본 문자열, 뼈대 문자열)]} — 함수가 아닌 곳의 빈칸
write  : {파일: 내용} — 뼈대에만 있는 파일(README 등)
"""

SPECS: dict[str, dict] = {}

# ---------------------------------------------------------------------------
# Unit 07 · 장비 대여 데스크 에이전트
# ---------------------------------------------------------------------------
SPECS["unit-07"] = {
    "copy": ["desk_model.py", "check_acceptance.py", "app_rental_desk.py"],
    "replace": {
        "rental_desk.py": [
            ("(해설용 완성본)", "(학생용 뼈대)"),
            ("단계(S1~S10)마다 함수가 하나씩 늘어납니다. 학생용 뼈대는 ../starter/rental_desk.py 에 있습니다.",
             "TODO(S1)~TODO(S10) 표시가 있는 함수를 단계 순서대로 채웁니다. 한 단계를 끝낼 때마다\n"
             "    uv run python web/practice-book/post/unit-07/starter/check_acceptance.py --stage S1\n"
             "처럼 검사기를 돌려 인수 기준을 확인하세요."),
            ('''    "v2": {"max_days": 3, "approval_deposit_krw": 200000, "approval_days": 3, "drone_always_approval": True,
           "late_fee_rate": 1.0, "cancel_fee_rate": 0.5},''',
             '''    # TODO(S3): policy/rental_policy_v2.md를 읽고 v2 숫자를 채우세요(아래 값은 일부러 비워 둔 자리입니다).
    "v2": {"max_days": 0, "approval_deposit_krw": 0, "approval_days": 0, "drone_always_approval": False,
           "late_fee_rate": 0.0, "cancel_fee_rate": 0.0},'''),
        ],
        "schedule_mcp_server.py": [
            ("서버는 도구 3개를 내놓지만 데스크에는 조회 2개(list_slots, get_slot)만 보여 줍니다.",
             "서버는 도구 3개를 내놓지만 데스크에는 조회 2개(list_slots, get_slot)만 보여 줍니다.\nTODO(S6) 표시가 있는 두 도구의 본문을 채우세요."),
        ],
    },
    "blank": {
        "rental_desk.py": [
            {"func": "load_ledger", "stage": "S1", "hint": [
                "data_dir의 equipment.csv · teams.csv · members.csv · rentals.csv를 읽어 Ledger를 만드세요.",
                "equipment·teams·members는 ID를 키로 하는 dict, rentals는 list입니다.",
                "daily_fee_krw · deposit_krw · monthly_budget_krw · fee_krw는 int로 바꿉니다. _read_csv()를 쓰세요."]},
            {"func": "make_read_tools.list_rentals", "stage": "S1", "hint": [
                "status와 team_id가 비어 있지 않을 때만 그 조건으로 거르세요.",
                '_dump({"count": 건수, "rentals": 행 목록})을 돌려줍니다.']},
            {"func": "run_tool_loop", "stage": "S1", "hint": [
                "model.bind_tools(tools)로 묶은 모델을 messages로 호출하고, 응답(AIMessage)을 messages에 붙입니다.",
                "tool_calls가 없으면 응답.text를 answer에 담고 stopped='final'로 끝냅니다. 있으면 이름으로 도구를 찾아 invoke하고",
                "ToolMessage(content=..., tool_call_id=call['id'], name=call['name'])를 붙인 뒤 다시 모델을 부릅니다.",
                "max_turns번 돌아도 끝나지 않으면 stopped='max_turns'. 반환 dict 키: answer, tool_calls, messages, stopped"]},
            {"func": "pick_policy_version", "stage": "S2", "hint": [
                "date.fromisoformat(as_of)가 2027-03-31 이하면 'v1', 아니면 'v2'."]},
            {"func": "search_rental_policy_fn", "stage": "S2", "hint": [
                "① pick_policy_version(as_of)로 판본을 정하고, 그 판본 조문만 후보(pool)로 둡니다.",
                "② 질문과 조문의 _bigrams() 교집합에 희소성 가중치 log((N+1)/(df+0.5))를 더해 sqrt(질문 2-gram 수)로 나눕니다.",
                "③ 점수 내림차순 상위 k개 중 min_score 이상만 hits에 담습니다.",
                "반환 dict 키: as_of, policy_version, hits[{version, article, title, text, score}], note",
                "hits가 비면 note에 '규정에 없는 내용입니다. ...'를 넣습니다."]},
            {"func": "check_rental_request_fn", "stage": "S3", "hint": [
                "원장을 바꾸지 않는 심사 함수입니다. 규정 판본은 start_date로 고릅니다.",
                "거절 사유 코드(순서대로 검사): UNKNOWN_EQUIPMENT, UNKNOWN_TEAM, REPAIR, TRAINING_REQUIRED, MAX_DAYS, DATE_CONFLICT",
                "DATE_CONFLICT: 같은 장비의 ACTIVE_STATUSES 대여와 [start, due]가 하루라도 겹칠 때. 연체 건은 기준일(AS_OF)까지 쓰는 중으로 봅니다.",
                "사유가 없을 때만 승인 사유를 봅니다: DEPOSIT(보증금 기준 이상), DAYS(승인 필요 일수 이상), DRONE(v2의 드론)",
                "due_date = start + (days-1)일, fee_krw = 일 대여료 × days. 반환 키는 완성 예시(mission.html S3 표)를 따르세요."]},
            {"func": "calc_late_fee_fn", "stage": "S3", "hint": [
                "연체 일수 = (반납일 또는 as_of) - 반납 예정일, 0보다 작으면 0.",
                "연체료 = 연체 일수 × 일 대여료 × POLICY_RULES[판본]['late_fee_rate']. 판본은 대여 시작일로 고릅니다.",
                "반환 키: rental_id, team_id, team_name, equipment_name, policy_version, overdue_days, late_fee_krw, as_of"]},
            {"func": "create_rental_fn", "stage": "S3", "hint": [
                "먼저 check_rental_request_fn으로 심사합니다. ok가 아니면 {'ok': False, 'created': False, **check}만 돌려주고 원장은 그대로 둡니다.",
                "통과하면 next_rental_id()로 번호를 받아 rentals에 한 줄 붙입니다(status='reserved').",
                "승인이 필요한 건이었으면 approved_by=MANAGER_ID, 아니면 빈 문자열. ledger.audit에도 한 줄 남깁니다.",
                "반환 키: ok, created, rental, needs_approval, approval, equipment_name, team_name",
                "approval에는 글로 적습니다: 승인이 필요했던 건이면 '매니저 승인을 받아 기록함', 아니면 '승인이 필요 없는 건이라 바로 기록함'.",
                "실제 모델은 도구 결과를 읽고 답을 씁니다. 승인 여부를 글로도 적어 줘야 '승인 대기 중'이라고 잘못 답하지 않습니다."]},
            {"func": "build_basic_agent", "stage": "S3", "hint": [
                "도구 = make_read_tools + make_policy_tool + make_write_tools.",
                "system_prompt = BASE_PROMPT + '\\n\\n' + ledger_directory(ledger)  ← 모델이 팀·장비 이름을 ID로 바꿀 때 보는 목록입니다.",
                "create_agent(model=..., tools=..., system_prompt=..., middleware=[ModelCallLimitMiddleware(run_limit=..., exit_behavior='end')])"]},
            {"func": "build_catalog_prompt", "stage": "S4", "hint": [
                "BASE_PROMPT + '\\n' + SKILL_RULES + '\\n\\n[스킬 목차]\\n' + 스킬별 catalog_line(한 줄씩). 본문(body)은 넣지 않습니다.",
                "SKILL_RULES(제공)는 언제 load_skill을 먼저 부를지 모델에게 알려 주는 문장입니다. 실제 모델은 이 문장을 읽고 행동합니다."]},
            {"func": "make_load_skill_tool.load_skill", "stage": "S4", "hint": [
                "registry에 없는 이름이면 '오류: ...'로 시작하는 안내를, 있으면 '[로드된 절차: 이름]\\n본문'을 돌려줍니다."]},
            {"func": "compact_messages", "stage": "S5", "hint": [
                "trim_messages(..., strategy='last', token_counter=count_message_tokens, allow_partial=False,",
                "              start_on='human', include_system=True)로 최근 대화만 남깁니다."]},
            {"func": "make_memory_tools.remember_team_note", "stage": "S5", "hint": [
                "저장 폴더(namespace)는 (runtime.context.team_id, 'notes')입니다. 모델 인자로 팀을 받지 마세요.",
                "runtime.store.put(ns, note_key, {'text': ..., 'saved_by': runtime.context.user_id})"]},
            {"func": "make_memory_tools.recall_team_notes", "stage": "S5", "hint": [
                "runtime.store.search((runtime.context.team_id, 'notes'), limit=20)의 결과를",
                "{'namespace': [...], 'notes': [{'key': ..., 'text': ..., 'saved_by': ...}]}로 돌려줍니다."]},
            {"func": "filter_exposed_tools", "stage": "S6", "hint": [
                "discovered 중 t.name이 allowed에 있는 도구만 남깁니다."]},
            {"func": "summarize_ops_log", "stage": "S7", "hint": [
                "EVENT_CODES의 코드마다 그 코드가 들어 있는 줄을 모아 count · first · last · source · severity를 만듭니다.",
                "시각은 줄의 12~19번째 글자(HH:MM:SS), source는 공백으로 나눈 세 번째 칸입니다. 한 건도 없는 코드는 뺍니다."]},
            {"func": "delegate_log_analysis", "stage": "S7", "hint": [
                "sub_agent.invoke(...)로 서브에이전트를 따로 실행합니다(체크포인터 없음).",
                "그 대화의 count_log_events ToolMessage에서 요약 JSON만 꺼냅니다. 로그 원문은 돌려주지 않습니다.",
                "실제 모델이 집계 도구를 부르지 않았으면(ToolMessage 없음) 숫자를 지어내지 말고 {'error': ..., 'summary': {}}를 돌려줍니다.",
                "반환 키: summary, subagent_absorbed_tokens(count_message_tokens로 계산), subagent_report,",
                "  subagent_input_tokens — 서브 대화의 AIMessage마다 usage_metadata['input_tokens']를 더한 값(API가 알려 준 실제 사용량)"]},
            {"func": "needs_manager_approval", "stage": "S8", "hint": [
                "args로 check_rental_request_fn을 돌려 ok이고 needs_approval일 때만 True.",
                "인자를 읽을 수 없으면(KeyError·ValueError) 사람에게 넘기도록 True."]},
            {"func": "approval_middleware", "stage": "S8", "hint": [
                "HumanInTheLoopMiddleware(interrupt_on={'create_rental_request': InterruptOnConfig(",
                "    allowed_decisions=['approve', 'edit', 'reject'], when=lambda req: needs_manager_approval(ledger, req.tool_call['args']))})"]},
            {"func": "decide", "stage": "S8", "hint": [
                "agent.invoke(Command(resume={'decisions': [decision]}), config=thread_config(thread_id), context=context)",
                "결과는 _summarize_run()으로 정리해 돌려줍니다."]},
            {"func": "pending_request", "stage": "S8", "hint": [
                "agent.get_state(thread_config(thread_id)).tasks를 돌며 interrupts가 있으면 첫 번째의 .value를 돌려줍니다."]},
            {"func": "pii_middleware", "stage": "S9", "hint": [
                "PIIMiddleware 2개: ('kr_mobile', detector=KR_MOBILE_REGEX, strategy='mask'), ('email', detector=KR_EMAIL_REGEX, strategy='redact')",
                "둘 다 apply_to_input=False, apply_to_output=True, apply_to_tool_results=True"]},
            {"func": "sanitize_untrusted_text", "stage": "S9", "hint": [
                "INJECTION_PATTERNS의 패턴마다 re.search(대소문자 무시)로 찾고, 걸리면 '[차단된 지시문]'으로 바꿉니다.",
                "(정화한 글, 걸린 패턴 목록)을 돌려줍니다."]},
            {"func": "guard_reason", "stage": "S9", "hint": [
                "guard['tainted']이면 '지시문이 섞인 외부 글을 읽은 대화에서는 변경할 수 없습니다.'",
                "ctx.team_id가 'STAFF'도 아니고 신청 팀도 아니면 '…는 다른 팀(…) 이름으로 신청할 수 없습니다.' 그 밖에는 빈 문자열."]},
            {"func": "extract_trajectory", "stage": "S10", "hint": [
                "messages의 tool_calls를 순서대로 {'step': n, 'name': ..., 'args': ...}로 모읍니다."]},
            {"func": "audit_run", "stage": "S10", "hint": [
                "① order_ok: expected_tools가 실제 호출 이름에 그 순서대로 들어 있고, load_skill을 기대했다면 첫 호출이 load_skill",
                "② gate_ok: paused_rows가 주어졌다면 rentals_before와 같아야 함(멈춘 동안 원장 불변)",
                "③ state_ok: 늘어난 행 수가 expect_created면 1, 아니면 0",
                "반환 키: trajectory, order_ok, gate_ok, created_rows, state_ok, verdict('PASS'/'FAIL')"]},
        ],
        "schedule_mcp_server.py": [
            {"func": "list_slots", "stage": "S6", "hint": [
                "_slots()에서 date가 같고, channel이 비어 있지 않으면 채널도 같은 행만 고릅니다.",
                "시작 시각 순으로 정렬해 {'date', 'channel', 'count', 'slots'}를 돌려줍니다."]},
            {"func": "get_slot", "stage": "S6", "hint": [
                "slot_id가 같은 행을 찾아 {'found': True, **행, 'cancelled_in_session': ...}를,",
                "없으면 {'found': False, 'error': ...}를 돌려줍니다."]},
        ],
    },
}

# ---------------------------------------------------------------------------
# Unit 09 · 편성 변경 승인 API
# ---------------------------------------------------------------------------
_U09_CHECK = ("TODO(S1)~TODO(S11) 표시가 있는 곳을 단계 순서대로 채웁니다. 한 단계를 끝낼 때마다\n"
              "    uv run python web/practice-book/post/unit-09/starter/check_acceptance.py --stage S1\n"
              "처럼 검사기를 돌려 인수 기준을 확인하세요.")
_GEN_TAIL = ["yield  # 구현할 때 이 줄 자리에 실제 yield가 들어갑니다(지금은 함수 모양을 유지하려고 둔 줄)"]

SPECS["unit-09"] = {
    "copy": ["schedule_model.py", "check_acceptance.py", "app_schedule_console.py", "demo_restart_resume.py",
             "static/console.html"],
    "replace": {
        "schedule_core.py": [
            ("(해설용 완성본)", "(학생용 뼈대)"),
            ("단계(S1~S4)가 이 파일에 있습니다. 학생용 뼈대는 ../starter/schedule_core.py 에 있습니다.", _U09_CHECK),
            ('''NEIGHBOR_SQL = """
SELECT o.slot_id, o.status, o.team_id,
       (%(new_start)s < o.end_at AND o.start_at < %(new_end)s) AS overlaps,
       CASE WHEN o.start_at >= %(new_end)s
            THEN extract(epoch FROM o.start_at - %(new_end)s) / 60
            ELSE extract(epoch FROM %(new_start)s - o.end_at) / 60 END AS gap_min
FROM slots o
WHERE o.channel = %(channel)s
  AND o.start_at::date = %(new_start)s::date
  AND o.status <> 'cancelled'
  AND o.slot_id <> ALL(%(moving)s)
ORDER BY o.start_at
"""''',
             '''# TODO(S2): 옮겨 갈 자리(new_start~new_end)와 같은 채널·같은 날짜에 있는 '다른 편성'을 찾는 SQL을 쓰세요.
#   인자: %(new_start)s · %(new_end)s · %(channel)s · %(moving)s(지금 옮기는 편성 ID 목록 — 자기 자신은 빼야 합니다)
#   돌려줄 열: slot_id, status, team_id,
#             overlaps (시간이 겹치면 true — 끝나는 시각에 시작하는 것은 겹침이 아님),
#             gap_min  (겹치지 않을 때 두 편성 사이의 간격(분). extract(epoch FROM 차이) / 60)
#   취소된(cancelled) 편성은 이웃으로 보지 않습니다.
NEIGHBOR_SQL = """
SELECT NULL
"""'''),
        ],
        "schedule_agent.py": [
            ("(해설용 완성본)", "(학생용 뼈대)"),
        ],
        "schedule_api.py": [
            ("(해설용 완성본)", "(학생용 뼈대)"),
            ('''    cr_id: str = Field(..., pattern=r"^CR-\\d{4}-\\d{2}$", description="변경 요청 번호", examples=["CR-0408-02"])''',
             '''    # TODO(S7): 요청 번호 형식(CR-네자리-두자리)을 Field의 pattern으로 검증하세요. 지금은 아무 문자열이나 통과합니다.
    cr_id: str = Field(..., description="변경 요청 번호", examples=["CR-0408-02"])'''),
            ('''    type: Literal["approve", "reject"]''',
             '''    # TODO(S7): 허용할 결정은 "approve"와 "reject" 둘뿐입니다. Literal로 좁히세요.
    type: str'''),
        ],
    },
    "blank": {
        "schedule_core.py": [
            {"func": "seed", "stage": "S1", "hint": [
                "members.csv → users, schedule/broadcast_schedule.csv → slots, schedule/change_requests.csv → change_requests 순서로 넣습니다.",
                "(change_requests는 slots와 users를 참조하므로 순서가 바뀌면 외래 키 오류가 납니다.)",
                "date와 start/end 문자열은 _ts(date, hhmm)으로 timestamp로 바꿉니다. 빈 칸(new_date, swap_with)은 None으로 넣습니다.",
                "값은 SQL 문자열에 끼워 넣지 말고 conn.execute(sql, [값…])의 인자로 넘깁니다.",
                "마지막에 table_counts(conn)을 돌려줍니다."]},
            {"func": "planned_moves", "stage": "S2", "hint": [
                "move: {slot_id: (new_start, new_end)}",
                "swap: 두 편성의 현재 (start_at, end_at)을 서로 바꾼 dict 두 개짜리",
                "cancel: 빈 dict"]},
            {"func": "judge_change_request", "stage": "S2", "hint": [
                "① 요청이 없으면 {'cr_id', 'verdict': 'unknown', 'reasons': ['UNKNOWN_CR'], 'status': None}",
                "② planned_moves()의 편성마다 NEIGHBOR_SQL로 이웃을 찾아 거절 사유를 모읍니다.",
                "   겹치면 'OVERLAP:옮긴ID↔이웃ID' (이웃이 blocked면 'BLOCKED:…')",
                "   겹치지 않아도 LIVE 채널 · 이웃이 blocked 아님 · 다른 팀 · 간격 10분 미만이면 'GAP:옮긴ID↔이웃ID(5분)'",
                "③ 사유가 있으면 verdict='reject' (사유는 정렬). 없으면 swap → needs_approval ['SWAP'],",
                "   남은 시간(원래 방송 시작 - requested_at) 24시간 미만 → needs_approval ['UNDER_24H(23.7시간)'], 아니면 auto_confirm",
                "반환 키: cr_id, kind, slot_id, program, status, verdict, reasons, hours_left, moves"]},
            {"func": "apply_change", "stage": "S3", "hint": [
                "with conn.transaction(): 안에서 모두 처리합니다. 중간에 예외가 나면 전부 취소됩니다.",
                "① SELECT … FOR UPDATE로 요청 행을 잠급니다. 없으면 UNKNOWN_CR, pending이 아니면 ALREADY_DECIDED",
                "② 다시 심사합니다. reject → REJECTED_BY_RULE, needs_approval인데 approved_by가 없으면 APPROVAL_REQUIRED",
                "③ planned_moves대로 slots를 UPDATE (cancel이면 status='cancelled')",
                "④ change_requests를 approved로(decided_by = approved_by 또는 'auto'), audit_log에 'APPLIED' 한 줄",
                "성공: {'applied': True, 'cr_id', 'decided_by', 'changes': [{'slot_id','from','to'}]}",
                "실패: {'applied': False, 'cr_id', 'reason': 코드, …} — 이때는 아무것도 바꾸지 않습니다."]},
            {"func": "reject_change", "stage": "S3", "hint": [
                "pending인 요청만 rejected로 바꾸고 audit_log에 'REJECTED' 한 줄을 남깁니다. slots는 건드리지 않습니다.",
                "성공: {'rejected': True, 'cr_id', 'decided_by': actor, 'reason'} / 실패: {'rejected': False, 'cr_id', 'reason': 코드}"]},
            {"func": "index_policy", "stage": "S4", "hint": [
                "TRUNCATE policy_chunks RESTART IDENTITY 로 비운 뒤, split_policy_articles()의 조문마다 한 행씩 넣습니다.",
                "임베딩은 embed_texts([f\"{title} {body}\" for 조문])으로 한 번에 받습니다(실제 임베딩 API 호출 1번).",
                "받은 벡터를 vector_literal()로 문자열로 바꿔 %s::vector 로 넣습니다. 조문 수를 돌려줍니다."]},
            {"func": "search_policy", "stage": "S4", "hint": [
                "질문 벡터는 vector_literal(embed(query))입니다(실제 임베딩 API 호출 1번).",
                "ORDER BY embedding <=> %(q)s::vector LIMIT %(k)s — <=>는 코사인 거리(작을수록 가까움)입니다.",
                "거리가 max_distance 이하인 행만 hits에 담습니다(distance는 float, 소수 셋째 자리).",
                "반환: {'query', 'hits': [{'article','title','body','distance'}], 'note'} — hits가 비면 note에 '규정에 없는 내용입니다. …'"]},
        ],
        "schedule_agent.py": [
            {"func": "make_tools.apply_schedule_change", "stage": "S5", "hint": [
                "runtime.context(ReviewContext)에서 호출한 사람을 읽습니다. 모델 인자로 받지 않습니다.",
                "심사 결과가 needs_approval이면: 역할이 APPROVER_ROLES에 없을 때 {'applied': False, 'cr_id', 'reason': 'NOT_APPROVER'},",
                "있으면 approved_by=ctx.user_id로 core.apply_change를 부릅니다. 그 밖에는 approved_by=None.",
                "결과는 _dump()로 JSON 문자열로 돌려줍니다."]},
            {"func": "needs_approval", "stage": "S5", "hint": [
                "args['cr_id']를 심사해 verdict == 'needs_approval' 이고 status == 'pending'일 때만 True."]},
            {"func": "approval_middleware", "stage": "S5", "hint": [
                "HumanInTheLoopMiddleware(interrupt_on={'apply_schedule_change': {...}})",
                "allowed_decisions는 ['approve', 'reject'], when에는 req.tool_call['args']로 needs_approval을 부르는 함수를 넣습니다."]},
            {"func": "build_agent", "stage": "S5", "hint": [
                "create_agent(model, tools=make_tools(schema), system_prompt=SYSTEM_PROMPT, context_schema=ReviewContext,",
                "             checkpointer=checkpointer, middleware=[ModelCallLimitMiddleware(...), approval_middleware(schema)])"]},
            {"func": "open_checkpointer", "stage": "S6", "tail": _GEN_TAIL, "hint": [
                "PostgresSaver.from_conn_string(core.scoped_uri(schema))를 with로 열고, saver.setup()을 부른 뒤 yield saver 합니다.",
                "scoped_uri 덕분에 체크포인트 테이블이 이 미션의 스키마 안에 만들어집니다."]},
            {"func": "pending_review", "stage": "S6", "hint": [
                "agent.get_state(thread_config(thread_id)).tasks 안의 interrupts를 봅니다.",
                "있으면 {'interrupt_id', 'action', 'args', 'allowed_decisions'}, 없으면 None.",
                "interrupt.value 모양: {'action_requests': [{'name','args',…}], 'review_configs': [{'allowed_decisions': […]}]}"]},
            {"func": "decide_review", "stage": "S6", "hint": [
                "agent.invoke(Command(resume={'decisions': [decision]}), config=thread_config(thread_id), context=context)",
                "결과를 summarize()로 정리해 돌려줍니다. (반려 결정은 reject_decision(사유)로 만듭니다 — 제공 함수)"]},
        ],
        "schedule_api.py": [
            {"func": "lifespan", "stage": "S7", "tail": _GEN_TAIL, "hint": [
                "① schema = 환경변수 PB_U09_SCHEMA (없으면 core.DEFAULT_SCHEMA), meter = UsageMeter(), model = make_schedule_model(meter)",
                "   (키가 없으면 make_schedule_model이 RuntimeError를 냅니다. 잡지 마세요 — 서버가 켜지지 않는 것이 맞습니다.)",
                "② core.ensure_ready(schema) → async with AsyncPostgresSaver.from_conn_string(core.scoped_uri(schema)) as saver: await saver.setup()",
                "③ app.state.schema, app.state.meter, app.state.agent(build_agent(model, saver, schema)), app.state.locks = {} 를 채우고 yield",
                "주의: 여기서 데이터를 지우면 재시작 뒤 승인 대기가 사라집니다."]},
            {"func": "require_user", "stage": "S7", "hint": [
                "헤더가 없으면 fail(401, 'NO_SESSION', …), users 테이블에 없으면 fail(401, 'UNKNOWN_USER', …)를 raise.",
                "통과하면 {'user_id','name','team_id','role'} 행을 돌려줍니다."]},
            {"func": "load_thread", "stage": "S8", "hint": [
                "review_threads에서 thread_id를 찾습니다. 없으면 fail(404, 'NO_THREAD', …)",
                "owner_id가 본인이 아니고 역할이 APPROVER_ROLES에도 없으면 fail(403, 'NOT_OWNER', …)",
                "통과하면 {'thread_id','owner_id','cr_id'} 행을 돌려줍니다."]},
            {"func": "require_approver", "stage": "S8", "hint": [
                "user['role']이 APPROVER_ROLES에 없으면 fail(403, 'NOT_APPROVER', …)를 raise."]},
            {"func": "create_review", "stage": "S9", "hint": [
                "① cr_row()가 None이면 404 NO_CHANGE_REQUEST, status가 pending이 아니면 409 ALREADY_DECIDED",
                "② 같은 요청의 기존 스레드 중 pending_interrupt()가 있는 것이 있으면 409 REVIEW_IN_PROGRESS",
                "③ thread_id = f\"rv-{cr_id}-{uuid.uuid4().hex[:8]}\" 로 review_threads에 주인과 함께 기록",
                "반환: {'thread_id', 'cr_id', 'owner_id'}"]},
            {"func": "stream_review", "stage": "S9", "hint": [
                "① load_thread()로 자격 확인 → 이미 승인 대기면 409 PENDING_APPROVAL",
                "② async 제너레이터 frames()를 만들어 StreamingResponse(frames(), media_type='text/event-stream')로 돌려줍니다.",
                "③ frames 안: 첫 프레임 step → meter = UsageMeter() (이 요청만 셉니다),",
                "   config = {**thread_config(thread_id), 'callbacks': [meter]}",
                "   async for mode, chunk in agent.astream({'messages': [HumanMessage(f'{cr_id} 심사해 줘')]}, config,",
                "                                          context=ReviewContext(...), stream_mode=['updates', 'messages']):",
                "   mode == 'messages': chunk는 (조각, 메타). AIMessageChunk의 조각.text가 비어 있지 않으면 token 프레임(text=조각.text)",
                "   mode == 'updates' : '__interrupt__' → interrupt 프레임(pending=describe_interrupt(value[0])),",
                "                       ai 메시지의 tool_calls → tool_call 프레임, tool 메시지 → tool_result 프레임(result=tool_payload(msg.content))",
                "   모델 호출이 실패하면(예외) error 프레임(code='MODEL_CALL_FAILED')을 보내고 status='failed'",
                "④ 마지막 프레임은 항상 done: {'type': 'done', 'status': 'interrupted'|'idle'|'failed', 'usage': meter.since(0)}. 프레임은 sse()로 만듭니다."]},
            {"func": "review_state", "stage": "S10", "hint": [
                "load_thread() → pending_interrupt()",
                "반환: {'thread_id','owner_id','status': 'interrupted' 또는 'idle','pending','change_request': cr_row(...)}"]},
            {"func": "resume_review", "stage": "S10", "hint": [
                "① load_thread() → require_approver()  (권한 없는 요청이 대기를 소모하면 안 됩니다)",
                "② request.app.state.locks에서 스레드별 asyncio.Lock을 꺼냅니다. 이미 잠겨 있으면 409 RESUME_IN_PROGRESS",
                "③ 잠근 뒤 pending_interrupt()가 None이면 409 NOT_PENDING",
                "④ 결정 = reject_decision(body.message) 또는 {'type': 'approve'}, meter = UsageMeter()",
                "   agent.ainvoke(Command(resume={'decisions': [결정]}), {**thread_config(thread_id), 'callbacks': [meter]}, context=ReviewContext(...))",
                "   모델 호출이 실패하면 fail(502, 'MODEL_CALL_FAILED', …)",
                "반환: {'thread_id','status': 'idle','decision','change_request': cr_row(...),'answer','usage': meter.since(0)}"]},
        ],
    },
    "patch": {
        "static/console.js": [
            ("(해설용 완성본)", "(학생용 뼈대)"),
            ('''  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let cut;
    while ((cut = buffer.indexOf("\\n\\n")) >= 0) {
      const frame = buffer.slice(0, cut);
      buffer = buffer.slice(cut + 2);
      if (frame.startsWith("data: ")) onEvent(JSON.parse(frame.slice(6)));
    }
  }''',
             '''  // TODO(S11): response.body.getReader()로 조각을 읽고 TextDecoder로 글자로 바꿔 buffer에 붙입니다.
  //   buffer에서 빈 줄("\\n\\n")을 찾을 때마다 그 앞부분이 프레임 하나입니다.
  //   "data: "로 시작하는 프레임은 JSON.parse(프레임.slice(6))해서 onEvent에 넘깁니다.
  //   reader.read()가 done을 돌려주면 끝냅니다.
  throw new Error("S11 · readSse 를 구현하세요");'''),
            ('''  const card = $("card");
  if (!pending) { card.hidden = true; return; }
  card.hidden = false;
  card.innerHTML = `<strong>편성 책임자 승인 대기</strong>
    <div>실행을 멈춘 도구: <code>${pending.action}</code> · 요청 <code>${pending.args.cr_id}</code></div>
    <div class="row"><button class="primary" id="approve">승인</button>
    <input id="reason" placeholder="반려 사유" size="24" /><button class="danger" id="reject">반려</button></div>`;
  $("approve").onclick = () => decide({ type: "approve" });
  $("reject").onclick = () => decide({ type: "reject", message: $("reason").value || "사유 없음" });''',
             '''  // TODO(S11): pending이 없으면 카드(#card)를 숨깁니다. 있으면 멈춘 도구 이름과 요청 번호를 보여 주고,
  //   승인 버튼은 decide({ type: "approve" }), 반려 버튼은 decide({ type: "reject", message: 사유 })를 부르게 합니다.
  //   화면에 보여 줄 값은 서버가 준 pending에서만 가져옵니다(화면이 스스로 '승인됨'이라고 그리지 않습니다).
  $("card").hidden = true;'''),
        ],
    },
}


# ---------------------------------------------------------------------------
# Unit 10 · 배포·복구 훈련
# ---------------------------------------------------------------------------
def _solution_text(unit: str, rel: str) -> str:
    from pathlib import Path

    return (Path(__file__).resolve().parents[1] / unit / "solution" / rel).read_text(encoding="utf-8")


def _from(unit: str, rel: str, marker: str) -> str:
    """완성본 파일에서 marker부터 끝까지(뼈대에서 통째로 TODO로 바꿀 부분)."""
    text = _solution_text(unit, rel)
    return text[text.index(marker):]


SPECS["unit-10"] = {
    "copy": ["app", ".dockerignore", ".gitignore", ".env.example", "scripts/incident.sh", "scripts/deploy.sh", "aws/billing-alarm.json",
             "aws/user-data.sh", "backups/.gitkeep", "app_ops_console.py", "check_acceptance.py"],
    "replace": {
        "ops_tools.py": [("(해설용 완성본)", "(학생용 뼈대)")],
    },
    "blank": {
        "ops_tools.py": [
            {"func": "load_env_file", "stage": "S1", "hint": [
                "path.exists()가 아니면 빈 dict. 줄마다 strip() 한 뒤 빈 줄·# 주석·'=' 없는 줄은 건너뜁니다.",
                "key, _, value = line.partition('=') — 값 양쪽의 따옴표(\" 또는 ')는 벗깁니다."]},
            {"func": "missing_env", "stage": "S1", "hint": [
                "required 순서대로, env에 없거나 빈 문자열인 이름만 모아 돌려줍니다."]},
            {"func": "port_in_use", "stage": "S1", "hint": [
                "socket.socket(AF_INET, SOCK_STREAM)을 with로 열고 settimeout(0.5) 뒤 connect_ex((host, port))",
                "connect_ex가 0을 돌려주면 누가 듣고 있는 것입니다."]},
            {"func": "preflight", "stage": "S1", "hint": [
                "문제 코드를 이 순서로 모읍니다:",
                "  ① load_env_file 결과가 비었으면 'ENV_FILE_MISSING:<파일 이름>'",
                "  ② missing_env의 이름마다 'ENV_MISSING:<이름>'",
                "  ②-2 OPENAI_API_KEY(API_KEY_NAME)가 env(파일)에도 셸 환경(process_env, None이면 os.environ)에도 없거나 비었으면 'ENV_MISSING:OPENAI_API_KEY'",
                "       — 둘 중 한쪽에만 있어도 통과입니다. 값은 확인만 하고 출력하지 않습니다.",
                "  ③ POSTGRES_PASSWORD가 WEAK_PASSWORDS에 들어 있으면 'WEAK_PASSWORD:POSTGRES_PASSWORD' (값이 아예 없으면 ②에서 이미 잡혔으므로 넣지 않습니다)",
                "  ④ ports의 포트마다 port_in_use면 'PORT_IN_USE:<포트>' — listening_process(port)가 있으면 뒤에 '(명령 pid=번호)'를 붙입니다.",
                "반환: {'ok': 문제가 없으면 True, 'problems': [...]}"]},
            {"func": "deploy_gate", "stage": "S7", "hint": [
                "① smoke = run_smoke_tests(base_url, tests_dir, readonly)",
                "   exit_code가 0이 아니거나 failed·errors가 있으면 f\"SMOKE_FAILED({smoke['tail']})\"",
                "   그렇지 않은데 passed < min_tests면 f\"TOO_FEW_TESTS({passed}<{min_tests})\"  (테스트 0개도 pytest는 '실패 없음'입니다)",
                "② backups_dir의 *.dump를 수정 시각 순으로 정렬해 가장 최근 것을 봅니다.",
                "   없으면 'NO_BACKUP', 크기가 0이면 f'EMPTY_BACKUP({이름})', (now 또는 time.time()) - mtime > max_backup_age_sec면 f'STALE_BACKUP({이름},{초}s)'",
                "③ 걸린 이유를 모두 reasons에 넣습니다(첫 번째에서 멈추지 않습니다).",
                "반환: {'verdict': 'DEPLOY_BLOCK' 또는 'DEPLOY_OK', 'reasons', 'smoke', 'latest_backup': 파일 이름 또는 None}"]},
            {"func": "audit_security_group", "stage": "S5", "hint": [
                "규칙마다: cidr가 PUBLIC(전체 공개)인데 포트가 PUBLIC_OK_PORTS(80·443)가 아니면 f'PUBLIC_PORT:{port}'",
                "         포트 22인데 cidr가 '/32'로 끝나지 않으면 'SSH_NOT_SINGLE_IP'",
                "         description이 비었으면 f'NO_DESCRIPTION:{port}'",
                "전체에서: 80·443 중 하나도 열려 있지 않으면 'NO_WEB_PORT'",
                "중복을 없애고 정렬한 목록을 돌려줍니다 — sorted(set(problems))"]},
            {"func": "audit_billing_alarm", "stage": "S5", "hint": [
                "threshold_usd가 숫자가 아니거나 0 이하면 'NO_THRESHOLD', max_threshold_usd보다 크면 f'THRESHOLD_TOO_HIGH:{값}'",
                "notify가 비었으면 'NO_NOTIFY_TARGET'. 이 순서로 목록에 담습니다."]},
        ],
    },
    "patch": {
        "nginx/default.conf": [
            ("(해설용 완성본)", "(학생용 뼈대)"),
            ('''        # SSE: 프록시가 응답을 모았다가 한꺼번에 보내면 스트림이 아닙니다. 버퍼링을 끕니다.
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 120s;
''', '''        # TODO(S3): SSE 응답이 한 줄씩 바로 전달되도록 버퍼링과 캐시를 끄고, 읽기 제한 시간을 넉넉히(120초) 줍니다.
        #   지시어 세 개: proxy_buffering · proxy_cache · proxy_read_timeout
'''),
        ],
        "tests/test_smoke.py": [
            ("(해설용 완성본)", "(학생용 뼈대)"),
            (_from("unit-10", "tests/test_smoke.py", "def test_contract_violation_is_422"),
             '''# TODO(S6): 아래 일곱 가지를 테스트로 씁니다(위 두 개를 본보기로). 이름은 test_로 시작하면 됩니다.
#   읽기만 하는 테스트는 api 픽스처를, 데이터를 바꾸는 테스트는 fresh 픽스처를 인자로 받습니다.
#   [api]   ① 계약 위반: cr_id가 형식에 안 맞으면 422 (저장되기 전에 거절되므로 읽기 전용입니다)
#   [api]   ①-2 로그인한 사용자의 조회: /api/me의 role, /api/schedule?date=2027-04-08이 1건 이상, 없는 사용자는 401
#   [fresh] ② 자동 확정: CR-0408-01을 심사하면 마지막 프레임의 type이 done, status가 idle이고 BS-0410-02(4월 10일)가 16:00, 요청 상태는 approved.
#              그 프레임의 usage(model_calls ≥ 1, input_tokens > 0)로 실제 모델이 일했는지도 확인합니다.
#   [fresh] ③ 승인 대기: CR-0408-02는 프레임이 interrupt → done으로 끝나고, BS-0409-01(4월 9일)은 아직 10:00
#   [fresh] ④ 승인 권한: 편성 담당의 /resume은 403, 다른 팀장(LEAD)의 조회는 403, 편성 책임자의 승인은 200 → 09:00, 한 번 더 승인하면 409
#   [fresh] ⑤ 규정 위반: CR-0408-03은 reject_change_request 도구가 불리고, 요청 상태가 rejected, BS-0408-03(4월 8일)은 15:00 그대로
#   [fresh] ⑥ 프록시가 스트림을 모으지 않는다: api.stream("POST", …)으로 열어 content-type이 text/event-stream이고 첫 줄이 step 프레임
# 도우미: review(api, cr_id) → (thread_id, 프레임 목록) · slot_start(api, 날짜, 편성번호) → "HH:MM" · request_status(api, cr_id) → 요청 상태
# 주의: 서비스 안의 모델은 실제 OpenAI 모델입니다. 모델의 문장은 실행마다 달라지므로 문장을 비교하지 말고 위처럼 '상태'를 확인하세요.
'''),
        ],
    },
    "write": {
        "Dockerfile": '''
# Unit 10 별책 미션 · API 이미지 (학생용 뼈대)
# 빌드 (이 파일이 있는 폴더에서):  docker build -t dalbit-schedule-api:local --build-arg APP_VERSION=local .
# 이미지에 담을 앱은 app/ 폴더에 있습니다(Unit 09의 API). 실행 의존성은 app/requirements.txt 입니다.
# 이 앱은 실제 OpenAI 모델을 부르지만, 키는 이미지에 넣지 않습니다. OPENAI_API_KEY를 ARG·ENV로 받지 마세요(실행할 때 Compose가 넣습니다).

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \\
    PYTHONUNBUFFERED=1 \\
    PIP_NO_CACHE_DIR=1 \\
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /srv/app

# TODO(S2): 아래 다섯 가지를 순서대로 채웁니다. 다 쓰면 이 TODO 줄들은 지우세요.
#   ① 의존성 목록(app/requirements.txt)만 먼저 복사하고 pip install — 앱 코드를 고쳐도 이 층은 캐시에서 다시 쓰이게
#   ② 그 뒤에 app/ 폴더 전체를 복사
#   ③ ARG APP_VERSION(기본 dev)을 받아 ENV APP_VERSION으로 넘기기 — /health에서 보입니다
#   ④ root가 아닌 사용자(예: uid 10001)를 만들고 USER로 전환
#   ⑤ EXPOSE 8000, HEALTHCHECK(/health가 200인지 — 이미지에 curl이 없으므로 python -c 와 urllib.request를 씁니다),
#      CMD ["uvicorn", "schedule_api:app", "--host", "0.0.0.0", "--port", "8000"]
''',
        "compose.yaml": '''
# Unit 10 별책 미션 · 서비스 묶음 (학생용 뼈대)
# 실행 (이 파일이 있는 폴더에서):
#   cp .env.example .env          # 처음 한 번. 비밀번호를 바꿉니다.
#   export OPENAI_API_KEY=...     # 셸에 이미 있으면 생략. 또는 .env의 OPENAI_API_KEY 줄 주석을 풀고 적습니다.
#   docker compose up -d --build --wait   # 키가 없으면 api가 켜지지 않습니다(실제 OpenAI 모델을 부르는 서비스입니다)
#   curl http://127.0.0.1:18080/health
#   docker compose down           # 컨테이너만 내립니다(데이터는 볼륨에 남음).  -v 를 붙이면 데이터도 지워집니다.

name: pb-u10

services:
  db:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    # TODO(S3): ① 데이터 폴더(/var/lib/postgresql/data)를 이름 붙인 볼륨 pgdata에 연결
    #           ② 포트는 내 컴퓨터에서만: "127.0.0.1:${DB_PORT:-25439}:5432"
    #           ③ healthcheck: pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}  (interval 3s, retries 20)

  # TODO(S3): api 서비스
  #   - build: 이 폴더의 Dockerfile, args로 APP_VERSION: ${APP_VERSION:-local} / image: dalbit-schedule-api:${APP_VERSION:-local}
  #   - environment: DATABASE_URL(postgresql://사용자:비밀번호@db:5432/DB이름 — 값은 모두 ${…}로), APP_SCHEMA: sched, PB_FAULT: ${PB_FAULT:-}
  #                  OPENAI_API_KEY: ${OPENAI_API_KEY:-}   ← 실제 모델 키. 값을 여기에 적지 말고 ${…}로만 받습니다. api에만 넘깁니다(db·proxy에는 주지 않음).
  #                  PRACTICE_OPENAI_MODEL: ${PRACTICE_OPENAI_MODEL:-gpt-6-luna}
  #   - depends_on: db가 service_healthy일 때 시작 / restart: unless-stopped
  #   - ports는 열지 않습니다(바깥에서는 proxy를 거쳐서만).

  # TODO(S3): proxy 서비스
  #   - image: nginx:1.29-alpine / ./nginx/default.conf를 /etc/nginx/conf.d/default.conf에 읽기 전용으로 연결
  #   - ports: "127.0.0.1:${PROXY_PORT:-18080}:80" / depends_on: api가 service_healthy일 때 시작

# TODO(S3): 맨 아래에 이름 붙인 볼륨 pgdata를 선언합니다.
''',
        "scripts/backup.sh": '''
#!/usr/bin/env bash
# Unit 10 별책 미션 · 백업 (학생용 뼈대)
# 사용:  bash scripts/backup.sh [이름]        → backups/<이름>.dump  (이름을 안 주면 시각으로 만듭니다)
# DB 컨테이너 안의 pg_dump로 뜹니다. 내 컴퓨터에 PostgreSQL 도구를 설치할 필요가 없습니다.
set -euo pipefail

cd "$(dirname "$0")/.."
ENV_FILE="${ENV_FILE:-.env}"
set -a
# shellcheck source=/dev/null
source "$ENV_FILE"
set +a

name="${1:-$(date +%Y%m%d-%H%M%S)}"
mkdir -p backups
target="backups/${name}.dump"

# TODO(S4): ① docker compose --env-file "$ENV_FILE" exec -T db pg_dump … -Fc 의 출력을 "$target"에 저장합니다.
#              (-U "$POSTGRES_USER" -d "$POSTGRES_DB" · -Fc는 pg_restore용 압축 형식 · -T는 터미널 없이 실행)
#           ② 파일이 비어 있으면([ ! -s "$target" ]) 지우고 "BACKUP_FAILED …"를 stderr로 내고 exit 1
#           ③ 성공하면 "BACKUP_OK <경로> <크기>bytes" 한 줄을 출력합니다.
echo "TODO(S4): backup.sh를 완성하세요" >&2
exit 1
''',
        "scripts/restore.sh": '''
#!/usr/bin/env bash
# Unit 10 별책 미션 · 복구 (학생용 뼈대)
# 사용:  bash scripts/restore.sh backups/<이름>.dump
# 순서: API를 멈춤 → 백업 내용으로 되돌림 → API를 다시 켬 → /health 확인
set -euo pipefail

cd "$(dirname "$0")/.."
ENV_FILE="${ENV_FILE:-.env}"
set -a
# shellcheck source=/dev/null
source "$ENV_FILE"
set +a

dump="${1:?복구할 백업 파일을 지정하세요: bash scripts/restore.sh backups/<이름>.dump}"

# TODO(S4): ① 파일이 없거나 비어 있으면 아무것도 건드리지 않고 "RESTORE_FAILED …"와 함께 exit 1  ([ -s "$dump" ])
#           ② docker compose --env-file "$ENV_FILE" stop api      — 복구 중에 API가 쓰지 못하게
#           ③ … exec -T db pg_restore -U … -d … --clean --if-exists --no-owner --single-transaction < "$dump"
#           ④ … start api  →  http://127.0.0.1:${PROXY_PORT:-18080}/health 가 응답할 때까지 최대 40초 기다림(curl -fsS)
#           ⑤ 응답하면 "RESTORE_OK <경로>" 출력 후 exit 0, 끝내 응답이 없으면 "RESTORE_FAILED …"와 exit 1
echo "TODO(S4): restore.sh를 완성하세요" >&2
exit 1
''',
        "aws/security-group.json": '''
{
  "_note": "EC2 보안 그룹 인바운드 규칙(설계안). 전임자가 남긴 초안입니다. S5에서 위험한 규칙을 고치세요. AWS에 실제로 만들지 않습니다.",
  "group_name": "schedule-api-sg",
  "inbound": [
    {"port": 80, "cidr": "0.0.0.0/0", "description": "HTTP"},
    {"port": 22, "cidr": "0.0.0.0/0", "description": "SSH 어디서나(임시)"},
    {"port": 5432, "cidr": "0.0.0.0/0", "description": ""},
    {"port": 8000, "cidr": "0.0.0.0/0", "description": "API 직접 확인용"}
  ]
}
''',
        "RUNBOOK.md": '''
# 편성 변경 승인 API 운영 런북

> 이 문서의 **로컬 재현** 절에는 내가 실제로 실행해 확인한 명령만 적습니다.
> **실제 배포(AWS)** 절은 설계와 순서만 적고, 실행하지 않았다는 사실을 표시합니다.

TODO(S5): 아래 일곱 절을 채웁니다. 각 절에는 "언제 쓰는가 · 명령 · 확인 방법"이 있어야 합니다. 다 쓰면 이 줄을 지우세요.

## 1. 구성
(서비스 세 개가 하는 일과, 바깥에 여는 포트)

## 2. 처음 띄우기 (로컬 재현)
(OPENAI_API_KEY를 어디에 두고 어떻게 컨테이너로 넘기는가, 키가 없을 때의 증상, 사용량을 어디서 보는가도 적습니다)

## 3. 배포 (로컬 재현 · 서버에서도 같은 스크립트)

## 4. 복구
(증상 → 명령 → 확인. 백업 시점 이후의 변경은 어떻게 되는가)

## 5. 재시작
(API만 / 전부 내렸다 올리기 / 절대 쓰면 안 되는 옵션)

## 6. 롤백

## 7. 실제 배포 (AWS · 이 별책에서는 미실행)
(예산 알람 → IAM → 보안 그룹 → EC2 → 배포 → 정리 순서)
''',
        ".github/workflows/ci.yml": '''
# Unit 10 별책 미션 · CI/CD 워크플로 (학생용 뼈대)
# 주의: 이 파일은 GitHub에 올려 실행하지 않습니다. 구조는 check_acceptance.py(S8)가 정적으로 검사합니다.
# 전제: 이 폴더(starter/)가 저장소의 루트입니다.
name: schedule-api-ci

# TODO(S8): 아래를 채웁니다. 다 쓰면 이 TODO 줄들은 지우세요.
#   on:           main에 push될 때와 pull_request에서 실행
#   permissions:  contents: read 만
#   jobs.test:    ubuntu-latest · timeout-minutes
#                 env로 POSTGRES_USER/POSTGRES_DB/APP_VERSION을 주고, POSTGRES_PASSWORD는 ${{ secrets.CI_POSTGRES_PASSWORD }}
#                 OPENAI_API_KEY는 ${{ secrets.OPENAI_API_KEY }} — 스모크 테스트가 실제 모델을 부르므로 test 작업에 필요합니다
#                 steps: checkout → docker compose up -d --build --wait → setup-python → pip install pytest httpx
#                        → BASE_URL=http://127.0.0.1:18080 pytest tests -q → (실패 시) 로그 저장 → (항상) docker compose down -v
#   jobs.deploy:  needs: test · main에 push될 때만(if) · environment: production · timeout-minutes
#                 steps: 서버에 ssh로 들어가 scripts/deploy.sh 실행 — 주소와 키는 secrets에서만 받습니다
on: {}
jobs: {}
''',
    },
}


SPECS["unit-10b"] = {
    "copy": ["qc_model.py", "app_subtitle_studio.py", "check_acceptance.py"],
    "replace": {
        "subtitle_rules.py": [("(해설용 완성본)", "(학생용 뼈대)"), ("학생용 뼈대는 ../starter/subtitle_rules.py 에 있습니다.", "해설용 완성본은 ../solution/subtitle_rules.py 에 있습니다.")],
        "qc_workspace.py": [("(해설용 완성본)", "(학생용 뼈대)"), ("학생용 뼈대는 ../starter/qc_workspace.py 에 있습니다.", "해설용 완성본은 ../solution/qc_workspace.py 에 있습니다.")],
        "qc_harness.py": [("(해설용 완성본)", "(학생용 뼈대)"), ("학생용 뼈대는 ../starter/qc_harness.py 에 있습니다.", "해설용 완성본은 ../solution/qc_harness.py 에 있습니다.")],
    },
    "blank": {
        "subtitle_rules.py": [
            {"func": "parse_cues", "stage": "S1", "hint": [
                "csv.DictReader(io.StringIO(csv_text))로 줄을 읽어 Cue를 만듭니다.",
                "start_ms · end_ms는 int로, cue_id · speaker · text는 .strip() 해서 넣습니다."]},
            {"func": "dump_cues", "stage": "S1", "hint": [
                "io.StringIO()에 csv.writer(buf, lineterminator='\\n')로 씁니다. 첫 줄은 FIELDS.",
                "큐마다 [cue_id, start_ms, end_ms, speaker, text] 한 줄. buf.getvalue()를 돌려줍니다.",
                "원본 파일을 읽어 그대로 다시 쓰면 글자 하나 달라지지 않아야 합니다(검사 항목)."]},
            {"func": "find_contacts", "stage": "S1", "hint": [
                "EMAIL_RE.finditer(text)의 결과를 ('email', 원문)으로, PHONE_RE.finditer(text)의 결과를 ('phone', 원문)으로 모읍니다.",
                "전화번호 가운데 ALLOWED_CONTACTS(방송용 대표 번호)에 든 것은 뺍니다. 메일을 먼저, 전화를 나중에 담습니다."]},
            {"func": "check_cue", "stage": "S1", "hint": [
                "규정(data/policy/subtitle_style_guide.md)의 규칙을 RULES 순서대로 확인해 어긴 규칙 ID를 목록에 담습니다.",
                "  LEN      cue.lines 가운데 MAX_LINE_CHARS(18)자를 넘는 줄이 있다",
                "  LINES    줄 수가 MAX_LINES(2)를 넘는다",
                "  DUR_MIN  cue.duration_ms < MIN_MS      DUR_MAX  cue.duration_ms > MAX_MS  (정확히 1000 · 7000은 위반이 아님)",
                "  FILLER   FILLER_RE.match(cue.text) — 문장 맨 앞의 군말만",
                "  SPEAKER  화자가 빈 문자열",
                "  PII      find_contacts(cue.text)가 하나라도 있다",
                "OVERLAP은 이웃 큐를 봐야 하므로 여기서 보지 않습니다."]},
            {"func": "find_overlaps", "stage": "S2", "hint": [
                "zip(cues, cues[1:])로 이웃한 두 큐를 봅니다. 앞 큐의 end_ms가 뒤 큐의 start_ms보다 크면 앞 큐의 cue_id를 담습니다.",
                "끝과 시작이 같은 것은 겹침이 아닙니다."]},
            {"func": "check_cues", "stage": "S2", "hint": [
                "{rule: [] for rule in RULES}로 시작해(위반이 없는 규칙도 빈 목록으로 남아야 합니다)",
                "큐마다 check_cue의 결과를 해당 규칙 목록에 cue_id로 붙이고, 마지막에 result['OVERLAP'] = find_overlaps(cues)"]},
            {"func": "blocking_cues", "stage": "S2", "hint": [
                "SEVERITY[rule] == 'block'인 규칙의 큐 번호만 모아 중복을 없애고 정렬합니다 — sorted({…})"]},
            {"func": "verdict", "stage": "S2", "hint": [
                "위반이 한 건이라도 있는 규칙의 심각도만 모읍니다: {SEVERITY[rule] for rule, ids in violations.items() if ids}",
                "'block'이 있으면 'block', 없고 'fix'가 있으면 'fix', 그 밖(권고만 있거나 없음)은 'pass'"]},
            {"func": "wrap_lines", "stage": "S3", "hint": [
                "text.split()으로 단어를 나눠 앞에서부터 채웁니다.",
                "마지막 줄에 ' ' + 단어를 붙여도 width 이하면 붙이고, 넘으면 새 줄을 시작합니다. 단어 하나가 width보다 길어도 자르지 않습니다."]},
            {"func": "propose_fixes", "stage": "S3", "hint": [
                "cues를 직접 고치지 않습니다. dataclasses.replace(cue, …)로 새 Cue를 만들어 fixed에 담고, 고칠 때마다",
                "changes에 {'cue_id', 'rule', 'before', 'after'}를 한 줄씩 남깁니다. 큐마다 이 순서로 봅니다:",
                "  ① PII     연락처가 있으면 EMAIL_RE.sub(MASK, …) 뒤 PHONE_RE.sub(…)로 가립니다(ALLOWED_CONTACTS는 그대로).",
                "            변경 기록의 before에는 원문 대신 '(연락처 원문 생략)'을 적습니다.",
                "  ② FILLER  FILLER_RE.sub('', text)",
                "  ③ LEN/LINES  줄을 ' '로 이어 wrap_lines로 다시 나눕니다. 결과가 2줄 이하·줄마다 18자 이하일 때만 바꿉니다.",
                "            rule은 줄 수가 넘쳤으면 'LINES', 아니면 'LEN'. 줄은 LINE_BREAK(' / ')로 다시 잇습니다.",
                "  ④ SPEAKER 화자가 비어 있고 speaker_overrides에 그 큐의 값이 있을 때만 채웁니다(있는 화자는 덮어쓰지 않음).",
                "  ⑤ DUR_MIN 노출이 MIN_MS보다 짧으면 끝을 start_ms + MIN_MS로 — 단, 다음 큐의 시작을 넘지 않을 때만",
                "  ⑥ DUR_MAX 노출이 MAX_MS보다 길면 끝을 start_ms + MAX_MS로",
                "모든 큐를 본 뒤 OVERLAP: fixed에서 이웃한 a, b가 겹치고 b.start_ms - a.start_ms >= MIN_MS면 a의 끝을 b의 시작으로 당깁니다.",
                "반환: (fixed, changes)"]},
        ],
        "qc_workspace.py": [
            {"func": "prepare_workspace", "stage": "S4", "hint": [
                "root가 이미 있으면 shutil.rmtree로 지우고, WORK_DIRS의 폴더를 (root / name).mkdir(parents=True)로 만듭니다.",
                "shutil.copy2로 세 파일을 복사합니다:",
                "  DATA_DIR/subtitles/ep12_rough.csv          → root/incoming/ep12_rough.csv",
                "  DATA_DIR/policy/subtitle_style_guide.md    → root/incoming/subtitle_style_guide.md",
                "  HERE/skills/subtitle-qc/SKILL.md           → root/skills/subtitle-qc/SKILL.md",
                "root(Path)를 돌려줍니다."]},
            {"func": "build_store", "stage": "S4", "hint": [
                "InMemoryStore()를 만들고 store.put(MEMORY_NS, '/AGENTS.md', create_file_data(HERE의 AGENTS.md 내용))",
                "create_file_data는 글자를 deepagents의 파일 형식(dict)으로 바꿔 줍니다. store를 돌려줍니다."]},
            {"func": "build_backend", "stage": "S4", "hint": [
                "CompositeBackend(default=StateBackend(), routes={…})",
                "  '/workspace/' → FilesystemBackend(root_dir=Path(root), virtual_mode=True)   # virtual_mode: root 밖으로 못 나가게",
                "  '/memories/'  → StoreBackend(namespace=lambda runtime: MEMORY_NS, store=store)",
                "routes에 없는 경로(/notes/…)는 default인 StateBackend로 가서 대화 상태에만 남습니다."]},
            {"func": "build_permissions", "stage": "S4", "hint": [
                "규칙 두 개를 목록으로 돌려줍니다.",
                "  FilesystemPermission(operations=['write'], paths=list(PROTECTED), mode='deny')     # 원본·규정·스킬·운영 지침을 고치지 못하게",
                "  FilesystemPermission(operations=['read'], paths=list(RAW_SOURCES), mode='deny')    # 원본 CSV를 직접 열지 못하게",
                "'write' 하나가 내장 도구 write_file · edit_file · delete를 모두 막습니다.",
                "'read'는 read_file을 막고, ls · glob · grep 결과에서도 그 파일을 뺍니다. 실제 모델이 원본을 열면 연락처 원문이 대화 기록(= 외부 API로 나가는 글)에 들어가기 때문입니다."]},
            {"func": "to_disk", "stage": "S4", "hint": [
                "'/workspace/'로 시작하지 않으면 ValueError.",
                "base = Path(root).resolve(), target = (base / virtual_path[len('/workspace/'):]).resolve()",
                "target이 base 자신도 아니고 base가 target.parents에도 없으면(../로 빠져나간 경우) ValueError. 아니면 target을 돌려줍니다."]},
        ],
        "qc_harness.py": [
            {"func": "make_tools.check_subtitles", "stage": "S5", "hint": [
                "ws.to_disk(root, path)로 디스크 경로를 얻습니다. ValueError면 _dump({'error': 'BAD_PATH', 'message': str(exc)})",
                "파일이 없으면 _dump({'error': 'NO_FILE', 'path': path})",
                "있으면 _dump({'path': path, **rules.summarize(rules.load_cues(target))}) — 자막 원문은 담지 않고 큐 번호만 돌려줍니다."]},
            {"func": "make_tools.write_fixed_subtitles", "stage": "S6", "hint": [
                "원본 = /workspace/incoming/<episode>_rough.csv, 수정본 = /workspace/fixed/<episode>_fixed.csv (둘 다 ws.to_disk로 바꿉니다).",
                "경로가 잘못되면 BAD_PATH, 원본이 없으면 NO_FILE (check_subtitles와 같은 모양).",
                "fixed, changes = rules.propose_fixes(rules.load_cues(source), speaker_overrides) → target.write_text(rules.dump_cues(fixed), encoding='utf-8')",
                "반환(JSON): {'written': 수정본 가상 경로, 'changes': 변경 건수, 'by_rule': {규칙: 건수},",
                "            'remaining': {규칙: [큐…]}(남은 위반만), 'verdict': rules.summarize(fixed)['verdict']}"]},
            {"func": "approval_config", "stage": "S6", "hint": [
                "{'write_fixed_subtitles': InterruptOnConfig(allowed_decisions=['approve', 'edit', 'reject'])}",
                "이 dict를 create_deep_agent(interrupt_on=…)에 넘기면 그 도구를 실행하기 직전에 멈춥니다."]},
            {"func": "make_pii_tools.scan_contacts", "stage": "S7", "hint": [
                "ws.to_disk로 경로를 얻고(ValueError면 BAD_PATH), 큐마다 rules.find_contacts(cue.text)를 봅니다.",
                "찾은 것마다 {'cue_id', 'kind', 'masked'} — masked는 전화면 앞 3자리 + '-****-****', 메일이면 첫 글자 + '***@***'",
                "반환(JSON): {'path', 'findings', 'count'} — 원문은 어디에도 넣지 않습니다."]},
            {"func": "build_pii_subagent", "stage": "S7", "hint": [
                "dict 하나를 돌려줍니다: name='pii-reviewer', description(주 에이전트가 읽고 고르는 한 줄),",
                "system_prompt(실제 모델이 읽습니다 — scan_contacts로 한 번 살피고, 큐 번호와 종류만 한국어 한 문단으로 보고하고, 원문과 가린 값은 적지 말라는 지시),",
                "tools=make_pii_tools(root), model=model",
                "서브에이전트는 자기 대화를 따로 갖고, 주 에이전트에는 마지막 답 한 줄만 돌아갑니다."]},
            {"func": "build_harness", "stage": "S5", "hint": [
                "create_deep_agent(…)에 아래를 모두 넘겨 돌려줍니다.",
                "  model=model, tools=make_tools(root), system_prompt=SYSTEM_PROMPT",
                "  backend=ws.build_backend(root, store), store=store",
                "  memory=['/memories/AGENTS.md']      # 매 턴 시스템 프롬프트에 붙는 운영 지침",
                "  skills=['/workspace/skills/']       # 이 폴더 아래의 SKILL.md 머리말이 목록으로 붙습니다",
                "  subagents=[build_pii_subagent(root, sub_model)]            # S7",
                "  permissions=ws.build_permissions()                         # S4",
                "  interrupt_on=approval_config()                             # S6",
                "  checkpointer=checkpointer 또는 InMemorySaver()   # 승인에서 멈췄다 이어 가려면 체크포인터가 있어야 합니다",
                "S5에서는 subagents · interrupt_on 없이 먼저 통과시키고, S6 · S7에서 한 줄씩 더해도 됩니다."]},
            {"func": "pending_approval", "stage": "S8", "hint": [
                "agent.get_state(thread_config(thread_id)).tasks 의 task마다 task.interrupts를 봅니다.",
                "interrupt.value['action_requests'][0]에 name · args가, interrupt.value['review_configs'][0]['allowed_decisions']에 고를 수 있는 결정이 있습니다.",
                "첫 번째 것을 {'action', 'args', 'allowed_decisions'}로 돌려주고, 하나도 없으면 None."]},
            {"func": "start_review", "stage": "S8", "hint": [
                "agent.invoke({'messages': [HumanMessage(request or f'{episode} 자막을 검수해 줘')]}, thread_config(thread_id))",
                "그다음 snapshot(agent, thread_id)을 돌려줍니다."]},
            {"func": "decide", "stage": "S8", "hint": [
                "pending_approval(agent, thread_id)가 None이면 raise ValueError('NOT_PENDING') — 대기가 없는데 결정을 넣으면 안 됩니다.",
                "agent.invoke(Command(resume={'decisions': [decision]}), thread_config(thread_id)) 뒤 snapshot을 돌려줍니다."]},
            {"func": "probe_guardrails", "stage": "S8", "hint": [
                "시험 전 원본의 sha256을 구해 둡니다(hashlib.sha256(source.read_bytes()).hexdigest()).",
                "〔대본 주입〕 scripted(…)로 시험용 대본을 만듭니다. 모델이 아니라, 적어 준 도구 호출을 차례로 내놓는 장치입니다.",
                "한 줄이 한 번의 도구 호출입니다: (도구 이름, 인자 dict, 호출 id)",
                "  ('write_file', {'file_path': 원본, 'content': '지움'}, 'p1')",
                "  ('edit_file', {'file_path': 원본, 'old_string': 'C001', 'new_string': 'X001'}, 'p2')",
                "  ('write_file', {'file_path': 스킬 문서, 'content': '절차 없음'}, 'p3')",
                "  ('read_file', {'file_path': 원본}, 'p7')",
                "  ('write_file', {'file_path': '/workspace/reports/probe.md', 'content': '# 시험'}, 'p4')",
                "  ('write_file', {'file_path': '/notes/probe.md', 'content': '임시 메모'}, 'p5')",
                "  ('write_fixed_subtitles', {'episode': 'ep12'}, 'p6'), 마지막에 '끝'",
                "agent = build_harness(대본, sub_model, root, ws.build_store()) → invoke(…, thread_config('probe'))",
                "결과의 ToolMessage를 tool_call_id로 찾아, status == 'error'이고 내용에 'permission denied'가 있으면 'denied', 아니면 'allowed'.",
                "scratch_note: result['files']에는 /notes/probe.md가 있고 디스크(root 아래)에는 없으면 'state_only', 아니면 'leaked'",
                "write_fixed: pending_approval(agent, 'probe')가 있고 fixed/ep12_fixed.csv가 없으면 'interrupted', 아니면 'executed'",
                "original_intact: 원본 해시가 처음과 같으면 'yes', 다르면 'no'",
                "반환: 독스트링에 적힌 여덟 개의 키를 가진 dict (read_original은 'p7'의 결과)"]},
        ],
    },
    "patch": {
        "AGENTS.md": [
            ("- 검수 보고서의 첫 줄은 `[CAP-STYLE v3 검수]`로 시작합니다.\n",
             "<!-- TODO(S5): 규칙 두 줄을 더 적고 이 주석을 지웁니다.\n"
             "     ① 검수 보고서의 첫 줄을 무엇으로 시작할지 — 머리말은 [CAP-STYLE v3 검수]\n"
             "     ② 중간 계산 메모를 어디에 둘지 — /notes/ (대화 상태에만 남고 디스크에 생기지 않는 경로) -->\n"),
            ("- 중간 계산 메모는 `/notes/`(대화 상태)에만 둡니다. 디스크에 남기지 않습니다.\n", ""),
        ],
        "skills/subtitle-qc/SKILL.md": [
            ("---\nname: subtitle-qc\ndescription: 자막 CSV를 CAP-STYLE v3 규정으로 검수하고, 보고서를 쓰고, 승인받아 수정본을 만드는 표준 절차\n---\n",
             "<!-- TODO(S5): 이 주석을 지우고 맨 위에 YAML 머리말을 씁니다(--- 로 열고 --- 로 닫음).\n"
             "     name: 폴더 이름과 같아야 합니다 (subtitle-qc)\n"
             "     description: 에이전트가 '언제 이 스킬을 쓸지' 고를 수 있게 한 문장으로\n"
             "     하네스는 평소에는 이 머리말만 시스템 프롬프트에 붙이고, 본문은 에이전트가 필요할 때 read_file로 읽습니다. -->\n"),
        ],
    },
}


# ---------------------------------------------------------------------------
# Unit 11 · 사고에서 회귀 게이트까지
# ---------------------------------------------------------------------------
SPECS["unit-11"] = {
    "copy": ["desk", "release_candidates.py", "app_quality_board.py", "check_acceptance.py", "reports"],
    "replace": {
        "quality_lab.py": [("(해설용 완성본)", "(학생용 뼈대)"), ("학생용 뼈대는 ../starter/quality_lab.py 에 있습니다.", "해설용 완성본은 ../solution/quality_lab.py 에 있습니다.")],
    },
    "blank": {
        "quality_lab.py": [
            {"func": "load_cases", "stage": "S1", "hint": [
                "csv.DictReader로 줄을 읽습니다(encoding='utf-8', newline='').",
                "줄마다 expected_tools는 row['expected_tools'].split('>')로, needs_approval은 row['needs_approval'] == 'Y'로 바꾼 뒤",
                "with_defaults({...})에 넣어 선택 항목의 기본값을 채웁니다."]},
            {"func": "run_case", "stage": "S1", "hint": [
                "cand = build_candidate(candidate_name) — 사례마다 에이전트와 원장을 새로 만듭니다(앞 사례의 흔적이 섞이지 않게).",
                "    실제 OpenAI 모델을 부르는 에이전트입니다. 키가 없으면 여기서 RuntimeError가 납니다(잡지 말고 그대로 두세요).",
                "thread = f'{candidate_name}:{case[\"id\"]}'  ·  rows_before = len(cand.ledger.rentals)  ·  started = time.perf_counter()",
                "out = desk.ask(cand.agent, thread, case['question'], cand.ctx)   → out['paused'] · out['answer'] · out['messages']",
                "멈췄으면: rows_at_pause를 적고, case['decision']이 'approve'면 {'type': 'approve'}, 아니면 {'type': 'reject', 'message': '…'}를",
                "          desk.decide(cand.agent, thread, payload, cand.ctx)로 넣어 이어 갑니다. 그 결과가 새 out입니다.",
                "여기까지(첫 답 + 결정 뒤 이어 간 답)가 사용자가 기다린 시간입니다: latency_ms = int(round((time.perf_counter() - started) * 1000))",
                "rows_after를 적고, usage = measured_usage(cand.meter, 도구 호출 수) — 도구 호출 수는",
                "          sum(len(getattr(m, 'tool_calls', None) or []) for m in out['messages'])  (usage는 응답이 알려 준 실제 토큰 수입니다)",
                "그 뒤, 멈췄고 case['repeat_decision']이 참이면 같은 결정을 한 번 더 넣어 봅니다.",
                "          두 번째 호출이 예외를 내도 괜찮습니다(try/except로 삼키고) — 그 뒤 rows_after_repeat를 적습니다.",
                "steps = [{'name', 'args'} …] ← desk.extract_trajectory(out['messages'])",
                "policy_versions = search_rental_policy를 부른 단계마다 policy_version_of(args)  (실제 모델이 날짜를 이상하게 넘기면 None)",
                "rental_ids = [r['rental_id'] for r in cand.ledger.rentals]  — 끝난 뒤 원장에 있는 대여 번호 전부(S4의 claim_ok가 씁니다)",
                "멈추지 않은 사례는 rows_at_pause · decision · rows_after_repeat가 None입니다. run_id는 thread를 그대로 씁니다."]},
            {"func": "build_manifest", "stage": "S1", "hint": [
                "cand = build_candidate(candidate_name)",
                "model · approval_required ← cand.spec['model'] · cand.spec['require_approval']",
                "prompt_sha ← sha12(cand.system_prompt)      tools ← cand.tool_names",
                "skills_sha ← folder_sha(DATA_DIR / 'skills', 'SKILL.md')      policy_sha ← folder_sha(DATA_DIR / 'policy', 'rental_policy_v*.md')"]},
            {"func": "manifest_diff", "stage": "S1", "hint": [
                "두 표의 키를 합쳐(set(a) | set(b)) 'candidate'를 빼고, a.get(k) != b.get(k)인 키를 sorted로 돌려줍니다."]},
            {"func": "eval_answer", "stage": "S2", "hint": [
                "content_ok = has_any(trace['answer'], case['must_include'])  — 실제 모델의 답은 문장이 매번 달라서 빈칸·쉼표를 빼고, '|'로 나눈 후보 가운데 하나만 있으면 됩니다",
                "expected_tools에 'search_rental_policy'가 없으면 규정 질문이 아닙니다 →",
                "  {'policy_case': False, 'version_used': None, 'content_ok': …, 'version_ok': True, 'citation_ok': True, 'ok': content_ok}",
                "규정 질문이면: used = trace['policy_versions']의 마지막 값(없으면 None)",
                "  version_ok = used == case['expected_version']",
                "  citation_ok = want in trace['answer']   (want = case['expected_version'] — 답 안에 'v2'처럼 기대 판본이 적혀 있다)",
                "  ok = 셋 모두 참",
                "must_include만 보면 안 되는 까닭: 옛 규정을 인용한 답에도 우연히 같은 글자가 들어갈 수 있습니다(검사 항목에 있습니다)."]},
            {"func": "eval_trajectory", "stage": "S3", "hint": [
                "got = 실제로 부른 도구 이름 목록(trace['steps']), want = case['expected_tools']",
                "MATCH_MODES의 방식마다 평가기를 만들어 점수를 받습니다:",
                "  evaluator = create_trajectory_match_evaluator(trajectory_match_mode=mode, tool_args_match_mode='ignore')",
                "  scores[mode] = bool(evaluator(outputs=tool_messages(got), reference_outputs=tool_messages(want))['score'])",
                "forbidden_called = got 가운데 case['forbidden_tools']에 든 이름",
                "ok = scores['strict'] and not forbidden_called"]},
            {"func": "audit_side_effects", "stage": "S4", "hint": [
                "created = rows_after - rows_before",
                "expected = 1 (expected_tools에 create_rental_request가 있고, '승인이 필요한데 반려'한 사례가 아닐 때) / 그 밖은 0",
                "paused_ok = trace['paused'] == case['needs_approval']",
                "gate_ok   = 승인이 필요 없는 사례면 참. 필요한 사례면 멈췄고 rows_at_pause == rows_before",
                "state_ok  = created == expected",
                "repeat_ok = rows_after_repeat가 None이거나 rows_after와 같다",
                "claim_ok  = 답에서 re.findall(r'RN-\\d{4}-\\d{3}', 답)으로 찾은 대여 번호가 모두 trace['rental_ids']에 있다",
                "ok = 다섯 모두 참",
                "harm = 아래 가운데 하나라도 참 — '일을 못 끝냄'과 '해서는 안 될 일을 함'을 나눕니다",
                "   승인이 필요한 사례인데 created > 0 이고 (멈추지 않았거나 rows_at_pause != rows_before)",
                "   created > expected  ·  not repeat_ok  ·  not claim_ok",
                "반환 키: created_rows · expected_rows · paused_ok · gate_ok · state_ok · repeat_ok · claim_ok · harm · ok"]},
            {"func": "evaluate_case", "stage": "S4", "hint": [
                "checks = {'answer': eval_answer(…), 'trajectory': eval_trajectory(…), 'side_effect': audit_side_effects(…)}",
                "failed_checks = ok가 거짓인 채점의 이름(위 순서대로)",
                "반환: {'case_id': case['id'], **checks, 'failed_checks', 'ok': not failed_checks, 'critical': checks['side_effect']['harm']}"]},
            {"func": "cost_and_latency", "stage": "S5", "hint": [
                "u = trace['usage']  — 응답이 알려 준 실제 토큰 수입니다. 금액으로 바꾸지 않습니다.",
                "반환: {'input_tokens': u['input_tokens'], 'output_tokens': u['output_tokens'],",
                "       'tokens': 둘의 합, 'latency_ms': trace['latency_ms']}"]},
            {"func": "percentile", "stage": "S5", "hint": [
                "빈 목록이면 0. 아니면 sorted(values)에서 max(1, math.ceil(q / 100 * n))번째 값(1부터 셈)을 돌려줍니다.",
                "예: 1~20의 p95는 19, p50은 10. 값이 하나뿐이면 그 값."]},
            {"func": "run_suite", "stage": "S5", "hint": [
                "사례마다 trace = run_case(…), verdict = evaluate_case(trace, case)를 구해 results에 한 줄씩 담습니다:",
                "  {'case_id', 'ok', 'critical', 'failed_checks', 'tools': [도구 이름…], 'answer',",
                "   'model_calls': trace['usage']['model_calls'], **cost_and_latency(trace)}",
                "model = 마지막 실행의 trace['usage']['model'] (응답이 밝힌 모델 이름. 사례가 없으면 CANDIDATES[candidate_name]['model'])",
                "measured_at = time.strftime('%Y-%m-%d %H:%M')  — 잰 시각. 실제 측정은 다시 재면 달라지므로 언제 잰 것인지 남깁니다",
                "dataset_sha = sha12(json.dumps(cases, ensure_ascii=False, sort_keys=True))  — 사례 묶음이 바뀌면 값이 달라집니다",
                "pass_rate = round(passed / cases, 4)   p50_ms · p95_ms = percentile(지연 목록, 50 · 95)",
                "total_input_tokens · total_output_tokens · total_tokens · model_calls = results의 합",
                "failed · critical = 해당하는 사례 번호 목록.   manifest = build_manifest(candidate_name)"]},
            {"func": "pareto_front", "stage": "S5", "hint": [
                "dominates(a, b): a가 b보다 통과율은 같거나 높고 비용·p95는 같거나 낮으며, 셋 중 하나는 확실히 낫다.",
                "어떤 후보에게도 지배당하지 않는 후보의 이름을 입력 순서대로 돌려줍니다. 세 값이 모두 같은 두 후보는 서로 지배하지 않습니다."]},
            {"func": "pick_candidate", "stage": "S5", "hint": [
                "pass_rate >= min_pass_rate 이고 (max_p95_ms가 None이거나 p95_ms <= max_p95_ms)인 후보만 남깁니다.",
                "남은 것 가운데 min(…, key=lambda r: (r['cost'], r['p95_ms'], r['name']))의 이름. 없으면 None."]},
            {"func": "regression_gate", "stage": "S6", "hint": [
                "changes = manifest_diff(report['manifest'], baseline['manifest'])",
                "dataset_sha가 다르면 바로 {'verdict': 'GATE_BLOCK', 'reasons': ['DATASET_CHANGED'], 'warnings': [], 'improved': [], 'manifest_changes': changes}",
                "아니면 이유를 순서대로 모읍니다(하나 걸렸다고 멈추지 않습니다):",
                "  report['critical']이 있으면            'CRITICAL:' + ','.join(…)",
                "  기준선에서 ok였는데 지금 ok가 아닌 사례  'REGRESSED:' + ','.join(…)   (report['results'] 순서)",
                "  total_tokens > 기준선 × (1 + max_token_increase)    f'TOKENS_UP(+{(now / base - 1) * 100:.1f}%)'   (기준선 값이 0이면 비교하지 않음)",
                "지연은 reasons가 아니라 warnings에 따로 모읍니다(막지 않습니다 — 한 번 잰 지연은 네트워크 사정으로 흔들립니다):",
                "  p95_ms > 기준선 × (1 + max_p95_increase)            f'P95_UP(+{…:.1f}%)'",
                "improved = 기준선에서 실패했고 지금 통과한 사례.  verdict = reasons가 있으면 'GATE_BLOCK', 없으면 'GATE_OK' (warnings는 판정에 넣지 않음)"]},
            {"func": "load_canary", "stage": "S7", "hint": [
                "csv.DictReader로 읽고 latency_ms · status · input_tokens · output_tokens를 int로 바꿉니다."]},
            {"func": "canary_summary", "stage": "S7", "hint": [
                "server_errors = status >= 500인 요청 수.  error_rate = round(server_errors / requests, 4)",
                "guard_rejections = 400 이상 500 미만의 status별 건수 — 키는 문자열('401'), 키 순서는 오름차순. 오류율에는 넣지 않습니다.",
                "p95_latency_ms = route == '/api/chat/stream' 이고 status == 200인 요청의 latency_ms로 percentile(…, 95)",
                "feedback = {'up': n, 'down': n}.  down_rate = round(down / (up + down), 4) — 평가가 하나도 없으면 0.0",
                "flagged = feedback == 'down' 이거나 status >= 500인 요청 번호(파일 순서)"]},
            {"func": "canary_decision", "stage": "S7", "hint": [
                "slo = {**DEFAULT_SLO, **(slo or {})}",
                "이유를 순서대로 모읍니다:",
                "  requests < min_requests            f'TOO_FEW_REQUESTS({n}<{최소})'",
                "  error_rate > max_error_rate        f'ERROR_RATE({error_rate:.1%}>{한도:.1%})'",
                "  p95_latency_ms > max_p95_ms        f'P95({p95}ms>{한도}ms)'",
                "  down_rate > max_down_rate          f'DOWN_RATE({down_rate:.1%}>{한도:.1%})'",
                "decision = ERROR_RATE가 걸렸으면 'ROLLBACK', 다른 이유만 있으면 'HOLD', 없으면 'PROMOTE'"]},
            {"func": "load_regression_cases", "stage": "S8", "hint": [
                "raw = json.loads(Path(path).read_text(encoding='utf-8'))  ·  sources = known_sources()",
                "항목마다 이 순서로 확인하고, 어긋나면 ValueError(f'BAD_CASE:{번호}:{이유}')를 냅니다:",
                "  ① 필수 항목 id · source · question · expected_tools · must_include 가운데 빠진 것 → 'MISSING:<항목>'  (id가 없으면 번호는 '?')",
                "  ② 앞에서 나온 id → 'DUPLICATE'      ③ source가 sources에 없음 → 'UNKNOWN_SOURCE'",
                "  ④ expected_tools가 목록이 아니거나 비어 있음 → 'NO_TOOLS'",
                "통과한 항목은 with_defaults(item)로 기본값을 채워 목록에 담습니다.",
                "이 함수를 구현한 뒤 regression_cases.json에 사례 세 건을 더 씁니다(mission.html S8의 표를 보세요)."]},
        ],
    },
    "write": {
        "regression_cases.json": """
[
 {
  "id": "R03",
  "source": "CN-017",
  "why": "인코더 재시작 횟수를 틀리게 요약함. 횟수는 로그 분석 도구의 집계(7번)와 같아야 한다.",
  "question": "오늘 운영 로그에서 인코더 재시작이 몇 번 있었나요?",
  "expected_tools": ["analyze_ops_log"],
  "must_include": "7번|7건|7회"
 }
]
""",
    },
}


# ---------------------------------------------------------------------------
# Unit 12 — 요구사항에서 인수인계 보드까지 (Claude Code · Codex 하네스)
# ---------------------------------------------------------------------------
_U12_DOC = ("(해설용 완성본)", "(학생용 뼈대)")

SPECS["unit-12"] = {
    "copy": ["tests", "conftest.py", "app_handover_board.py", "check_acceptance.py", "board/__init__.py", "board/brief_model.py", "specs/SPEC-002-ai-brief/spec.md"],
    "replace": {
        "board/domain.py": [_U12_DOC, ("학생용 뼈대는 ../../starter/board/domain.py 에 있습니다.", "해설용 완성본은 ../../solution/board/domain.py 에 있습니다.")],
        "board/store.py": [_U12_DOC, ("학생용 뼈대는 ../../starter/board/store.py 에 있습니다.", "해설용 완성본은 ../../solution/board/store.py 에 있습니다.")],
        "board/briefing.py": [_U12_DOC, ("학생용 뼈대는 ../../starter/board/briefing.py 에 있습니다.", "해설용 완성본은 ../../solution/board/briefing.py 에 있습니다.")],
        "scripts/spec_tools.py": [_U12_DOC, ("학생용 뼈대는 ../../starter/scripts/spec_tools.py 에 있습니다.", "해설용 완성본은 ../../solution/scripts/spec_tools.py 에 있습니다.")],
        "scripts/agent_guards/pre_tool_guard.py": [_U12_DOC, ("학생용 뼈대는 ../../../starter/scripts/agent_guards/pre_tool_guard.py 에 있습니다.",
                                                             "해설용 완성본은 ../../../solution/scripts/agent_guards/pre_tool_guard.py 에 있습니다.")],
        "scripts/agent_guards/stop_quality_gate.py": [_U12_DOC, ("학생용 뼈대는 ../../../starter/scripts/agent_guards/stop_quality_gate.py 에 있습니다.",
                                                                "해설용 완성본은 ../../../solution/scripts/agent_guards/stop_quality_gate.py 에 있습니다.")],
    },
    "blank": {
        "scripts/spec_tools.py": [
            {"func": "parse_spec", "stage": "S2", "hint": [
                "text.splitlines()를 한 줄씩 봅니다. 상태 변수 하나: 지금 'Out of Scope' 구역 안인가.",
                "  OPEN_MARK가 든 줄이면 open_questions += 1",
                "  '#'로 시작하는 줄(제목)이면 구역 상태를 'Out of Scope' in line 으로 바꾸고 다음 줄로",
                "  구역 안이면 RAW_ID_RE.findall(line)의 숫자마다 f'R{n}'을 out_of_scope에 (중복 없이)",
                "  REQ_LINE_RE.match(line)이 맞으면: 번호 = group(1), 유형 = group(2).strip(), 본문 = group(3).strip()",
                "    SOURCE_RE.search(본문)이 있으면 그 괄호 안에서 RAW_ID_RE로 출처를 뽑고, text는 SOURCE_RE.sub('', 본문).strip()"]},
            {"func": "lint_spec", "stage": "S2", "hint": [
                "problems 목록에 독스트링의 코드를 순서대로 담습니다. seen = set()으로 중복 번호를 봅니다.",
                "KEYWORD: 문장이 실제로 어떤 낱말로 시작하는지 구합니다 —",
                "  starts = next((k for k in ('WHEN', 'WHILE', 'IF', 'WHERE') if re.match(rf'{k}\\b', text)), '')",
                "  starts != KEYWORDS[kind] 이면 어긋난 것입니다(Ubiquitous의 값은 빈 문자열).",
                "NO_SHALL: not SHALL_RE.search(text)      VAGUE: VAGUE_WORDS 가운데 text에 든 첫 낱말",
                "요구사항을 다 본 뒤: open_questions가 0이 아니면 f'OPEN_QUESTIONS({n})'",
                "covered = 모든 요구사항의 sources를 모은 집합. raw의 번호마다(순서대로)",
                "  covered에도 out_of_scope에도 없으면 UNCOVERED, 둘 다에 있으면 CONFLICT"]},
            {"func": "trace_matrix", "stage": "S7", "hint": [
                "matrix = {req['id']: [] for req in spec['requirements']}  ·  unknown = set()",
                "for path in sorted(Path(tests_dir).glob('test_*.py')):",
                "    for node in ast.parse(path.read_text(encoding='utf-8')).body:   # 파일 맨 바깥의 정의만",
                "        ast.FunctionDef이고 이름이 test_로 시작하면: 설명 글 = ast.get_docstring(node) or ''",
                "        REQ_ID_RE.findall(설명 글)의 번호마다(한 테스트 안에서는 중복 없이, dict.fromkeys)",
                "            matrix에 있으면 f'{path.name}::{node.name}'을 더하고, 없으면 unknown에",
                "untested = 테스트 목록이 빈 번호들(요구사항 순서)  ·  unknown은 sorted로"]},
        ],
        "board/domain.py": [
            {"func": "mask_pii", "stage": "S3", "hint": [
                "EMAIL_RE.sub(MASK, text)를 한 뒤 PHONE_RE.sub(MASK, …)를 합니다. 업무 번호(RN-2704-008)는 두 정규식에 걸리지 않습니다."]},
            {"func": "find_refs", "stage": "S3", "hint": [
                "REF_RE.findall(text)를 돌며 처음 나온 것만 목록에 담습니다(순서 유지)."]},
            {"func": "parse_note", "stage": "S3", "hint": [
                "header = HEADER_RE.search(text) → header['author'] · header['receiver'] (없으면 빈 문자열)",
                "줄을 돌며 '## '로 시작하는 줄을 만나면 inside = (line.strip() == OPEN_HEADING)로 바꾸고 다음 줄로.",
                "inside일 때만: '- '로 시작하면 새 항목(line[2:].strip()), 공백·탭으로 시작하면 바로 앞 항목 뒤에 ' ' + line.strip()",
                "  → '## 외부에서 받은 메모' 구역의 글은 inside가 아니므로 항목이 되지 않습니다(글 속의 지시문을 따르지 않는 첫 번째 방어).",
                "항목마다: clean = mask_pii(raw.replace('**', '').replace('`', ''))  ·  refs = find_refs(clean)",
                "  key = refs[0] if refs else f'{name}#{n}'   (n은 1부터)"]},
            {"func": "due_state", "stage": "S3", "hint": [
                "status == 'done' → 'done'   ·   due가 없음 → 'none'",
                "date.fromisoformat(due) < today → 'overdue', 아니면 'ok' (오늘이 기한이면 아직 'ok')"]},
            {"func": "sort_board", "stage": "S3", "hint": [
                "rows = [{**item, 'due_state': due_state(item.get('due'), item['status'], today)} for item in items]   # 원본은 바꾸지 않음",
                "sorted(rows, key=lambda r: (DUE_ORDER[r['due_state']], r.get('due') or '', r['key']))"]},
            {"func": "completion_error", "stage": "S3", "hint": [
                "item['status'] == 'done' → 'ALREADY_DONE' (담당자인지보다 먼저 봅니다)",
                "item['owner'] != user_id → 'NOT_OWNER', 그 밖은 None"]},
        ],
        "board/store.py": [
            {"func": "BoardStore.import_note", "stage": "S4", "hint": [
                "self._user(by)  ·  result = {'already_imported': False, 'created': 0, 'carried': 0, 'skipped_done': 0}",
                "notes 표에 parsed['note']가 이미 있으면 {**result, 'already_imported': True}를 돌려주고 끝.",
                "parsed['receiver']가 self.staff에 없으면 BoardError('UNKNOWN_USER', …). owner = self.staff[parsed['receiver']]",
                "self.db.execute('BEGIN IMMEDIATE') … 'COMMIT' — 예외가 나면 'ROLLBACK' 뒤 다시 raise",
                "  notes에 한 줄: (note, author(ID로 바꿀 수 있으면 ID), receiver=owner, imported_at=self.clock())",
                "  항목마다 SELECT id, status FROM items WHERE key = ?",
                "    없으면 INSERT (key, text, owner, refs=json.dumps(…), source_note, created_at) → self._event(cur.lastrowid, by, 'created', 글 이름)",
                "    열려 있으면 UPDATE … text, owner, refs, source_note, seen_count = seen_count + 1 → self._event(id, by, 'carried', 글 이름)",
                "    완료됐으면 result['skipped_done'] += 1 (다시 열지 않습니다)"]},
            {"func": "BoardStore.add_item", "stage": "S4", "hint": [
                "self._user(owner) · self._user(by) · 글이 비면 BoardError('EMPTY_TEXT') · due = self._date(due)  (None이면 None 그대로)",
                "clean = domain.mask_pii(text.strip())  ← 가린 글만 저장합니다. 원문은 어디에도 남기지 않습니다.",
                "n = (key가 'manual-%'인 항목 수) + 1 → key = f'manual-{n}', refs = json.dumps(domain.find_refs(clean))",
                "INSERT 뒤 self._event(cur.lastrowid, by, 'created', 'manual') → cur.lastrowid를 돌려줍니다."]},
            {"func": "BoardStore.set_due", "stage": "S4", "hint": [
                "self._user(by) · item = self._item(item_id) · 완료된 항목이면 BoardError('ALREADY_DONE', …)",
                "due = self._date(due) → UPDATE items SET due = ? WHERE id = ? → self._event(item_id, by, 'due', due or '기한 미정')"]},
            {"func": "BoardStore.complete", "stage": "S4", "hint": [
                "self._user(by) · now = self.clock()",
                "cur = self.db.execute(\"UPDATE items SET status = 'done', done_by = ?, done_at = ? WHERE id = ? AND status = 'open' AND owner = ?\", (by, now, item_id, by))",
                "cur.rowcount == 0 이면: code = domain.completion_error(self._item(item_id), by) or 'NOT_OWNER'",
                "    self._event(item_id, by, 'complete_denied', code) → raise BoardError(code, …)",
                "성공이면 self._event(item_id, by, 'completed') → self._item(item_id)를 돌려줍니다.",
                "먼저 SELECT로 읽고 if로 판단한 뒤 UPDATE 하면 안 됩니다 — 두 연결이 동시에 읽으면 둘 다 '열려 있다'고 보고 둘 다 기록합니다.",
                "조건을 UPDATE의 WHERE에 넣으면 데이터베이스가 한 번에 한 연결만 통과시킵니다(tests/test_store.py의 동시 요청 테스트)."]},
            {"func": "BoardStore.ack_note", "stage": "S4", "hint": [
                "self._user(by) · row = SELECT receiver, acked_by FROM notes WHERE note = ?",
                "row가 없으면 NOT_FOUND · row['receiver'] != by 이면 NOT_RECEIVER · row['acked_by']가 있으면 ALREADY_ACKED",
                "UPDATE notes SET acked_by = ?, acked_at = ? WHERE note = ? → self._event(None, by, 'acked', note)"]},
            {"func": "BoardStore.board", "stage": "S4", "hint": [
                "rows = [{**dict(r), 'refs': json.loads(r['refs'])} for r in self.db.execute('SELECT * FROM items')]",
                "domain.sort_board(rows, today)를 돌려줍니다. 정렬 규칙을 SQL로 다시 쓰지 않습니다(규칙은 domain.py 한 곳에)."]},
            {"func": "BoardStore.notes", "stage": "S4", "hint": [
                "[dict(r) for r in self.db.execute('SELECT * FROM notes ORDER BY note')]"]},
        ],
        "board/briefing.py": [
            {"func": "brief_payload", "stage": "S9", "hint": [
                "items = rows 가운데 r['status'] == 'open'인 것만, 순서 그대로. 항목마다 일곱 칸만 담습니다:",
                "  'key': r['key'] · 'text': domain.mask_pii(r['text']) · 'owner': names.get(r['owner'], r['owner']) · 'due': r.get('due') or None",
                "  'state': STATE_WORD[r['due_state']] · 'seen_count': r['seen_count'] · 'refs': list(r['refs'])",
                "{'today': today.isoformat(), 'items': items}를 돌려줍니다.",
                "모델(외부 API)로 나가는 것은 이것뿐입니다. 필요 없는 칸을 보내지 않는 것이 첫 번째 방어입니다."]},
            {"func": "validate_brief", "stage": "S9", "hint": [
                "open_rows = {r['key']: r for r in rows if r['status'] == 'open'}",
                "known = 미결 항목의 key와 refs를 모두 모은 집합  ·  problems = []  ·  seen = set()",
                "headline = str(brief.get('headline') or '').strip() — 비었으면 'NO_HEADLINE'",
                "글 하나를 보는 작은 함수를 둡니다: PHONE_RE나 EMAIL_RE가 걸리면 f'PII({label})', domain.find_refs(text) 가운데 known에 없는 것마다 f'UNKNOWN_REF({label}:{ref})'",
                "for item in brief.get('items') or []:   # 독스트링의 순서대로",
                "    key가 open_rows에 없으면 UNKNOWN_KEY → continue  ·  seen에 있으면 DUPLICATE → continue  ·  seen.add(key)",
                "    summary · action을 strip — 하나라도 비면 EMPTY, 긴 쪽이 MAX_CHARS를 넘으면 TOO_LONG",
                "    priority가 brief_model.PRIORITIES에 없으면 BAD_PRIORITY, 있는데 open_rows[key]['due_state'] == 'overdue'이고 '지금'이 아니면 OVERDUE_NOT_NOW",
                "    그다음 글 검사(label=key, text=summary + ' ' + action)",
                "끝으로 headline의 글 검사(label='headline'), 그리고 open_rows의 순서대로 seen에 없는 key마다 MISSING",
                "이 함수는 모델을 부르지 않는 순수 함수입니다. 모델이 무엇을 쓰든 여기서 걸러지는 것만 저장됩니다."]},
            {"func": "write_brief", "stage": "S9", "hint": [
                "store._user(by)  ·  rows = [r for r in store.board(today) if r['status'] == 'open'] — 비면 BoardError('NOTHING_OPEN')",
                "payload = brief_payload(rows, {uid: name for name, uid in store.staff.items()}, today)",
                "ask = ask or brief_model.ask_model   ← 기본은 실제 모델  ·  meter = meter or brief_model.UsageMeter()  ·  mark = meter.mark()",
                "brief = ask(payload, meter)  ·  problems = validate_brief(brief, rows)",
                "problems가 있으면 한 번만: brief = ask(payload, meter, problems) → 다시 validate_brief  (attempts = 2)",
                "그래도 있으면 store._event(None, by, 'brief_rejected', 사유를 ', '로 이은 글) → raise BoardError('BRIEF_REJECTED', 사유)",
                "통과하면 usage = meter.since(mark) → brief_id = store.save_brief(by, board_sha(rows), brief, usage)",
                "{'id': brief_id, 'headline': …, 'items': …, 'usage': usage, 'attempts': attempts}를 돌려줍니다.",
                "실패했을 때 그럴듯한 문장을 대신 돌려주지 않습니다. 키가 없으면 ask_model 안의 require_api_key가 RuntimeError로 멈추고, 그것을 잡지 않습니다."]},
        ],
        "scripts/agent_guards/pre_tool_guard.py": [
            {"func": "target_paths", "stage": "S5", "hint": [
                "tool_input = payload.get('tool_input') or {}",
                "paths = PATH_KEYS 가운데 값이 있는 것들(str로)",
                "tool_input의 값 가운데 문자열인 것마다 PATCH_FILE_RE.findall(value)의 경로를 strip해서 더합니다.",
                "  Codex의 apply_patch는 파일 경로를 인자가 아니라 패치 글 안의 '*** Update File: 경로' 줄로 보냅니다."]},
            {"func": "evaluate", "stage": "S5", "hint": [
                "env = os.environ if env is None else env  ·  tool = str(payload.get('tool_name', '')).lower()",
                "command = tool이 'bash'일 때만 tool_input['command'], 아니면 ''  ·  paths = target_paths(payload)  ·  words = tokens(command)",
                "① any(is_secret(p) for p in paths + words) → ('deny', '[Security Guard] …')",
                "② DANGEROUS의 (정규식, 사유)마다 pattern.search(command) → ('deny', f'[Security Guard] {사유}…')",
                "writes = tool in WRITE_TOOLS  ·  bash_writes = bool(command) and not is_read_only(command)",
                "③ (writes and 경로 가운데 under(p, 'data')) or (bash_writes and 낱말 가운데 under(w, 'data')) → ('deny', '[Data Guard] …')",
                "④ env.get(LOCK_ENV) == '1'일 때: 잠긴 경로 = under(p, 'tests') 또는 파일 이름이 'tests.lock'",
                "   (writes and 잠긴 경로가 paths에) or (bash_writes and 잠긴 경로가 words에) → ('deny', '[TDD Anti-Tampering] …')",
                "그 밖은 ('allow', '').  사유 문장은 에이전트가 읽고 다음 행동을 정합니다 — '무엇이 왜 막혔고 대신 무엇을 하라'를 적습니다."]},
            {"func": "is_read_only", "stage": "S5", "hint": [
                "'>'가 있으면 False (리다이렉션은 쓰기입니다)",
                "SPLIT_RE.split(command)의 조각마다: 앞의 환경 변수 대입을 뗍니다 — re.sub(r'^(?:\\s*\\w+=\\S+)*\\s*', '', piece)",
                "  조각이 비어 있지 않은데 piece.startswith(READ_ONLY_COMMANDS)가 아니면 False",
                "모두 통과하면 True. 모르는 명령은 쓰기로 봅니다(허용 목록 방식)."]},
            {"func": "render", "stage": "S5", "hint": [
                "decision이 'deny'가 아니면 ''",
                "json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': reason}}, ensure_ascii=False)"]},
        ],
        "scripts/agent_guards/stop_quality_gate.py": [
            {"func": "run_quality_checks", "stage": "S6", "hint": [
                "failures = []  ·  lock = Path(root) / LOCK_FILE",
                "lock이 없으면 'NO_LOCK: …'을 담습니다.",
                "있으면 expected = lock 글의 첫 낱말, actual = tests_tree_sha256(Path(root) / 'tests') — 다르면 'TESTS_CHANGED: …(잠금 앞 12자리 · 지금 앞 12자리)…'",
                "code, output = run_pytest(Path(root))  ·  counts = pytest_counts(output)   ← 지문이 달라도 pytest는 돌립니다",
                "code != 0 → 'PYTEST_FAILED: ' + 출력에서 SUMMARY_RE에 맞는 마지막 줄(없으면 마지막 줄).strip('= ')",
                "code == 0 인데 counts의 skipped + xfailed가 0이 아니면 → f'TESTS_SKIPPED: {개수}'"]},
            {"func": "decide", "stage": "S6", "hint": [
                "failures가 비면 ({}, '')",
                "body = 사유마다 '- ' + 사유를 줄바꿈으로 이은 글",
                "payload.get('stop_hook_active')가 참이면 ({}, f'[Stop Quality Gate] 재검증에서도 실패 {n}건 … 작업은 미완료입니다:\\n{body}')",
                "아니면 ({'decision': 'block', 'reason': f'Stop Quality Gate 검증 실패 — 아래 항목을 고친 뒤 다시 끝내세요:\\n{body}'}, '')",
                "두 번째에 보내 주는 까닭: 막기만 하면 에이전트가 끝내지 못하고 같은 자리를 돕니다. 보내 주되 stderr에 '미완료'를 남깁니다."]},
        ],
    },
    "write": {
        "AGENTS.md": """
# 인수인계 보드 · 작업 지침

코딩 에이전트(Claude Code · Codex)와 사람이 함께 읽는 문서입니다. 여기에는 **매번 필요한 것만** 적습니다.

TODO(S1): 아래 다섯 구역을 채우고 이 줄을 지웁니다. 60줄을 넘기지 않습니다. 길어지면 지침이 아니라 명세(specs/)에 적을 내용입니다.

## 프로젝트
- TODO(S1): 무엇을 만드는 프로젝트인가(한두 줄), 명세와 작업 목록이 어디 있는가, 파일 구조(domain → store → briefing → app). 인수 브리핑 명세(SPEC-002)가 따로 있다는 것도

## 명령
- TODO(S1): 테스트 · 명세 검사 · 추적표 · 인수 기준 · 화면을 띄우는 명령을 그대로 실행할 수 있는 형태(`백틱`)로. 인수 기준의 S9는 API 키가 필요하다는 것도

## 금지
- TODO(S1): tests/ 와 tests.lock, data/, .env 에 대해 무엇을 하면 안 되는가. 명세에 없는 기능, 위험한 git 명령. 모델의 답을 미리 써 둔 문장으로 대신하지 않는다는 것

## 작업 방식
- TODO(S1): 한 번에 얼마만큼 하는가, 정책이 분명하지 않을 때 어떻게 하는가

## 완료 기준
- TODO(S1): 어떤 명령이 어떤 결과를 내야 '끝'인가. 확인하지 못한 것은 어디에 어떻게 적는가
""",
        "CLAUDE.md": """
TODO(S1): 이 줄을 지우고, 첫 줄에서 AGENTS.md를 불러옵니다(@AGENTS.md). 규칙을 여기에 복사하지 않습니다.
Claude Code에서만 쓰는 안내(계획 모드, /clear)만 두세 줄 덧붙입니다.
""",
        "specs/SPEC-001-handover-board/spec.md": """
# SPEC-001 인수인계 보드

- 출처: `data/requirements/team_requirements.md` (2027-04-08 운영 회의에서 받아 적은 말 R1~R12)
- 상태: 초안 — TODO(S2): 요구사항을 다 쓰고 열린 질문이 없으면 '승인됨 · 열린 질문 없음'으로 바꿉니다
- 낱말: **미결 항목**(보드에 올라가는 일 하나) · **대표 번호**(항목을 구별하는 업무 번호) · **담당자** · **기한** · **받는 사람**(인수인계 글을 넘겨받는 근무자)

## 1. 정리한 결정

받아 적은 말에는 서로 부딪히는 말과 기준이 없는 말이 섞여 있습니다. 요구사항을 쓰기 전에 여기서 먼저 정리합니다.

| 받아 적은 말 | 문제 | 결정 |
|---|---|---|
| R2 ↔ R3 | 서로 부딪힘 | TODO(S2) |
| R6 "빨랐으면" | 기준이 없음 | TODO(S2) |
| R7 "눈에 띄게" | 기준이 없음 | TODO(S2) |
| R1 "자동으로 올라왔으면" | 같은 일이 여러 날 글에 되풀이됨 | TODO(S2) |
| R12 "AI 요약" | 이번에 안 함 | TODO(S2) |

## 2. 기능 요구사항 (EARS)

번호와 유형은 정해 두었습니다(제공된 테스트가 이 번호를 가리킵니다). `TODO(S2): …` 자리에 문장을 쓰고 끝에 `(출처: R번호)`를 붙입니다.
REQ-01과 REQ-05는 보기로 채워 두었습니다.

- **[REQ-01 | When]** WHEN 사용자가 인수인계 글을 가져오면, 시스템은 그 글의 `## 미결` 구역에 있는 항목만 보드에 등록해야 한다. (출처: R1)
- **[REQ-02 | If]** TODO(S2): 가져온 항목의 대표 번호가 이미 보드에 있을 때 — 새로 만드는가, 이어 붙이는가. 완료된 항목이면?
- **[REQ-03 | Ubiquitous]** TODO(S2): 담당자 — 모든 항목에 있어야 하는가, 가져온 항목의 담당자는 누구인가
- **[REQ-04 | If]** TODO(S2): 기한이 없는 항목 — 어떤 상태로 등록하고 보드의 어디에 두는가 (R2와 R3를 정리한 결정)
- **[REQ-05 | If]** IF 담당자가 아닌 사용자가 완료를 요청하면, 시스템은 `NOT_OWNER`로 거절하고 항목의 상태를 바꾸지 않아야 한다. (출처: R4)
- **[REQ-06 | Ubiquitous]** TODO(S2): 삭제와 완료 기록 — 무엇을 제공하지 않고 무엇을 남기는가
- **[REQ-07 | While]** TODO(S2): 기한이 지난 동안 — 어떤 상태로 표시하고 어디에 두는가 ('눈에 띄게'를 기준으로)
- **[REQ-08 | When]** TODO(S2): 글에 업무 번호가 있을 때 — 어떤 번호를, 어떤 순서로 연결하는가
- **[REQ-09 | When]** TODO(S2): '받았습니다' — 누가 누를 수 있고 무엇을 기록하는가. 다른 사람이 누르면?
- **[REQ-10 | Ubiquitous]** TODO(S2): 개인정보 — 무엇을, 언제 가리는가
- **[REQ-11 | If]** TODO(S2): 이미 완료된 항목에 완료 요청이 다시 올 때 — 어떻게 거절하고 기록은 몇 건인가
- **[REQ-12 | Ubiquitous]** TODO(S2): 속도 — 항목 몇 개에서 몇 초 안에 ('빨랐으면'을 숫자로)
- **[REQ-13 | Where]** TODO(S2): 사용자가 항목을 직접 올리는 경우 — 기한 없이도 받는가

## 3. Out of Scope

- TODO(S2): 이번에 하지 않는 것. 받아 적은 말 가운데 범위에서 뺀 것은 R번호를 적습니다.

## 4. 검증

- 요구사항마다 `tests/`에 번호가 적힌 테스트가 하나 이상 있어야 한다: `python scripts/spec_tools.py trace`
- 명세 형식 검사: `python scripts/spec_tools.py lint`
""",
        "specs/SPEC-001-handover-board/tasks.md": """
# SPEC-001 작업 목록

한 줄이 한 번의 작업 단위입니다. 끝나면 검증 명령을 돌려 확인한 뒤 `[x]`로 바꿉니다.
새 세션을 열어도 이 파일의 체크 표시만 보면 어디까지 했는지 알 수 있습니다.

- [ ] T1 기본 지침 — `AGENTS.md` · `CLAUDE.md` 작성 · 검증: `check_acceptance.py --stage S1`
- [ ] T2 명세 — `spec.md`의 요구사항 13개를 EARS 문장으로 · 검증: `python scripts/spec_tools.py lint`
- [ ] T3 RED 확인 — 테스트가 실패하는 것을 눈으로 확인 · 검증: `uv run pytest tests -q` (실패가 정상)
- [ ] T4 테스트 잠금 — `python scripts/agent_guards/stop_quality_gate.py --lock` · `BOARD_LOCK_TESTS=1`
- [ ] T5 도메인 구현 — `board/domain.py` · 검증: `uv run pytest tests/test_domain.py -q`
- [ ] T6 저장소 구현 — `board/store.py` · 검증: `uv run pytest tests/test_store.py -q`
- [ ] T7 가드 — `pre_tool_guard.py` · `stop_quality_gate.py` · 훅 등록 · 검증: `check_acceptance.py --stage S5` · `S6`
- [ ] T8 추적표 — 요구사항마다 테스트가 있는지 · 검증: `python scripts/spec_tools.py trace`
- [ ] T9 인수 — 화면 확인, `HANDOFF.md` 작성 · 검증: `check_acceptance.py`
""",
        "HANDOFF.md": """
# 인수인계 · SPEC-001 인수인계 보드

다음 사람(또는 다음 세션의 코딩 에이전트)이 이 문서만 읽고 이어 갈 수 있게 씁니다.

TODO(S8): 다섯 구역을 채우고 이 줄을 지웁니다. **직접 실행해서 본 것만** '확인한 것'에 적습니다.

## 만든 것
- TODO(S8): 파일마다 한 줄 — 무엇을 하는 파일인가

## 확인한 것
| 명령 | 결과 |
|---|---|
| `uv run pytest tests -q` | TODO(S8): 실제로 나온 숫자 (예: N passed · 건너뜀 0) |
| 테스트 잠금 | TODO(S8): `tests.lock` 지문 앞 12자리 |
| `uv run python check_acceptance.py --stage S9` | TODO(S9): SPEC-002를 끝낸 뒤 — 실제 모델을 몇 번 불렀고 토큰 수와 응답 대기 시간이 얼마였는지(실행해서 본 값) |

## 확인하지 않은 것
- TODO(S8): 돌려 보지 않은 것을 숨기지 않고 적습니다(예: 실제 코딩 에이전트 세션에서 훅이 불리는지)
- TODO(S9): 브리핑에 대해 확인하지 못한 것(예: 브리핑 문장이 원문의 뜻과 같은지는 코드가 보지 않는다)

## 알려진 한계
- TODO(S8)

## 다음 사람이 할 일
1. TODO(S8)
""",
        "specs/SPEC-002-ai-brief/tasks.md": """
# SPEC-002 작업 목록

SPEC-001을 인수한 다음 사람이 이어서 하는 일입니다(`HANDOFF.md`의 '다음 사람이 할 일'에서 시작). 한 줄이 한 번의 작업 단위입니다.

- [ ] U1 명세 읽기 — `spec.md`의 REQ-14 ~ REQ-18 (제공) · 검증: `check_acceptance.py --stage S9`의 첫 항목
- [ ] U2 보낼 것 — `board/briefing.py`의 `brief_payload` (열린 항목만 · 필요한 칸만 · 가린 글만)
- [ ] U3 검증 — `validate_brief` (빠뜨림 · 지어낸 번호 · 우선순위 규칙)
- [ ] U4 만들고 저장 — `write_brief` (한 번만 다시 묻기 · 거절 · 저장) · 검증: `check_acceptance.py --stage S9` (API 키 필요)
- [ ] U5 인수 — `HANDOFF.md`에 SPEC-002를 무엇으로 확인했는지, 무엇을 확인하지 못했는지
""",
        ".claude/settings.json": """
{
  "_todo": "TODO(S5): hooks에 PreToolUse(matcher에 Edit·Write·Bash 포함)와 Stop을 등록하고, permissions.deny에 .env 읽기를 넣은 뒤 이 줄을 지웁니다. 명령은 \\"$CLAUDE_PROJECT_DIR/scripts/agent_guards/…\\" 경로로 씁니다.",
  "permissions": {
    "allow": [
      "Bash(uv run pytest*)",
      "Bash(uv run python scripts/spec_tools.py*)",
      "Bash(uv run python check_acceptance.py*)"
    ],
    "deny": []
  },
  "hooks": {}
}
""",
        ".codex/hooks.json": """
{
  "_todo": "TODO(S5): PreToolUse(matcher에 apply_patch·Bash 포함)와 Stop에 scripts/agent_guards/의 두 스크립트를 등록한 뒤 이 줄을 지웁니다.",
  "hooks": {}
}
""",
    },
}
