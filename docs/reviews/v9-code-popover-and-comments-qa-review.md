Verdict: PASS

# V9 코드 팝업·상세 주석 QA — 수리 후 독립 재검증

재검증일: 2026-11-28T23:45:45+09:00. 대상: 현재 작업 트리 / HEAD `45f6a6ee4abaec250b8b9de533dfb3cf19abfa24`. 소스를 수정하지 않고 같은 QA 세션이 수리 결과를 재검증했다. 하위 작업자는 사용하지 않았다.

**현재 미해결 P0 0건 / P1 0건 / P2 0건.** 직전 P1-01(출력 Raw-Exact 불일치)과 P1-02(보충 코드 대응 계약 부재)는 모두 해소되었다. 이번에 실행한 정적·DOM 검증과 직전 실행의 회귀 테스트 증거를 아래에서 구분한다.

## 1. 수리 검증 결과

| 항목 | 이번 실측 | 판정 |
|---|---|---|
| P1-01 출력 | 132 정규 레슨 576/576 출력이 stream 원문과 일치, 공백·말미 개행 정규화 없음 | PASS |
| P1-02 일반 코드 | supplement가 아닌 577/577 실습 블록이 대응 단일 노트북 셀 source와 일치 | PASS |
| P1-02 보충 코드 | 6/6 header·pre에 supplement 명시, 원본 앱 3개/터미널 명령 3개 계약 충족 | PASS |
| JS 구문 | node --check web/assets/js/app.js exit 0 | PASS |
| 전역 페이지 | 160 HTML = COURSE_NAV 160 = body[data-page] 160, 경로 집합 차이 0 | PASS |
| 강조 스팬 | 1,654개; 원시·실행 후 data-tip 누락 0, 공백 0, 20자 미만 0 | PASS |
| 개행·태그·링크 | 강조 본문·data-tip 개행 0, 태그 스택 오류 0, 깨진 href/src·앵커 0 | PASS |
| DOM 문자 보존 | 160페이지 전체 코드 1,347블록이 초기화 직후·상호작용 후 모두 원문 유지 | PASS |
| 복사·팝업 | 실제 복사 click 콜백 668회 원문 일치, 1,472팝업 그룹 상호작용 오류 0 | PASS |
| 노트북 | 132개, 비빈 코드 셀 921/921 compile 성공, error 출력·미실행 셀·checkpoint 0 | PASS |
| JSON·SVG·탭 | 순수 JSON 5/5, SVG XML 24/24, 에이전트 탭 13그룹 각 3버튼·3패널 | PASS |
| 금지 심볼 | web/ notebooks/ src/ 대상 비공개 심볼·내부 QA 기호 0 | PASS |
| 소스 불변성 | 이번 재검증 전후 1,339파일 SHA-256 동일, 노트북 132개 전부 동일 | PASS |

### P1-01 해소 증거

직전 51페이지 199블록의 불일치는 더 이상 재현되지 않았다. 모든 출력 블록에서 `html_text == "".join(stream_texts)`를 직접 비교했으며 576/576 참이다. 대응은 각 HTML 실습 코드와 정확히 일치하는 노트북 단일 셀을 찾은 뒤 그 코드 다음 출력 블록을 연결했다. Cell 표기의 코드 셀 순번/물리 셀 번호 차이를 피하기 위해 번호 문자열만으로 연결하지 않았다. `.strip()` 또는 `.rstrip()`를 성공 판단에 사용하지 않았다.

### P1-02 확정된 계약 및 원본 대조

정규 레슨의 `.code-block-header + pre > code` 총 583개를 일반 577개와 명시적 보충 6개로 분리했다. header와 pre의 `data-code-role`, `data-source-file`, `data-source-kind`가 서로 같은지 검사했다. 파일 발췌는 실제 apps/ 아래 파일 존재를 확인하고 핵심 코드 18개 지점을 원본과 자동 대조한 뒤 발췌 문맥을 읽었다. Python 발췌 2개도 구문 컴파일에 성공했다.

| 보충 블록 | 계약 | 원본 근거/검증 |
|---|---|---|
| [web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html:377](../../web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html#L377) | `apps/unit-09/static/index.html` | 원본 핵심 코드 7개; 원본 줄 68, 69, 70, 91, 123, 242, 244 |
| [web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html:47](../../web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html#L47) | `terminal-command` | Bash 헤더 및 terminal-command 일치; 참조 앱/배포 명세 파일 존재 |
| [web/pre-mid/unit-04/11-streamlit-workflow-inspector.html:246](../../web/pre-mid/unit-04/11-streamlit-workflow-inspector.html#L246) | `terminal-command` | Bash 헤더 및 terminal-command 일치; 참조 앱/배포 명세 파일 존재 |
| [web/pre-mid/unit-05/13-streamlit-graph-path-app.html:50](../../web/pre-mid/unit-05/13-streamlit-graph-path-app.html#L50) | `apps/unit-05/01_langgraph_rag_app.py` | 원본 핵심 코드 5개; 원본 줄 628, 629, 638, 654, 665 |
| [web/pre-mid/unit-05/13-streamlit-graph-path-app.html:286](../../web/pre-mid/unit-05/13-streamlit-graph-path-app.html#L286) | `apps/unit-05/01_langgraph_rag_app.py` | 원본 핵심 코드 6개; 원본 줄 761, 763, 766, 767, 781, 788 |
| [web/pre-mid/unit-05/13-streamlit-graph-path-app.html:488](../../web/pre-mid/unit-05/13-streamlit-graph-path-app.html#L488) | `terminal-command` | Bash 헤더 및 terminal-command 일치; 참조 앱/배포 명세 파일 존재 |

발췌 코드의 “내용 부합”은 실행 원본의 핵심 동작을 설명하는 축약 예제로서의 부합이다. `_render_path_badges`의 CSS, `render_app`의 안내 문자열·UI 본문, 근거 패널의 메타데이터 표기와 빈 결과 분기 등은 축약되어 원본 전체와 byte-exact가 아니다. UI 렌더링·채택 근거·grade_logs 처리와 승인 스냅샷 보존·Object.freeze·자동 복원 로직은 원본에서 확인했다. 새 계약이 Raw-Exact를 요구하는 대상은 일반 실습 577블록이며, 외부 앱 발췌까지 100% 원문 복제라고 주장하지 않는다. 터미널 예제는 실제 배포나 서버 기동을 실행하지 않고 명령 유형·참조 파일만 검증했다.

## 2. 전역 DOM 및 정적 회귀

Node v26.10.0 + jsdom 31.0.1에서 160페이지 각각의 원본 HTML과 변경하지 않은 app.js 전체를 실행했다. 실제 DOMContentLoaded 경로로 syntax highlighting과 popover 초기화가 수행되었다. 각 pre > code의 textContent를 실행 전·초기화 후·전체 상호작용 후 비교하고, clipboard.writeText를 spy로 대체해 실제 복사 버튼 클릭 인자를 확인했다.

- 1,654스팬 / 1,472논리 그룹. 인접 다중 줄 그룹 114개, 여러 그룹이 있는 코드 블록 안의 그룹 1309개를 검사했다.
- 코드 미리보기·본문·1/N·‹/›·✕·Escape·Enter·바깥 클릭 닫기 실패 0. inline code 포맷 1453그룹, strong 포맷 1231그룹 통과.
- 헤더 668개에 복사 버튼 생성, 강조가 있는 헤더의 `💡 강조 줄 클릭 시 해설` 확인. io-panel 306개 포함 페이지 및 agent-tabs 13그룹의 실제 전환 통과.
- Python/SQL/JSON/TypeScript 추가 fixture 4개에서 해설 상속·그룹화·문자 보존·해설 HTML escape 통과. 실제 style.css computed style에서 닫힘 opacity 0 / pointer-events none, 열림 1 / auto, 헤더 flex / space-between 확인.

정적 검사는 HTMLParser 태그 스택, 로컬 href/src 파일 및 fragment ID/name, COURSE_NAV 경로 집합, ElementTree SVG 파싱, 금지 심볼 정규식 검사를 포함한다. Notebook JSON 로드 및 `compile(source, "<cell>", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)` 921회 모두 성공했다. JSON & Bash 혼합 설명 블록은 순수 JSON 범위에서 제외했고, JSON 헤더 5블록은 json.loads로 검증했다.

검증 한계: jsdom은 픽셀 렌더링 엔진이 아니므로 실제 화면 배치·모바일 터치·스무스 스크롤 중 위치·OS 클립보드 권한은 확인하지 않았다. 노트북 921셀 전체 재실행과 모든 해설 문장의 외부 사실 검증도 수행하지 않았다. 명세가 허용한 Node+DOM 검증 결과이며 실제 브라우저 시각 검증으로 표현하지 않는다.

## 3. 단원별 해설 및 주석 분포

data-tip 길이는 디코딩 문자열의 앞뒤 공백 제거 후 문자 수다. 주석 줄은 출력 제외 코드 블록에서 줄 선두 공백 뒤 #, //, --가 있는 줄이다. 문자열 속 주석 모양 줄이 포함될 수 있고 inline 주석은 제외되는 정적 통계다. 단원별 분포와 길이를 이번에 재집계했다.

| 단원 | HTML | 스팬 | 최소/평균 해설 길이 | # | // | -- | 한국어 주석 줄 |
|---|---:|---:|---:|---:|---:|---:|---:|
| guide | 3 | 2 | 166/181.5 | 6 | 0 | 0 | 6 |
| unit-01 | 16 | 132 | 126/172.5 | 200 | 0 | 0 | 200 |
| unit-02 | 14 | 103 | 120/172.9 | 132 | 0 | 0 | 131 |
| unit-03 | 20 | 156 | 87/179.9 | 184 | 0 | 0 | 180 |
| unit-04 | 12 | 89 | 154/192.9 | 143 | 0 | 0 | 143 |
| unit-05 | 14 | 104 | 140/194.6 | 147 | 0 | 1 | 148 |
| unit-06 | 11 | 117 | 92/172.8 | 100 | 0 | 0 | 100 |
| unit-07 | 7 | 75 | 138/196.6 | 87 | 0 | 0 | 87 |
| unit-08 | 18 | 249 | 141/187.9 | 333 | 0 | 0 | 327 |
| unit-09 | 10 | 119 | 129/193.1 | 140 | 7 | 0 | 145 |
| unit-10 | 9 | 107 | 133/169.3 | 129 | 0 | 0 | 129 |
| unit-10b | 4 | 57 | 148/182.7 | 69 | 0 | 0 | 69 |
| unit-11 | 9 | 175 | 112/165.5 | 161 | 0 | 0 | 161 |
| unit-12 | 13 | 169 | 122/167.9 | 252 | 14 | 13 | 258 |

누락·공백·20자 미만 해설 및 코드 본문과 해설 전체가 동일한 경우 모두 0. 직전 QA에서 각 단원의 짧은 해설 2개씩(guide 포함 28개)을 읽어 구체성을 확인했으며, 이번에는 이 의미 검토를 새로 전수 수행한 것으로 계산하지 않았다.

## 4. 직전 자동화 회귀 증거와 이번 실행 범위

아래 네 명령은 **직전 QA에서 실제 실행한 기록**이며 이번 수리 재검증에서는 재실행하지 않았다. 이번 범위는 출력 HTML 복원과 supplement 메타데이터 수리의 정적·DOM 회귀다. 직전 보고서에 보존된 주요 5개 파일 SHA-256(app.js, style.css, deploy gate, smoke test, API type checker)은 현재 파일과 모두 같음을 확인했다.

| 직전 명령 | 결과 |
|---|---|
| `uv run pytest tests/test_care_service_smoke.py -v` | 3 passed; exit 0 |
| `uv run python scripts/run_deploy_gate.py --schema care_qa_v9_gate` | DEPLOY_ALLOW; exit 0 |
| `PYTHONPATH=apps/daypilot/backend/src uv run pytest apps/daypilot/backend/tests apps/daypilot/legacy/test_characterize_legacy.py -v` | 32 passed; exit 0 |
| `uv run python apps/daypilot/scripts/check_api_types.py` | 3 enums & 14 models; exit 0 |

직전 실행이 새로 만든 care_qa_v9_gate·daypilot_test 스키마는 당시 삭제 확인했다. 이번 재검증은 DB에 연결하거나 스키마를 생성하지 않았다.

<details>
<summary>직전 QA smoke 로그 (이번 재실행 아님)</summary>

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.15, pytest-9.2.0, pluggy-1.7.0 -- /Users/mhso/working/lecture/langchain-lecture/.venv/bin/python
rootdir: /Users/mhso/working/lecture/langchain-lecture
configfile: pyproject.toml
plugins: platformdirs-4.14.8, langsmith-0.16.2, anyio-4.16.0, asyncio-1.5.0
asyncio: mode=Mode.AUTO, debug=False, asyncio_default_fixture_loop_scope=function, asyncio_default_test_loop_scope=function
collecting ... collected 3 items

tests/test_care_service_smoke.py::test_session_auth_persistence_and_concurrent_hitl_safety PASSED [ 33%]
tests/test_care_service_smoke.py::test_pii_masking_and_indirect_injection_sanitizer PASSED [ 66%]
tests/test_care_service_smoke.py::test_multi_instance_lease_exclusivity_and_crash_recovery PASSED [100%]

============================== 3 passed in 18.11s ==============================
```

</details>

<details>
<summary>직전 QA gate 로그 (이번 재실행 아님)</summary>

```text
{
  "decision": "DEPLOY_ALLOW",
  "exit_code": 0,
  "checked_cases": 2,
  "p95_latency_sec": 0.0764,
  "avg_cost_per_1k_usd": 0.09,
  "cost_metric_note": "tiktoken 실측 입출력 토큰 기반 시나리오 단가 추정치",
  "reasons": [],
  "commit_sha": "local-dev",
  "schema": "care_qa_v9_gate"
}
```

</details>

<details>
<summary>직전 QA daypilot 로그 (이번 재실행 아님)</summary>

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.15, pytest-9.2.0, pluggy-1.7.0 -- /Users/mhso/working/lecture/langchain-lecture/.venv/bin/python
rootdir: /Users/mhso/working/lecture/langchain-lecture
configfile: pyproject.toml
plugins: platformdirs-4.14.8, langsmith-0.16.2, anyio-4.16.0, asyncio-1.5.0
asyncio: mode=Mode.AUTO, debug=False, asyncio_default_fixture_loop_scope=function, asyncio_default_test_loop_scope=function
collecting ... collected 32 items

apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_pre_tool_guard_blocks_dotenv_across_claude_codex_and_agy PASSED [  3%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_pre_tool_guard_blocks_destructive_sql_and_tdd_test_tampering PASSED [  6%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_stop_quality_gate_loop_prevention_and_failure_protocol PASSED [  9%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f01_antigravity_hooks_json_matches_official_named_group_schema PASSED [ 12%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f02_official_antigravity_payloads_and_cli_platform_override PASSED [ 15%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f03_codex_starlark_rules_pass_execpolicy_check PASSED [ 18%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f09_tdd_anti_tampering_blocks_inline_interpreters_and_verifies_tests_sha256 PASSED [ 21%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_f06_frontend_isolation_guards_and_source_line_cap PASSED [ 25%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_contract_checker_passes_and_detects_drift PASSED [ 28%]
apps/daypilot/backend/tests/test_agent_guards_and_mcp.py::test_fastmcp_inspector_tools_return_live_metadata PASSED [ 31%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_missing_or_blank_user_header_returns_401 PASSED [ 34%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_goal_decompose_and_cross_tenant_task_isolation_403 PASSED [ 37%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_f05_cross_tenant_goal_and_task_references_blocked_with_403_and_404 PASSED [ 40%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_time_block_conflict_detection_via_api PASSED [ 43%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_hitl_bulk_clear_and_six_way_concurrent_resolve_atomicity PASSED [ 46%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_hitl_reject_preserves_tasks_and_sse_briefing_streams PASSED [ 50%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_f07_briefing_stream_empty_focus_date_returns_zero_blocks PASSED [ 53%]
apps/daypilot/backend/tests/test_api_auth_and_concurrency.py::test_f08_max_length_200_char_goal_title_decomposes_safely PASSED [ 56%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_touching_boundaries_are_not_conflicts PASSED [ 59%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_one_minute_overlap_and_contained_interval_detected PASSED [ 62%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_invalid_or_naive_datetimes_raise_value_error PASSED [ 65%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_validate_subtask_deadlines_enforces_goal_due_date PASSED [ 68%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[0-False] PASSED [ 71%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[1-False] PASSED [ 75%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[2-False] PASSED [ 78%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[3-True] PASSED [ 81%]
apps/daypilot/backend/tests/test_domain_tdd.py::test_requires_bulk_confirmation_threshold_boundary[5-True] PASSED [ 84%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_goal_split_populates_three_open_items PASSED [ 87%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_state_aliases_and_digest_counts PASSED [ 90%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_slot_touching_boundary_vs_overlap_banner PASSED [ 93%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_purge_threshold_and_confirmation_behavior PASSED [ 96%]
apps/daypilot/legacy/test_characterize_legacy.py::test_characterize_purge_three_unfinished_with_human_approval PASSED [100%]

============================== 32 passed in 2.06s ==============================
```

</details>

<details>
<summary>직전 QA api-types 로그 (이번 재실행 아님)</summary>

```text
[OK] API contract check passed: 3 enums & 14 models 100% synchronized.
```

</details>

## 5. 파일 무변경 증명 및 정리

이번 재검증 시작과 종료에 보고서를 제외한 1,339파일을 재귀 해시했다. `.git`, `.venv`, node_modules, __pycache__, .pytest_cache, .ruff_cache는 제외했다. 경로→SHA-256 사전을 json.dumps(sort_keys=True)로 직렬화한 집계 SHA-256은 전후 동일하다.

- 전체 전/후: `aa0f85d8ab40a033786e9b7d0a37e1aa8ecf41f223a2db620aadea77db2ef252`
- 노트북 132파일 전/후 집계: `cee0eaeba5c4a965002c6e9eade5ade3e4c8ff70d0a24b996089aa17d2593870`
- 추가 0 / 삭제 0 / 내용 변경 0. 유일한 쓰기 결과는 이 보고서다.

노트북 무변경 증명은 **이번 재검증 시작~종료 사이** 132파일의 byte 동일성이다. 직전 QA의 개별 노트북 해시 목록은 당시 임시 파일 삭제로 남아 있지 않아 수리 작업 전후의 노트북 무변경 주장을 별도로 소급 증명하지는 못한다. 향후 비교를 위해 이번 132파일 해시를 아래에 남긴다.

| 주요 파일 | 직전 QA 및 현재 동일 SHA-256 |
|---|---|
| `web/assets/js/app.js` | `b249cb072652aa606db8916904ba534bd8d2dddce0b006e0abfa383aca9fb62e` |
| `web/assets/css/style.css` | `fab031cb8c298d085211d02d053bab581b6176127bd7a04e0b965d2bb6ce60de` |
| `scripts/run_deploy_gate.py` | `6f80bd230222c3b4774ee519fe8c1002544f57b9f4d80c88a2ca9abb08e9e4ca` |
| `tests/test_care_service_smoke.py` | `9a2a3fa96fa21ab2e447939f7c3fda05a8bb22cbfceb937756633e467abb3c61` |
| `apps/daypilot/scripts/check_api_types.py` | `523fb24426f00059c2a27a7969679b6a206be19af27df116ec2ee2411b73a03c` |

임시 폴더 정리: **완료 — /tmp/v9-reqa-il14v6_j 전체 삭제 후 exists() == False 확인. 검증 스크립트·출력 JSON·npm 패키지·캐시 잔존 0. 보고서 작성 후 최종 재스캔에서도 소스 1,339파일 추가·삭제·변경 0**.

## 6. 160페이지별 결과

NB 값이 없는 28페이지는 홈/가이드·단원 소개·Unit 12로 132개 정규 노트북 대응 대상이 아니다. 보충 코드는 별도 열로 표시했다.

| HTML | 스팬 | DOM | 일반 코드 exact | 출력 exact/전체 | supplement |
|---|---:|---|---:|---:|---:|
| [web/index.html](../../web/index.html) | 1 | PASS | — | — | 0 |
| [web/post-mid/reading-guide.html](../../web/post-mid/reading-guide.html) | 1 | PASS | — | — | 0 |
| [web/post-mid/unit-07/01-postgres-setup-and-relational-schema.html](../../web/post-mid/unit-07/01-postgres-setup-and-relational-schema.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-07/02-sql-select-where-order.html](../../web/post-mid/unit-07/02-sql-select-where-order.html) | 13 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-07/03-sql-join-and-group-by.html](../../web/post-mid/unit-07/03-sql-join-and-group-by.html) | 13 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-07/04-dml-parameter-binding-and-sql-injection.html](../../web/post-mid/unit-07/04-dml-parameter-binding-and-sql-injection.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-07/05-transactions-commit-rollback-isolation.html](../../web/post-mid/unit-07/05-transactions-commit-rollback-isolation.html) | 12 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-07/06-async-psycopg-pool-and-session-lifecycle.html](../../web/post-mid/unit-07/06-async-psycopg-pool-and-session-lifecycle.html) | 12 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-07/index.html](../../web/post-mid/unit-07/index.html) | 3 | PASS | — | — | 0 |
| [web/post-mid/unit-08/01-function-calling-and-tool-loop.html](../../web/post-mid/unit-08/01-function-calling-and-tool-loop.html) | 15 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-08/02-retriever-tool-and-db-read-tools.html](../../web/post-mid/unit-08/02-retriever-tool-and-db-read-tools.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-08/03-toolnode-and-create-agent.html](../../web/post-mid/unit-08/03-toolnode-and-create-agent.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-08/03b-agentic-workflows-5stages-with-create-agent.html](../../web/post-mid/unit-08/03b-agentic-workflows-5stages-with-create-agent.html) | 15 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-08/04-skill-progressive-disclosure-basics.html](../../web/post-mid/unit-08/04-skill-progressive-disclosure-basics.html) | 15 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-08/05-skill-routing-and-token-budget.html](../../web/post-mid/unit-08/05-skill-routing-and-token-budget.html) | 7 | PASS | 3 | 3/3 | 0 |
| [web/post-mid/unit-08/06-short-term-compaction-trim-and-summary.html](../../web/post-mid/unit-08/06-short-term-compaction-trim-and-summary.html) | 16 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-08/07-long-term-memory-store-and-namespaces.html](../../web/post-mid/unit-08/07-long-term-memory-store-and-namespaces.html) | 16 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-08/08-runtime-context-and-3step-isolation-test.html](../../web/post-mid/unit-08/08-runtime-context-and-3step-isolation-test.html) | 16 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-08/09-mcp-architecture-and-fastmcp-server.html](../../web/post-mid/unit-08/09-mcp-architecture-and-fastmcp-server.html) | 16 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-08/10-mcp-client-and-tool-exposure-control.html](../../web/post-mid/unit-08/10-mcp-client-and-tool-exposure-control.html) | 16 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-08/11-subagent-delegation-and-context-isolation.html](../../web/post-mid/unit-08/11-subagent-delegation-and-context-isolation.html) | 14 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-08/12-single-vs-subagent-token-and-trace-audit.html](../../web/post-mid/unit-08/12-single-vs-subagent-token-and-trace-audit.html) | 12 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-08/13-read-write-separation-and-hitl-interrupt.html](../../web/post-mid/unit-08/13-read-write-separation-and-hitl-interrupt.html) | 16 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-08/14-indirect-prompt-injection-and-pii-guardrails.html](../../web/post-mid/unit-08/14-indirect-prompt-injection-and-pii-guardrails.html) | 16 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-08/15-gev-verification-and-typesafe-contracts.html](../../web/post-mid/unit-08/15-gev-verification-and-typesafe-contracts.html) | 15 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-08/16-agent-trajectory-and-state-assertion-intro.html](../../web/post-mid/unit-08/16-agent-trajectory-and-state-assertion-intro.html) | 15 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-08/index.html](../../web/post-mid/unit-08/index.html) | 7 | PASS | — | — | 0 |
| [web/post-mid/unit-09/01-pgvector-migration-and-chroma-comparison.html](../../web/post-mid/unit-09/01-pgvector-migration-and-chroma-comparison.html) | 12 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-09/02-postgressaver-and-postgresstore-persistence.html](../../web/post-mid/unit-09/02-postgressaver-and-postgresstore-persistence.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html](../../web/post-mid/unit-09/03-fastapi-async-lifespan-and-pydantic-contracts.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-09/04-sse-streaming-and-hitl-resume-endpoints.html](../../web/post-mid/unit-09/04-sse-streaming-and-hitl-resume-endpoints.html) | 17 | PASS | 6 | 6/6 | 0 |
| [web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html](../../web/post-mid/unit-09/05-session-auth-and-thread-ownership-guard.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html](../../web/post-mid/unit-09/06-web-dom-events-and-state-rendering.html) | 8 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html](../../web/post-mid/unit-09/07-fetch-sse-stream-reader-and-error-ui.html) | 10 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html](../../web/post-mid/unit-09/08-hitl-approval-card-and-end-to-end-ui.html) | 22 | PASS | 5 | 5/5 | 1 |
| [web/post-mid/unit-09/09-frontend-scope-and-project-boilerplate-guide.html](../../web/post-mid/unit-09/09-frontend-scope-and-project-boilerplate-guide.html) | 14 | PASS | 6 | 6/6 | 0 |
| [web/post-mid/unit-09/index.html](../../web/post-mid/unit-09/index.html) | 3 | PASS | — | — | 0 |
| [web/post-mid/unit-10/01-linux-process-port-and-env-basics.html](../../web/post-mid/unit-10/01-linux-process-port-and-env-basics.html) | 10 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-10/02-dockerfile-layer-caching-and-api-image.html](../../web/post-mid/unit-10/02-dockerfile-layer-caching-and-api-image.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-10/03-docker-compose-api-postgres-and-volumes.html](../../web/post-mid/unit-10/03-docker-compose-api-postgres-and-volumes.html) | 10 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html](../../web/post-mid/unit-10/04-db-backup-restore-and-restart-drill.html) | 22 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-10/05-aws-iam-security-group-and-billing-alarm.html](../../web/post-mid/unit-10/05-aws-iam-security-group-and-billing-alarm.html) | 12 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html](../../web/post-mid/unit-10/06-aws-ec2-deploy-reverse-proxy-and-runbook.html) | 14 | PASS | 4 | 4/4 | 1 |
| [web/post-mid/unit-10/07-pytest-api-and-agent-smoke-suite.html](../../web/post-mid/unit-10/07-pytest-api-and-agent-smoke-suite.html) | 14 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html](../../web/post-mid/unit-10/08-github-actions-cicd-and-deploy-gate.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-10/index.html](../../web/post-mid/unit-10/index.html) | 3 | PASS | — | — | 0 |
| [web/post-mid/unit-10b/01-deep-agents-virtual-fs-and-composite-backend.html](../../web/post-mid/unit-10b/01-deep-agents-virtual-fs-and-composite-backend.html) | 16 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html](../../web/post-mid/unit-10b/02-coding-and-analysis-harness-skills-subagents.html) | 10 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html](../../web/post-mid/unit-10b/03-harness-guardrails-hitl-and-deterministic-testing.html) | 20 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-10b/index.html](../../web/post-mid/unit-10b/index.html) | 11 | PASS | — | — | 0 |
| [web/post-mid/unit-11/01-service-end-to-end-trace-and-version-manifest.html](../../web/post-mid/unit-11/01-service-end-to-end-trace-and-version-manifest.html) | 23 | PASS | 7 | 7/7 | 0 |
| [web/post-mid/unit-11/02-production-rag-temporal-and-citation-eval.html](../../web/post-mid/unit-11/02-production-rag-temporal-and-citation-eval.html) | 13 | PASS | 4 | 4/4 | 0 |
| [web/post-mid/unit-11/03-agentevals-trajectory-match-modes.html](../../web/post-mid/unit-11/03-agentevals-trajectory-match-modes.html) | 20 | PASS | 6 | 6/6 | 0 |
| [web/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html](../../web/post-mid/unit-11/04-approval-order-and-db-side-effect-audit.html) | 30 | PASS | 6 | 6/6 | 0 |
| [web/post-mid/unit-11/05-cost-latency-quality-pareto-comparison.html](../../web/post-mid/unit-11/05-cost-latency-quality-pareto-comparison.html) | 19 | PASS | 6 | 6/6 | 0 |
| [web/post-mid/unit-11/06-ci-regression-gate-and-deploy-blocker.html](../../web/post-mid/unit-11/06-ci-regression-gate-and-deploy-blocker.html) | 28 | PASS | 6 | 6/6 | 0 |
| [web/post-mid/unit-11/07-canary-monitoring-and-feedback-collection.html](../../web/post-mid/unit-11/07-canary-monitoring-and-feedback-collection.html) | 15 | PASS | 5 | 5/5 | 0 |
| [web/post-mid/unit-11/08-production-incident-to-regression-loop.html](../../web/post-mid/unit-11/08-production-incident-to-regression-loop.html) | 19 | PASS | 6 | 6/6 | 0 |
| [web/post-mid/unit-11/index.html](../../web/post-mid/unit-11/index.html) | 8 | PASS | — | — | 0 |
| [web/post-mid/unit-12/01-vibe-coding-overview-and-paradigm.html](../../web/post-mid/unit-12/01-vibe-coding-overview-and-paradigm.html) | 10 | PASS | — | — | 0 |
| [web/post-mid/unit-12/02-ten-vibe-coding-failure-cases.html](../../web/post-mid/unit-12/02-ten-vibe-coding-failure-cases.html) | 4 | PASS | — | — | 0 |
| [web/post-mid/unit-12/03-agents-md-and-context-hygiene.html](../../web/post-mid/unit-12/03-agents-md-and-context-hygiene.html) | 15 | PASS | — | — | 0 |
| [web/post-mid/unit-12/04-spec-driven-development-pipeline.html](../../web/post-mid/unit-12/04-spec-driven-development-pipeline.html) | 12 | PASS | — | — | 0 |
| [web/post-mid/unit-12/05-practical-ddd-and-brownfield-refactoring.html](../../web/post-mid/unit-12/05-practical-ddd-and-brownfield-refactoring.html) | 16 | PASS | — | — | 0 |
| [web/post-mid/unit-12/06-agentic-tdd-and-anti-tampering.html](../../web/post-mid/unit-12/06-agentic-tdd-and-anti-tampering.html) | 13 | PASS | — | — | 0 |
| [web/post-mid/unit-12/07-harness-skills-ecosystem-and-custom.html](../../web/post-mid/unit-12/07-harness-skills-ecosystem-and-custom.html) | 14 | PASS | — | — | 0 |
| [web/post-mid/unit-12/08-harness-mcp-ecosystem-and-fastmcp.html](../../web/post-mid/unit-12/08-harness-mcp-ecosystem-and-fastmcp.html) | 18 | PASS | — | — | 0 |
| [web/post-mid/unit-12/09-harness-hooks-security-and-quality-gate.html](../../web/post-mid/unit-12/09-harness-hooks-security-and-quality-gate.html) | 16 | PASS | — | — | 0 |
| [web/post-mid/unit-12/10-harness-subagents-and-git-worktree.html](../../web/post-mid/unit-12/10-harness-subagents-and-git-worktree.html) | 14 | PASS | — | — | 0 |
| [web/post-mid/unit-12/11-daypilot-fullstack-backend-and-agent.html](../../web/post-mid/unit-12/11-daypilot-fullstack-backend-and-agent.html) | 21 | PASS | — | — | 0 |
| [web/post-mid/unit-12/12-daypilot-react-frontend-and-browser-e2e.html](../../web/post-mid/unit-12/12-daypilot-react-frontend-and-browser-e2e.html) | 9 | PASS | — | — | 0 |
| [web/post-mid/unit-12/index.html](../../web/post-mid/unit-12/index.html) | 7 | PASS | — | — | 0 |
| [web/pre-mid/reading-guide.html](../../web/pre-mid/reading-guide.html) | 0 | PASS | — | — | 0 |
| [web/pre-mid/unit-01/01-variables-and-types.html](../../web/pre-mid/unit-01/01-variables-and-types.html) | 11 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-01/02-strings-and-formatting.html](../../web/pre-mid/unit-01/02-strings-and-formatting.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-01/03-lists-and-tuples.html](../../web/pre-mid/unit-01/03-lists-and-tuples.html) | 9 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-01/04-dicts-and-sets.html](../../web/pre-mid/unit-01/04-dicts-and-sets.html) | 8 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-01/05-reference-vs-copy.html](../../web/pre-mid/unit-01/05-reference-vs-copy.html) | 8 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-01/06-conditionals.html](../../web/pre-mid/unit-01/06-conditionals.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-01/07-loops-and-comprehension.html](../../web/pre-mid/unit-01/07-loops-and-comprehension.html) | 5 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-01/08-functions-and-mutable-defaults.html](../../web/pre-mid/unit-01/08-functions-and-mutable-defaults.html) | 10 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-01/09-exceptions-and-files.html](../../web/pre-mid/unit-01/09-exceptions-and-files.html) | 10 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-01/10-classes-and-instance-state.html](../../web/pre-mid/unit-01/10-classes-and-instance-state.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-01/11-modules-typing-async-intro.html](../../web/pre-mid/unit-01/11-modules-typing-async-intro.html) | 14 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-01/12-track-b-strategy-factory.html](../../web/pre-mid/unit-01/12-track-b-strategy-factory.html) | 6 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html](../../web/pre-mid/unit-01/13-track-b-adapter-decorator-refactoring.html) | 10 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-01/14-git-basics-branch-worktree.html](../../web/pre-mid/unit-01/14-git-basics-branch-worktree.html) | 9 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-01/15-github-pr-conflict-repro.html](../../web/pre-mid/unit-01/15-github-pr-conflict-repro.html) | 8 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-01/index.html](../../web/pre-mid/unit-01/index.html) | 3 | PASS | — | — | 0 |
| [web/pre-mid/unit-02/01-what-is-llm-and-token.html](../../web/pre-mid/unit-02/01-what-is-llm-and-token.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-02/02-transformer-and-attention.html](../../web/pre-mid/unit-02/02-transformer-and-attention.html) | 3 | PASS | 2 | 2/2 | 0 |
| [web/pre-mid/unit-02/03-first-responses-api.html](../../web/pre-mid/unit-02/03-first-responses-api.html) | 8 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-02/04-prompt-5-elements.html](../../web/pre-mid/unit-02/04-prompt-5-elements.html) | 6 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-02/05-length-limits-and-grounding.html](../../web/pre-mid/unit-02/05-length-limits-and-grounding.html) | 7 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-02/06-fewshot-prompting.html](../../web/pre-mid/unit-02/06-fewshot-prompting.html) | 6 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-02/07-pydantic-structured-output.html](../../web/pre-mid/unit-02/07-pydantic-structured-output.html) | 10 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-02/08-multiturn-conversation.html](../../web/pre-mid/unit-02/08-multiturn-conversation.html) | 14 | PASS | 6 | 6/6 | 0 |
| [web/pre-mid/unit-02/09-temperature-and-token-accounting.html](../../web/pre-mid/unit-02/09-temperature-and-token-accounting.html) | 11 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-02/10-streamlit-basics-text-display.html](../../web/pre-mid/unit-02/10-streamlit-basics-text-display.html) | 6 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-02/11-streamlit-widgets-and-layout.html](../../web/pre-mid/unit-02/11-streamlit-widgets-and-layout.html) | 7 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-02/12-streamlit-rerun-and-session-state.html](../../web/pre-mid/unit-02/12-streamlit-rerun-and-session-state.html) | 7 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-02/13-streamlit-first-chatbot.html](../../web/pre-mid/unit-02/13-streamlit-first-chatbot.html) | 8 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-02/index.html](../../web/pre-mid/unit-02/index.html) | 3 | PASS | — | — | 0 |
| [web/pre-mid/unit-03/01-langchain-models-and-messages.html](../../web/pre-mid/unit-03/01-langchain-models-and-messages.html) | 10 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-03/02-prompt-templates.html](../../web/pre-mid/unit-03/02-prompt-templates.html) | 7 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-03/03-output-parsers-and-lcel-pipe.html](../../web/pre-mid/unit-03/03-output-parsers-and-lcel-pipe.html) | 7 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-03/04-lcel-execution-interface.html](../../web/pre-mid/unit-03/04-lcel-execution-interface.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/05-pdf-loading-and-metadata.html](../../web/pre-mid/unit-03/05-pdf-loading-and-metadata.html) | 6 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/06-chunking-fundamentals.html](../../web/pre-mid/unit-03/06-chunking-fundamentals.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/07-page-boundary-chunking-lab.html](../../web/pre-mid/unit-03/07-page-boundary-chunking-lab.html) | 5 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/08-embeddings-and-similarity.html](../../web/pre-mid/unit-03/08-embeddings-and-similarity.html) | 7 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-03/09-chroma-vectorstore.html](../../web/pre-mid/unit-03/09-chroma-vectorstore.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/10-faiss-comparison-and-filters.html](../../web/pre-mid/unit-03/10-faiss-comparison-and-filters.html) | 9 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-03/11-retriever-and-rag-context.html](../../web/pre-mid/unit-03/11-retriever-and-rag-context.html) | 8 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-03/12-version-citation-and-abstain.html](../../web/pre-mid/unit-03/12-version-citation-and-abstain.html) | 8 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/13-retrieval-metrics-recall-mrr.html](../../web/pre-mid/unit-03/13-retrieval-metrics-recall-mrr.html) | 8 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html](../../web/pre-mid/unit-03/13b-hybrid-search-bm25-and-rrf.html) | 9 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/13c-contextual-retrieval-chunk-enrichment.html](../../web/pre-mid/unit-03/13c-contextual-retrieval-chunk-enrichment.html) | 10 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/14-reranking-with-flashrank.html](../../web/pre-mid/unit-03/14-reranking-with-flashrank.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/14b-multimodal-vision-pdf-table-chart-rag.html](../../web/pre-mid/unit-03/14b-multimodal-vision-pdf-table-chart-rag.html) | 12 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-03/15-three-caches-and-first-trace.html](../../web/pre-mid/unit-03/15-three-caches-and-first-trace.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/16-streamlit-rag-chatbot.html](../../web/pre-mid/unit-03/16-streamlit-rag-chatbot.html) | 8 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-03/index.html](../../web/pre-mid/unit-03/index.html) | 7 | PASS | — | — | 0 |
| [web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html](../../web/pre-mid/unit-04/01-single-call-vs-prompt-chaining.html) | 6 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-04/02-chaining-intermediate-debugging.html](../../web/pre-mid/unit-04/02-chaining-intermediate-debugging.html) | 10 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-04/03-routing-classification.html](../../web/pre-mid/unit-04/03-routing-classification.html) | 8 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-04/04-routing-clarification-and-dispatch.html](../../web/pre-mid/unit-04/04-routing-clarification-and-dispatch.html) | 9 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-04/05-python-async-for-llm.html](../../web/pre-mid/unit-04/05-python-async-for-llm.html) | 9 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-04/06-parallelization-and-partial-retry.html](../../web/pre-mid/unit-04/06-parallelization-and-partial-retry.html) | 6 | PASS | 3 | 3/3 | 0 |
| [web/pre-mid/unit-04/07-orchestrator-dynamic-planning.html](../../web/pre-mid/unit-04/07-orchestrator-dynamic-planning.html) | 10 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-04/08-workers-execution-and-synthesis.html](../../web/pre-mid/unit-04/08-workers-execution-and-synthesis.html) | 9 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-04/09-evaluator-optimizer-loop.html](../../web/pre-mid/unit-04/09-evaluator-optimizer-loop.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-04/10-stopping-conditions-and-guardrails.html](../../web/pre-mid/unit-04/10-stopping-conditions-and-guardrails.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-04/11-streamlit-workflow-inspector.html](../../web/pre-mid/unit-04/11-streamlit-workflow-inspector.html) | 6 | PASS | 3 | 3/3 | 1 |
| [web/pre-mid/unit-04/index.html](../../web/pre-mid/unit-04/index.html) | 2 | PASS | — | — | 0 |
| [web/pre-mid/unit-05/01-state-schema-and-typeddict.html](../../web/pre-mid/unit-05/01-state-schema-and-typeddict.html) | 6 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-05/02-nodes-edges-first-graph.html](../../web/pre-mid/unit-05/02-nodes-edges-first-graph.html) | 8 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-05/03-reducers-overwrite-vs-append.html](../../web/pre-mid/unit-05/03-reducers-overwrite-vs-append.html) | 9 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-05/04-conditional-edges.html](../../web/pre-mid/unit-05/04-conditional-edges.html) | 8 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-05/05-loops-and-termination.html](../../web/pre-mid/unit-05/05-loops-and-termination.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-05/06-messages-state-and-reducer.html](../../web/pre-mid/unit-05/06-messages-state-and-reducer.html) | 7 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-05/07-checkpointer-and-threads.html](../../web/pre-mid/unit-05/07-checkpointer-and-threads.html) | 9 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-05/08-retriever-node-integration.html](../../web/pre-mid/unit-05/08-retriever-node-integration.html) | 8 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-05/09-target-resolution-and-metadata.html](../../web/pre-mid/unit-05/09-target-resolution-and-metadata.html) | 6 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-05/10-evidence-grading-node.html](../../web/pre-mid/unit-05/10-evidence-grading-node.html) | 5 | PASS | 4 | 4/4 | 0 |
| [web/pre-mid/unit-05/11-query-rewrite-and-retry.html](../../web/pre-mid/unit-05/11-query-rewrite-and-retry.html) | 8 | PASS | 6 | 6/6 | 0 |
| [web/pre-mid/unit-05/12-abstain-node-and-full-crag.html](../../web/pre-mid/unit-05/12-abstain-node-and-full-crag.html) | 8 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-05/13-streamlit-graph-path-app.html](../../web/pre-mid/unit-05/13-streamlit-graph-path-app.html) | 12 | PASS | 5 | 5/5 | 3 |
| [web/pre-mid/unit-05/index.html](../../web/pre-mid/unit-05/index.html) | 3 | PASS | — | — | 0 |
| [web/pre-mid/unit-06/01-langsmith-setup-and-first-trace.html](../../web/pre-mid/unit-06/01-langsmith-setup-and-first-trace.html) | 12 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-06/02-tags-metadata-and-filtering.html](../../web/pre-mid/unit-06/02-tags-metadata-and-filtering.html) | 13 | PASS | 7 | 7/7 | 0 |
| [web/pre-mid/unit-06/03-failure-trace-a-vs-b-diagnosis.html](../../web/pre-mid/unit-06/03-failure-trace-a-vs-b-diagnosis.html) | 11 | PASS | 6 | 6/6 | 0 |
| [web/pre-mid/unit-06/04-golden-dataset-design.html](../../web/pre-mid/unit-06/04-golden-dataset-design.html) | 13 | PASS | 7 | 6/6 | 0 |
| [web/pre-mid/unit-06/05-rule-based-evaluators.html](../../web/pre-mid/unit-06/05-rule-based-evaluators.html) | 9 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-06/06-llm-as-judge-groundedness.html](../../web/pre-mid/unit-06/06-llm-as-judge-groundedness.html) | 11 | PASS | 6 | 6/6 | 0 |
| [web/pre-mid/unit-06/07-baseline-lcel-vs-langgraph.html](../../web/pre-mid/unit-06/07-baseline-lcel-vs-langgraph.html) | 11 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-06/08-controlled-experiment.html](../../web/pre-mid/unit-06/08-controlled-experiment.html) | 10 | PASS | 6 | 6/6 | 0 |
| [web/pre-mid/unit-06/09-ship-hold-decision-gate.html](../../web/pre-mid/unit-06/09-ship-hold-decision-gate.html) | 12 | PASS | 5 | 5/5 | 0 |
| [web/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html](../../web/pre-mid/unit-06/10-regression-registration-and-midterm-bridge.html) | 12 | PASS | 6 | 6/6 | 0 |
| [web/pre-mid/unit-06/index.html](../../web/pre-mid/unit-06/index.html) | 3 | PASS | — | — | 0 |

## 7. 재현 스크립트

저장소 소스 대신 이번 임시 폴더에 작성·실행한 스크립트 원문이다. Python 실행 시 PYTHONDONTWRITEBYTECODE=1과 기존 .venv/bin/python을 사용했고, Node 의존성 jsdom은 임시 경로에만 설치했다. pairs.py의 extras는 자동 실패가 아니라 “노트북 단일 셀 원문과 같지 않은 블록” 후보 목록이며 supplements.py가 명시된 역할과 원본 계약으로 6개 모두 허용됨을 별도 검증한다.

<details>
<summary>static.py</summary>

```python
import ast,json,re,hashlib,collections,xml.etree.ElementTree as ET
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
R=Path.cwd(); T=Path(__file__).parent; res={}; issues=collections.defaultdict(list)
class Stack(HTMLParser):
 def __init__(self): super().__init__(); self.stack=[]; self.errors=[]
 def handle_starttag(self,t,a):
  if t not in 'area base br col embed hr img input link meta param source track wbr'.split(): self.stack.append((t,self.getpos()[0]))
 def handle_startendtag(self,t,a): pass
 def handle_endtag(self,t):
  if not self.stack or self.stack[-1][0]!=t: self.errors.append((self.getpos()[0],t,self.stack[-1] if self.stack else None))
  if any(x[0]==t for x in self.stack):
   while self.stack.pop()[0]!=t: pass

def txt(x): return ''.join(x) if isinstance(x,list) else x
htmls=sorted((R/'web').rglob('*.html')); soups={p:BeautifulSoup(p.read_text(),'html.parser') for p in htmls}
nbfiles=sorted((R/'notebooks').glob('unit-*/*.ipynb')); nbs={str(p.relative_to(R)):json.loads(p.read_text()) for p in nbfiles}
res['html_count']=len(htmls); res['notebook_count']=len(nbs); res['cells']=0; res['compile_ok']=0; res['checkpoint_dirs']=[str(p.relative_to(R)) for p in (R/'notebooks').rglob('.ipynb_checkpoints')]
for name,nb in nbs.items():
 for i,c in enumerate(nb['cells'],1):
  if c['cell_type']!='code' or not txt(c['source']).strip():continue
  res['cells']+=1
  try:compile(txt(c['source']),'<cell>','exec',flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT);res['compile_ok']+=1
  except Exception as e:issues['compile'].append([name,i,str(e)])
  if c.get('execution_count') is None:issues['unexecuted'].append([name,i])
  for o in c.get('outputs',[]):
   if o['output_type']=='error':issues['nb_error'].append([name,i,o.get('ename'),o.get('evalue')])
units=collections.defaultdict(lambda:{'pages':0,'spans':0,'tip_lengths':[],'code_lines':0,'hash':0,'slash':0,'dash':0,'ko_comments':0,'blocks':0}); paired=[];matrix=[];jsonblocks=[];bodypaths=[];code_checks=[];out_checks=[]
for p,s in soups.items():
 rel=str(p.relative_to(R)); raw=p.read_text(); unit=next((part for part in p.parts if re.fullmatch('unit-\\d+[a-z]?',part)),'guide');u=units[unit];u['pages']+=1
 st=Stack();st.feed(raw)
 for err in st.errors+[(ln,'unclosed',tag) for tag,ln in st.stack]:issues['tag_stack'].append([rel,*err])
 bodies=s.select('body[data-page]'); bodypaths.extend(b.get('data-page') for b in bodies)
 if len(bodies)!=1:issues['body_count'].append([rel,len(bodies)])
 for h in s.select('span.code-hl'):
  u['spans']+=1;tip=h.get('data-tip','');u['tip_lengths'].append(len(tip.strip()))
  if not tip.strip():issues['missing_raw_tip'].append([rel,h.sourceline,h.get_text()])
  elif len(tip.strip())<20:issues['short_tip'].append([rel,h.sourceline,tip])
  if '\n' in h.get_text():issues['span_newline'].append([rel,h.sourceline])
  if '\n' in tip:issues['tip_decoded_newline'].append([rel,h.sourceline])
  if tip.strip()==h.get_text().strip():issues['tautology_exact'].append([rel,h.sourceline,tip])
 for m in re.finditer(r'data-tip\s*=\s*([\"\'])(.*?)\1',raw,re.S):
  if '\n' in m[2]:issues['tip_raw_newline'].append([rel,raw[:m.start()].count('\n')+1])
 for a in s.select('[href], [src]'):
  for attr in ['href','src']:
   if not a.has_attr(attr):continue
   url=urlsplit(a[attr]); path=unquote(url.path)
   if url.scheme or url.netloc or a[attr].startswith(('data:','javascript:')):continue
   target=(R/'web'/path.lstrip('/') if path.startswith('/') else p.parent/path).resolve() if path else p
   if target.is_dir():target=target/'index.html'
   if not target.exists():issues['broken_links'].append([rel,a.sourceline,a[attr]])
   elif url.fragment and target.suffix=='.html':
    ts=soups.get(target) or BeautifulSoup(target.read_text(),'html.parser')
    if not ts.find(id=unquote(url.fragment)) and not ts.find('a',attrs={'name':unquote(url.fragment)}):issues['broken_anchors'].append([rel,a.sourceline,a[attr]])
 for tabs in s.select('.agent-tabs'):
  bs=tabs.select('.agent-tab-btn');ps=tabs.select('.agent-tab-panel')
  if len(bs)!=3 or len(ps)!=3 or sorted(b.get('data-agent') for b in bs)!=sorted(x.get('data-agent') for x in ps):issues['tabs'].append([rel,tabs.sourceline,len(bs),len(ps)])
 for ci,code in enumerate(s.select('pre > code'),1):
  pre=code.parent; text=code.get_text();hdr=pre.find_previous_sibling();label=hdr.get_text() if hdr and 'code-block-header' in hdr.get('class',[]) else ''
  if 'nb-output-pre' not in pre.get('class',[]):
   u['blocks']+=1
   for line in text.splitlines():
    u['code_lines']+=1; m=re.match(r'\s*(#|//|--)',line)
    if m:u[{'#':'hash','//':'slash','--':'dash'}[m[1]]]+=1;u['ko_comments']+=bool(re.search('[가-힣]',line))
  if re.match(r'^JSON(?:\s*·|\s*$)',label.strip(),re.I):
   try:json.loads(text);ok=True
   except Exception as e:ok=False;issues['json_parse'].append([rel,code.sourceline,label,str(e)])
   jsonblocks.append([rel,code.sourceline,label,ok])
svgfiles=list((R/'web').rglob('*.svg'))
for p in svgfiles:
 try:ET.parse(p)
 except Exception as e:issues['svg'].append([str(p.relative_to(R)),str(e)])
for base in ['web','notebooks','src']:
 for p in (R/base).rglob('*'):
  if not p.is_file() or p.suffix in ['.pyc','.png','.jpg','.pdf']:continue
  try:raw=p.read_text()
  except UnicodeError:continue
  for i,line in enumerate(raw.splitlines(),1):
   m=re.search(r'\._collection|_internal\._config|_resolve_tracing_mode|\b(?:F02|F03|R01|R05|R06)\b',line)
   if m:issues['forbidden'].append([str(p.relative_to(R)),i,m[0]])
nav=re.findall(r'path:\s*"([^"]+)"',(R/'web/assets/js/app.js').read_text())
expected={'/'+str(p.relative_to(R/'web')) for p in htmls}
res.update(spans=sum(u['spans'] for u in units.values()),svg_count=len(svgfiles),nav_count=len(nav),body_count=len(bodypaths),nav_diff=sorted(set(nav)^expected),body_diff=sorted(set(bodypaths)^expected),jsonblocks=jsonblocks,matrix=matrix,issues=dict(issues),units=dict(units))
(T/'static.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in res.items() if k not in ['matrix','units','issues','jsonblocks']},ensure_ascii=False));print('issues:',{k:len(v) for k,v in issues.items()});print('jsonblocks:',len(jsonblocks))
```

</details>

<details>
<summary>pairs.py</summary>

```python
from pathlib import Path
from bs4 import BeautifulSoup
import json,re,difflib,collections
R=Path.cwd();T=Path(__file__).parent
rows=[];code=[];outputs=[];extras=[]
def txt(x):return ''.join(x) if isinstance(x,list) else x
for p in sorted((R/'web').rglob('*.html')):
 s=BeautifulSoup(p.read_text(),'html.parser');badge=s.select_one('.badge-nb');m=re.search(r'notebooks/[^\s]+?\.ipynb',badge.get_text()) if badge else None
 if not m or not (R/m[0]).is_file():continue
 nbpath=m[0];nb=json.loads((R/nbpath).read_text());sources={i:txt(c['source']) for i,c in enumerate(nb['cells'],1) if c['cell_type']=='code'}; streams={i:''.join(txt(o.get('text','')) for o in c.get('outputs',[]) if o['output_type']=='stream') for i,c in enumerate(nb['cells'],1) if c['cell_type']=='code'}
 page=str(p.relative_to(R));cur=None;cr=[];orr=[]
 for c in s.select('pre > code'):
  pre=c.parent;text=c.get_text();h=pre.find_previous_sibling();label=h.get_text() if h else '';line=c.sourceline
  if 'nb-output-pre' in pre.get('class',[]):
   if cur is None:outputs.append({'page':page,'line':line,'error':'no previous cell'});continue
   expected=streams[cur];diff=list(difflib.unified_diff(expected.splitlines(keepends=True),text.splitlines(keepends=True),fromfile='notebook',tofile='html'))
   row={'page':page,'line':line,'nb':nbpath,'cell':cur,'exact':text==expected,'html_len':len(text),'nb_len':len(expected),'rstrip_newline':text==expected.rstrip('\n'),'strip':text.strip()==expected.strip(),'whitespace_only':re.sub(r'\s+','',text)==re.sub(r'\s+','',expected),'diff':diff[:22] if text!=expected else [],'label':label}
   outputs.append(row);orr.append(row)
  elif h and 'code-block-header' in h.get('class',[]):
   matches=[i for i,source in sources.items() if source==text]
   if matches:cur=matches[0];row={'page':page,'line':line,'nb':nbpath,'cell':cur,'exact':True};code.append(row);cr.append(row)
   else:extras.append({'page':page,'line':line,'label':label,'text':text})
 rows.append({'page':page,'nb':nbpath,'code':len(cr),'output':len(orr),'output_exact':sum(x['exact'] for x in orr)})
result={'pages':rows,'code':code,'outputs':outputs,'extras':extras};(T/'pairs.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print('pages',len(rows),'code exact',len(code),'outputs',len(outputs),'exact',sum(x.get('exact',False) for x in outputs),'extras',len(extras));print('mismatch kinds',collections.Counter('newline' if r['rstrip_newline'] else 'strip' if r['strip'] else 'whitespace' if r['whitespace_only'] else 'CONTENT' for r in outputs if not r['exact']));print('extras',[(r['page'],r['line'],r['label']) for r in extras]);print('content differences',json.dumps([r for r in outputs if not r.get('whitespace_only',False)],ensure_ascii=False,indent=2))
```

</details>

<details>
<summary>supplements.py</summary>

```python
from pathlib import Path
from bs4 import BeautifulSoup
import json,re,ast
R=Path.cwd();T=Path(__file__).parent;rows=[];normal=0;errors=[]
anchors={
 ('apps/unit-05/01_langgraph_rag_app.py','badges'):['def _render_path_badges(visited_nodes: List[str]) -> str:','color_map','enumerate(visited_nodes)','def render_app() -> None:','build_crag_graph(persist_name="chroma_u05_app")'],
 ('apps/unit-05/01_langgraph_rag_app.py','panel'):['with right_col:','_render_path_badges(result["visited_nodes"])','result["filtered_docs"]','cited_pages','d.page_content.strip()','result["grade_logs"]'],
 ('apps/unit-09/static/index.html','js'):['const preservedApproval = activeApproval;','const preservedDesc = descEl.textContent;','const preservedCardDisplay = cardEl.style.display;','if (!resp.ok)','activeApproval = Object.freeze({','threadInput.addEventListener("change", restorePendingApproval);','document.addEventListener("DOMContentLoaded", restorePendingApproval);']}
for p in sorted((R/'web').rglob('*.html')):
 s=BeautifulSoup(p.read_text(),'html.parser');b=s.select_one('.badge-nb');m=re.search(r'notebooks/[^\s]+?\.ipynb',b.get_text()) if b else None
 if not m or not (R/m[0]).is_file():continue
 nb=json.loads((R/m[0]).read_text());sources=[''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code']
 for pre in s.select('pre'):
  h=pre.find_previous_sibling();c=pre.find('code',recursive=False)
  if not h or 'code-block-header' not in h.get('class',[]) or c is None:continue
  role=pre.get('data-code-role');assert h.get('data-code-role')==role,(p,pre.sourceline)
  text=c.get_text()
  if role!='supplement':assert text in sources,(p,pre.sourceline);normal+=1;continue
  for k in ['data-code-role','data-source-file','data-source-kind']:assert pre.get(k)==h.get(k),(p,k)
  src=pre.get('data-source-file');kind=pre.get('data-source-kind');row={'page':str(p.relative_to(R)),'line':pre.sourceline,'source':src,'kind':kind,'status':'PASS'}
  assert bool(src)!=bool(kind)
  if src:
   sp=(R/src).resolve();assert sp.is_relative_to(R/'apps') and sp.is_file()
   source=sp.read_text();key='badges' if 'def _render_path_badges' in text else 'panel' if 'with right_col:' in text else 'js';aa=anchors[src,key]
   for a in aa:assert a in text and a in source,(p,a)
   row['anchor_count']=len(aa);row['source_lines']=[source[:source.index(a)].count('\n')+1 for a in aa]
   if src.endswith('.py'):compile(text,'<supplement>','exec',flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
  else:
   assert kind=='terminal-command' and h.get_text().startswith('Bash')
   for target in re.findall(r'(?:apps/[\w./-]+\.py|deploy/[\w./-]+\.(?:yml|example))',text):assert (R/target).is_file(),target
   row['referenced_files_exist']=True
  rows.append(row)
assert normal==577 and len(rows)==6 and sum(bool(r['source']) for r in rows)==3
(T/'supplements.json').write_text(json.dumps({'normal':normal,'supplements':rows,'errors':errors},ensure_ascii=False,indent=2));print(json.dumps({'normal':normal,'supplements':rows,'errors':errors},ensure_ascii=False))
```

</details>

<details>
<summary>dom.cjs</summary>

```javascript
const fs=require('fs'),path=require('path');const {JSDOM,VirtualConsole}=require('jsdom');
const root=process.cwd(),temp=__dirname,app=fs.readFileSync('web/assets/js/app.js','utf8'),css=fs.readFileSync('web/assets/css/style.css','utf8');
const files=fs.readdirSync('web',{recursive:true}).filter(x=>x.endsWith('.html')).sort();
const result={pages:0,codeBlocks:0,copyChecks:0,groups:0,spans:0,missingFinalTip:[],failures:[],multiGroups:0,multilineGroups:0,codeFormatting:0,strongFormatting:0,agentTabs:0,ioPanels:0,headers:0,pagesDetail:[]};
function check(ok,kind,file,detail){if(!ok)result.failures.push({kind,file,detail});}
(async()=>{
for (const f of files){
 const file='web/'+f;let clip=null;let errors=[];const vc=new VirtualConsole();vc.on('jsdomError',e=>errors.push(e.message));
 const dom=new JSDOM(fs.readFileSync(file,'utf8'),{url:'https://qa.invalid/'+f,runScripts:'outside-only',pretendToBeVisual:true,virtualConsole:vc});const w=dom.window,d=w.document;
 w.CSS={escape:s=>s};w.HTMLElement.prototype.scrollIntoView=function(){};w.scrollTo=()=>{};
 Object.defineProperty(w.navigator,'clipboard',{value:{writeText:t=>{clip=t;return Promise.resolve();}}});
 const codes=Array.from(d.querySelectorAll('pre > code')),original=codes.map(x=>x.textContent);
 w.eval(app);await new Promise(resolve=>w.addEventListener('load',resolve,{once:true}));
 const style=d.createElement('style');style.textContent=css;d.head.appendChild(style);
 check(errors.filter(x=>!x.includes('CSS stylesheet')).length===0,'runtime',file,errors);
 codes.forEach((c,i)=>check(c.textContent===original[i],'textContent',file,i));result.codeBlocks+=codes.length;
 const spans=Array.from(d.querySelectorAll('span.code-hl'));result.spans+=spans.length;
 spans.forEach(s=>{if(!(s.dataset.tip||'').trim())result.missingFinalTip.push({file,text:s.textContent});});
 const pop=d.querySelector('#code-hl-popover');let pg=0;
 for(const pre of d.querySelectorAll('pre')){
  const interactive=[...pre.querySelectorAll('span.code-hl.code-hl-interactive[data-tip]')],groups=[...new Set(interactive.map(s=>s.dataset.hlGroup))];
  const header=pre.previousElementSibling;
  if(header?.classList.contains('code-block-header')){
   result.headers++;const actions=header.querySelector('.code-header-actions');check(!!actions,'headerActions',file,pre.textContent.slice(0,50));
   if(interactive.length)check(header.querySelector('.code-hl-hint')?.textContent==='💡 강조 줄 클릭 시 해설','hint',file,pre.textContent.slice(0,50));
   const copy=header.querySelector('.copy-btn');check(!!copy,'copyButton',file,'');if(copy){copy.click();await Promise.resolve();check(clip===pre.textContent,'clipboard',file,pre.textContent.slice(0,50));result.copyChecks++;}
  }
  for(let gi=0;gi<groups.length;gi++){
   const group=interactive.filter(s=>s.dataset.hlGroup===groups[gi]);const s=group[0];s.click();
   check(pop?.classList.contains('open'),'open',file,s.textContent);
   const expected=group.map(s=>s.textContent.trim()).filter(Boolean).slice(0,3).join('\n')+(group.map(s=>s.textContent.trim()).filter(Boolean).length>3?'\n...':'');
   check(d.querySelector('#code-hl-popover-snippet')?.textContent===expected,'snippet',file,s.textContent);
   const body=d.querySelector('#code-hl-popover-body');const tip=s.dataset.tip;
   check(body?.textContent===tip.replace(/`([^`]+)`/g,'$1').replace(/\*\*([^*]+)\*\*/g,'$1'),'body',file,tip);
   if(/`([^`]+)`/.test(tip)){result.codeFormatting++;check(!!body.querySelector('code'),'codeFormat',file,tip);}
   if(/\*\*([^*]+)\*\*/.test(tip)){result.strongFormatting++;check(!!body.querySelector('strong'),'strongFormat',file,tip);}
   if(groups.length>1){check(d.querySelector('#code-hl-popover-step').textContent===`${gi+1} / ${groups.length}`,'step',file,groups.length);result.multiGroups++;
    if(gi<groups.length-1){d.querySelector('#code-hl-next-btn').click();check(d.querySelector('#code-hl-popover-step').textContent===`${gi+2} / ${groups.length}`,'next',file,gi);d.querySelector('#code-hl-prev-btn').click();check(d.querySelector('#code-hl-popover-step').textContent===`${gi+1} / ${groups.length}`,'prev',file,gi);}
   }
   if(group.length>1)result.multilineGroups++;
   d.querySelector('#code-hl-close-btn').click();check(!pop.classList.contains('open'),'close',file,'');
   s.click();d.dispatchEvent(new w.KeyboardEvent('keydown',{key:'Escape',bubbles:true}));check(!pop.classList.contains('open'),'escape',file,'');
   s.dispatchEvent(new w.KeyboardEvent('keydown',{key:'Enter',bubbles:true}));check(pop.classList.contains('open'),'enter',file,'');d.body.click();check(!pop.classList.contains('open'),'outside',file,'');
   result.groups++;pg++;
  }
 }
 for(const tabs of d.querySelectorAll('.agent-tabs')){for(const b of tabs.querySelectorAll('.agent-tab-btn')){b.click();check(tabs.querySelector('.agent-tab-panel.active')?.dataset.agent===b.dataset.agent,'tabSwitch',file,b.dataset.agent);}result.agentTabs++;}
 codes.forEach((c,i)=>check(c.textContent===original[i],'textAfterInteraction',file,i));
 result.ioPanels+=d.querySelectorAll('.io-panel').length;result.pages++;result.pagesDetail.push({file,codeBlocks:codes.length,spans:spans.length,groups:pg});dom.window.close();
 if(result.pages%20===0)console.log('tested',result.pages);
}
fs.writeFileSync(path.join(temp,'dom.json'),JSON.stringify(result,null,2));console.log(JSON.stringify({...result,pagesDetail:undefined}));
})();
```

</details>

<details>
<summary>fixtures.cjs</summary>

```javascript
const fs=require('fs');const {JSDOM}=require('jsdom');
const app=fs.readFileSync('web/assets/js/app.js','utf8'),css=fs.readFileSync('web/assets/css/style.css','utf8');
const modes=['Python','SQL','JSON','TypeScript'];const lines=['x = 1','SELECT id FROM orders WHERE id = 1;','"enabled": true,','const x: number = 1;'];let results=[];
(async()=>{for(let i=0;i<modes.length;i++){
 const dom=new JSDOM('<body data-page="/index.html"><div class="code-block-header">'+modes[i]+'</div><pre><code><span class="code-hl" data-tip="첫 줄 **핵심** `설명` &lt;img src=x onerror=alert(1)&gt;">'+lines[i]+'</span>\n<span class="code-hl">inherited</span>\n\n<span class="code-hl" data-tip="두 번째 그룹은 별도 해설을 표시합니다.">last</span></code></pre></body>',{url:'https://qa.invalid',runScripts:'outside-only',pretendToBeVisual:true});
 const w=dom.window,d=w.document;w.CSS={escape:s=>s};w.HTMLElement.prototype.scrollIntoView=function(){};w.HTMLElement.prototype.getBoundingClientRect=function(){return {top:200,bottom:220,left:100,right:320,width:220,height:20}};
 const code=d.querySelector('pre code'),original=code.textContent;w.eval(app);await new Promise(r=>w.addEventListener('load',r,{once:true}));const style=d.createElement('style');style.textContent=css;d.head.appendChild(style);
 const pop=d.querySelector('#code-hl-popover'),sp=[...code.querySelectorAll('.code-hl')];let closed=w.getComputedStyle(pop);let closedStyle=[closed.opacity,closed.pointerEvents];sp[0].click();let opened=w.getComputedStyle(pop);let header=w.getComputedStyle(d.querySelector('.code-block-header'));let row={mode:modes[i],textPreserved:original===code.textContent,highlighted:code.dataset.vscodeHighlighted==='1',inherited:sp[0].dataset.tip===sp[1].dataset.tip&&sp[0].dataset.hlGroup===sp[1].dataset.hlGroup,groups:d.querySelector('#code-hl-popover-step').textContent,escapedMarkup:!d.querySelector('#code-hl-popover-body img'),closedStyle,openStyle:[opened.opacity,opened.pointerEvents],headerStyle:[header.display,header.justifyContent],placement:pop.dataset.placement};results.push(row);dom.window.close();}
fs.writeFileSync(__dirname+'/fixtures.json',JSON.stringify(results,null,2));console.log(JSON.stringify(results));})();
```

</details>

## 8. 노트북 SHA-256 전후 동일 목록

<details>
<summary>132개 노트북 개별 SHA-256</summary>

| 노트북 | SHA-256 (이번 시작=종료) |
|---|---|
| `notebooks/unit-01/01_variables_and_types.ipynb` | `bc379565fb46ca5d0139f624c363ec6a78f1d9f8008c00fc71ec0c90ebbc870a` |
| `notebooks/unit-01/02_strings_and_formatting.ipynb` | `f1408ca28a3f879422944cb5cb5418fd05a082c42b085b3eca925b49a906f294` |
| `notebooks/unit-01/03_lists_and_tuples.ipynb` | `dd01a134b2f0db756d39b4e32abbb8c0a16ea029f097e3cc2df4006cf1685ffc` |
| `notebooks/unit-01/04_dicts_and_sets.ipynb` | `2e2a7f4da2e89ef91299367f212f3bd120f3403d8124193daeef03c6e87b985c` |
| `notebooks/unit-01/05_reference_vs_copy.ipynb` | `a20801a7da0cc8d8ed7e646beb789810c49c3299d8f43c868e1d061ecc7da8cb` |
| `notebooks/unit-01/06_conditionals.ipynb` | `d13200a743c2c40832b471f46a298dd3f9b0495ee5ccfc0365bb31645c210d1d` |
| `notebooks/unit-01/07_loops_and_comprehension.ipynb` | `76528020eaf958087b8916d632d538b017e87cdd063e2dfdbb417bca522f9a43` |
| `notebooks/unit-01/08_functions_and_mutable_defaults.ipynb` | `48355de065d04e1dc8c34043b9a5161f866b9f26806886ad63951fbaf7df9c9d` |
| `notebooks/unit-01/09_exceptions_and_files.ipynb` | `296b876e3ced44d85c7caa1a3c4a148ea7821f39e22af4df7774d060a2d1dc91` |
| `notebooks/unit-01/10_classes_and_instance_state.ipynb` | `784a01a2ddcf2ed4c9355c4416f7d664b44faff2e89b9dbdc54e0da05f5c3426` |
| `notebooks/unit-01/11_modules_typing_async_intro.ipynb` | `32744d10821957cda080aa3210f9749edf8a0ef4729a67033f930dae26af73e1` |
| `notebooks/unit-01/12_track_b_strategy_factory.ipynb` | `80ce048238204f7a95ddceb65bdf104257af05155628d30026221c8057aa939c` |
| `notebooks/unit-01/13_track_b_adapter_decorator_refactoring.ipynb` | `46af7567b7d424000be1eb666146fbcd340c12ea77319458f52e4e93b0bd8842` |
| `notebooks/unit-01/14_git_basics_branch_worktree.ipynb` | `4a9243c60306b19aa711d3d00f28dc41a06263e5e883bfe6c80c6bcb19ae70cf` |
| `notebooks/unit-01/15_github_pr_conflict_repro.ipynb` | `361efbbd819ced8a74d03bf01ef7c43fc7cbe8c5fa6e18baf6b42adcad625e24` |
| `notebooks/unit-02/01_what_is_llm_and_token.ipynb` | `8da6114b8df6ac60194fe03cf9fa14fc4f4a43516270c09835322ef98817fd08` |
| `notebooks/unit-02/02_transformer_and_attention.ipynb` | `c1eabe07d96ed6dd9c47eeb216694cdd7d5327ebd71f6a6c706cf83039fe31b1` |
| `notebooks/unit-02/03_first_responses_api.ipynb` | `883a292dcf0df45927e6f4485725c22ee71701ceae8bb4012a16131779aeb2c6` |
| `notebooks/unit-02/04_prompt_5_elements.ipynb` | `85f4076de765fe7389feb960d49057680302b89e03f4988e559b24d9ce34b13f` |
| `notebooks/unit-02/05_length_limits_and_grounding.ipynb` | `2982ae959b562a869ab3d5f654d287b58c7822a751cfcf2aeeb192452b6f88ec` |
| `notebooks/unit-02/06_fewshot_prompting.ipynb` | `27b553a70a2a604e611989013fdb20751ed8157a7d75e9c06b52f9947aa8f874` |
| `notebooks/unit-02/07_pydantic_structured_output.ipynb` | `869ab8c9423c4c9cc15b3d3cd8004a9bfbb50e3374aca203835ae7c17be19375` |
| `notebooks/unit-02/08_multiturn_conversation.ipynb` | `1ee63e99efc28ab07abdeb999e62c7feace4ae7fc5077346734f14c72a3bdef2` |
| `notebooks/unit-02/09_temperature_and_token_accounting.ipynb` | `4c7aa7a73add83469aa85b831b74318ab42e52cc8f7dca0fc78f26c47c7624dc` |
| `notebooks/unit-02/10_streamlit_basics_text_display.ipynb` | `06fbb38602f155fcb0d7658fa7de9fe01ab0c64bad30d39dc6b625879b798ebc` |
| `notebooks/unit-02/11_streamlit_widgets_and_layout.ipynb` | `f2de8c7e4c069487181e4b72ecbc9e2518e9e356e32f0eb91e8c773e508e53e5` |
| `notebooks/unit-02/12_streamlit_rerun_and_session_state.ipynb` | `edc9555f62896bad021f1e8bd50a47dafbda695244dfac90cfb516843a639395` |
| `notebooks/unit-02/13_streamlit_first_chatbot.ipynb` | `b313c52b46bb6d8f9c68c0e3ef02095a3e5822062a63165b642937b3238bc8ff` |
| `notebooks/unit-03/01_langchain_models_and_messages.ipynb` | `54bcb490275dcf8bf30602a7066f108dbcc828c7523473f430c94c55674dd804` |
| `notebooks/unit-03/02_prompt_templates.ipynb` | `a4e2e1d8b483e1ce3dec09298ed6a7707afd92bffcf0914c894d9fee40f106b8` |
| `notebooks/unit-03/03_output_parsers_and_lcel_pipe.ipynb` | `a3351b18e0597a60e898682759b6c3d2c554606af098029ae5d59b09efb6ad76` |
| `notebooks/unit-03/04_lcel_execution_interface.ipynb` | `eb3686f2e35e63f1fec2388bfda65a0fb1fd9016151ea9a65a6efb7e787585a1` |
| `notebooks/unit-03/05_pdf_loading_and_metadata.ipynb` | `8db784182502dd5d9aaee970216cce75cb78b61197c524cdbb7c8c24fe7201de` |
| `notebooks/unit-03/06_chunking_fundamentals.ipynb` | `7d2e2af3aab2745e3ff600e7e167316a36df67e54f44e262452f2c82c4c7b15f` |
| `notebooks/unit-03/07_page_boundary_chunking_lab.ipynb` | `f2aeb714fe9df5f7ca8c354f6b414520b0ad8dc0b32ac8dd9954cd787ded7a24` |
| `notebooks/unit-03/08_embeddings_and_similarity.ipynb` | `e60c4630f7d25d18c0b260d8c4352ed2078fcb21a6a29584152abeb972ad2fd1` |
| `notebooks/unit-03/09_chroma_vectorstore.ipynb` | `c48c98d1e8d738721fcd21abf704e200889706b4e10892592d079691767200eb` |
| `notebooks/unit-03/10_faiss_comparison_and_filters.ipynb` | `8cf61dd84faacad2715d8dd632e78b77fb2f775bf828987a8873b335cc9adcf7` |
| `notebooks/unit-03/11_retriever_and_rag_context.ipynb` | `ff59649cd5f5d622b2f59315a258f6f89342bb239ebc84a002cfd8f8ea1c0c85` |
| `notebooks/unit-03/12_version_citation_and_abstain.ipynb` | `9491ba4c9a26edcf32afd242ee27203fdce59983a2ac0396166bb3fcfcc27557` |
| `notebooks/unit-03/13_retrieval_metrics_recall_mrr.ipynb` | `e15564e7ffa99bd930f6bf5037fb8d11348aa26ea48f1821af830ec03109733a` |
| `notebooks/unit-03/13b_hybrid_search_bm25_and_rrf.ipynb` | `8249b57454c4cfd497bb7f0315afd743fc5cabfe218fd88eb8a6580e4e862ad8` |
| `notebooks/unit-03/13c_contextual_retrieval_chunk_enrichment.ipynb` | `8bad5ab520506897fd28275a09dd32785c97faa1997a2353a984ab8afed9cd6c` |
| `notebooks/unit-03/14_reranking_with_flashrank.ipynb` | `2f469a44c37798bd2a70a3a70483c1ea8a42f5bbe2a154350f36ecdeb52a314f` |
| `notebooks/unit-03/14b_multimodal_vision_pdf_table_chart_rag.ipynb` | `d69c0bd1e6b8fa95e10b9b1324ac069e63333743789259e74c182c08f32918a0` |
| `notebooks/unit-03/15_three_caches_and_first_trace.ipynb` | `73ae204140a72df0b423f8536f164901a18aa6b18a950ee5f6336d5faf799ece` |
| `notebooks/unit-03/16_streamlit_rag_chatbot.ipynb` | `818e5d538bfe77f8b24d9b29f0710366db31c7b92a2b17e22f5ff4d33d8f7bd8` |
| `notebooks/unit-04/01_single_call_vs_prompt_chaining.ipynb` | `2e969ffa3d5a4fece65605e9fe696d22df903f04b1afd3ed99b26a173fc94833` |
| `notebooks/unit-04/02_chaining_intermediate_debugging.ipynb` | `49cc69f2daadfe1cd7fe084968eb011033d941f7f5ede61c4c97e925669216fc` |
| `notebooks/unit-04/03_routing_classification.ipynb` | `33678359e3cff4a0f4733f002d31c1891c0bc8ba7c5388e40820b338f0f65575` |
| `notebooks/unit-04/04_routing_clarification_and_dispatch.ipynb` | `611d96a787204aa6adf4641fdbad78783c220c75a8ccbacb75661a4e5296df76` |
| `notebooks/unit-04/05_python_async_for_llm.ipynb` | `2b1cda359fc603a9302bd9aa3d5dad432a246bd597724815f0f03bb666130f98` |
| `notebooks/unit-04/06_parallelization_and_partial_retry.ipynb` | `7938deeec1712482fdd71521968609e87d07f3aed4b48971ff5cd7d2dc866b20` |
| `notebooks/unit-04/07_orchestrator_dynamic_planning.ipynb` | `d243b5c3ffa1e1d498030ced207676567f1a96f1b4b25c7968e57ee753e8292c` |
| `notebooks/unit-04/08_workers_execution_and_synthesis.ipynb` | `8ed873433e3aeb696dc2da42e63f784f1894e12f632c603ebf12c306f709b864` |
| `notebooks/unit-04/09_evaluator_optimizer_loop.ipynb` | `108821c09ac5f88c89ad088ef5aebb5d870bebd04945c43952c209c710e9f9d2` |
| `notebooks/unit-04/10_stopping_conditions_and_guardrails.ipynb` | `6ff6e72488c3969d914468984763a35b99c52573bec11277c5ca3fa49e8ce483` |
| `notebooks/unit-04/11_streamlit_workflow_inspector.ipynb` | `ef02c91a4482e721aab7d0a62395ab8977b7190297f92d20ffe4a8d3648671b8` |
| `notebooks/unit-05/01_state_schema_and_typeddict.ipynb` | `9e50b6da359a8821d0370781fd048787af77883a425e8f5996084ccf3d45eac3` |
| `notebooks/unit-05/02_nodes_edges_first_graph.ipynb` | `a8cf55bab0a4851ed813d773972719c7bbef60dd0c60c23f60d6421e16793925` |
| `notebooks/unit-05/03_reducers_overwrite_vs_append.ipynb` | `07bd7f7e94e4586ee317d1fba35c5df83a3ad9707656ceab4def6609212d2a7c` |
| `notebooks/unit-05/04_conditional_edges.ipynb` | `48b209c61f5570631230619dd00758072f9fbf8f47def3363962912f651fd844` |
| `notebooks/unit-05/05_loops_and_termination.ipynb` | `4534af75e457c22b90bfb79061b50d0caddafefe998649fdef41820fa75f21fa` |
| `notebooks/unit-05/06_messages_state_and_reducer.ipynb` | `f6f13010a96c4570b3722a0af473fd6d5d27734b72e3d6276969832f6c176218` |
| `notebooks/unit-05/07_checkpointer_and_threads.ipynb` | `34f07aa97aecff23c43335a7ab98fe3b4e87b32a7e45c8aac6c56208b0c49a32` |
| `notebooks/unit-05/08_retriever_node_integration.ipynb` | `453a0d3d3ed3d3fd35eb5f2ffda046dbaa66e37651f15a7bcea660adc718741d` |
| `notebooks/unit-05/09_target_resolution_and_metadata.ipynb` | `19fe62fc3eb591edeb75e24357f38d94149ce110e93327af8376ba970d8d5cbc` |
| `notebooks/unit-05/10_evidence_grading_node.ipynb` | `bfec6052ec4bd793b8a7bcf12882d3359f10e222a0f39ef92c4a4cf3ff7f3298` |
| `notebooks/unit-05/11_query_rewrite_and_retry.ipynb` | `3658322109cacba3d33a1304238eb2907f535b2a394fef4e92752604baa561c3` |
| `notebooks/unit-05/12_abstain_node_and_full_crag.ipynb` | `6e016202abf9954af1a2dc1dd87da86aea70e81851586c65422105e1ebb2fbcf` |
| `notebooks/unit-05/13_streamlit_graph_path_app.ipynb` | `ea73b6fecff4b2daf793ff79aa7bb058dfcec44ae24c380e99cb0aee8a3bfcf4` |
| `notebooks/unit-06/01_langsmith_setup_and_first_trace.ipynb` | `80f749d9f2e4ba721c9a93ae4d791be128c9fd6efd138eb15d564dc2c0adf218` |
| `notebooks/unit-06/02_tags_metadata_and_filtering.ipynb` | `a8f3af94647167621741c9c1598ab5757d5d66ec39f7bd729d3769fe5da4f002` |
| `notebooks/unit-06/03_failure_trace_a_vs_b_diagnosis.ipynb` | `d103ff7f14049b33ec1aad546524063278231dab8054132c92f8efce86af19b1` |
| `notebooks/unit-06/04_golden_dataset_design.ipynb` | `d2dced9ae3bffa2e21de79a4405f88cf547d50aa1f64da815cf250c19f912a30` |
| `notebooks/unit-06/05_rule_based_evaluators.ipynb` | `1866b6beb790c8b55ece0cf2201bd3d11f665df0e5d8f2b272f313fb5d28d3cb` |
| `notebooks/unit-06/06_llm_as_judge_groundedness.ipynb` | `324dade3d1305b006640c4a40ad97bcc80d292a5e9d1b5b640ddaaff740f4c5f` |
| `notebooks/unit-06/07_baseline_lcel_vs_langgraph.ipynb` | `33c13c98a40906fbdd1d4fee3c3cc3e94cdd9960106cd662f09f357ac51d13a5` |
| `notebooks/unit-06/08_controlled_experiment.ipynb` | `7500194c56ea39f5162edaa3e84b33be7ae85e9e1b1f42003e0086ec7884cd4d` |
| `notebooks/unit-06/09_ship_hold_decision_gate.ipynb` | `db8bfeab02ed6542bf5c23e16d28e60cd0dfac86d44eff47f9369d97015e562a` |
| `notebooks/unit-06/10_regression_registration_and_midterm_bridge.ipynb` | `a42537481ac5d7d4d9a0731a41e9ed0be41d8cdb3d05ce80ec8b55e24619e019` |
| `notebooks/unit-07/01_postgres_setup_and_relational_schema.ipynb` | `4a92afaed5a3ad2e1aab7c239cb84df6cd6302e5a589a112b52170880d4398db` |
| `notebooks/unit-07/02_sql_select_where_order.ipynb` | `a3b7f7b751b301566ba9dbac2a36c257a7950c7089ca1810e8c76eb52233d7bd` |
| `notebooks/unit-07/03_sql_join_and_group_by.ipynb` | `f9a3e03061dd969793e7873c076d66626ac942d8744f19e89ecd47f80cade3c3` |
| `notebooks/unit-07/04_dml_parameter_binding_and_sql_injection.ipynb` | `b485a58681ca4cc7ba3354a76a47510d37090f5431985ba436b81a73559fab59` |
| `notebooks/unit-07/05_transactions_commit_rollback_isolation.ipynb` | `d0a1d893d60cae91ef9dab26b3333f420f0096240dfc1eb6714c59587832bf55` |
| `notebooks/unit-07/06_async_psycopg_pool_and_session_lifecycle.ipynb` | `10d10d17ecc93224f598144c11c57f819ebab48a405e09ac556b54285d2c4b7d` |
| `notebooks/unit-08/01_function_calling_and_tool_loop.ipynb` | `872d67131bca38e10da501b3d2b708fe199cce0d406077fd83b87d5d55641592` |
| `notebooks/unit-08/02_retriever_tool_and_db_read_tools.ipynb` | `807f0934fe119de65ec20f4df2cd5d1da16767f168d99c5b84da170e44e10190` |
| `notebooks/unit-08/03_toolnode_and_create_agent.ipynb` | `29e568b41b74cb4200a5342b043e0ee08ca43140510f9f7c6efe6b0e68098cdb` |
| `notebooks/unit-08/03b_agentic_workflows_5stages_with_create_agent.ipynb` | `d480849d61b769f946f98be7846a683ec1c85565fcfe7d8babaf04e1c8ce211d` |
| `notebooks/unit-08/04_skill_progressive_disclosure_basics.ipynb` | `16ba3f09fa3c5abd32e50c8cd2b626a7861f261ae7f707c1b8b43f95336c7445` |
| `notebooks/unit-08/05_skill_routing_and_token_budget.ipynb` | `af614548243a1fa1f5f83934ee8c71516d4c51f08e479d9ae82131c2f97fdd0f` |
| `notebooks/unit-08/06_short_term_compaction_trim_and_summary.ipynb` | `f21be18f338dd8a2b10bbd1d1cdfdd2627cf6220bfceec98aef6c7ccf05cb801` |
| `notebooks/unit-08/07_long_term_memory_store_and_namespaces.ipynb` | `486317997d0972ee81475e4f51c9cd45c59e8dcc9b689e1cd2f0bd331d2a5f09` |
| `notebooks/unit-08/08_runtime_context_and_3step_isolation_test.ipynb` | `112be5cdfb17f28e50aa8b3622276f7691ac7e9625f88954d00ed7202e3acd0d` |
| `notebooks/unit-08/09_mcp_architecture_and_fastmcp_server.ipynb` | `4da6883181bdc11c7ee7c067eaf0598b389c38bb8cb37494180345526ae4f4e7` |
| `notebooks/unit-08/10_mcp_client_and_tool_exposure_control.ipynb` | `7dbe06f2dcaffdff9baaf04a2bf91a43d9a091e60c28988f3c9f25bedff22c89` |
| `notebooks/unit-08/11_subagent_delegation_and_context_isolation.ipynb` | `ec115814d1a1f3e2b50ec4270d3d0f7cf037723ba041bdbb4e569a8412477c9a` |
| `notebooks/unit-08/12_single_vs_subagent_token_and_trace_audit.ipynb` | `a8ff75aa4574f7fcd133bb75600fe32c500ce1f91b9838e7d63a4ca7cdc1e4c8` |
| `notebooks/unit-08/13_read_write_separation_and_hitl_interrupt.ipynb` | `b43fe9e085372a00aca65fcd771d3270740c5733d2c22a8bd7dbe69c9b02c587` |
| `notebooks/unit-08/14_indirect_prompt_injection_and_pii_guardrails.ipynb` | `847398e5b065fb76b5621b0869a98856ab16cffe5ebd7d75863d2c547ccafe03` |
| `notebooks/unit-08/15_gev_verification_and_typesafe_contracts.ipynb` | `83779cab4b816d870f18b4ac3bdec5f5b05ae6579d93ca8c99f901e13d845796` |
| `notebooks/unit-08/16_agent_trajectory_and_state_assertion_intro.ipynb` | `60d1457cada80f0009aa6eb5874c7dc68775d0c8272ef77e4feaf66418cfbc3a` |
| `notebooks/unit-09/01_pgvector_migration_and_chroma_comparison.ipynb` | `b7ef6f871a641014a6e134dff84796e147314765bc7d35de6b680622605bcce1` |
| `notebooks/unit-09/02_postgressaver_and_postgresstore_persistence.ipynb` | `d49ea2d705648006d302eb6940399fd2bd3fb990784f634df703f63341e11f12` |
| `notebooks/unit-09/03_fastapi_async_lifespan_and_pydantic_contracts.ipynb` | `44dc18f2a4950e135cd3ed05586fb09de4cca208e380714f1d1ff90deee3cf44` |
| `notebooks/unit-09/04_sse_streaming_and_hitl_resume_endpoints.ipynb` | `b49131f47146c49ee02efe3d3a4fed3e37e8061cf509dedf3e27af6ef540f43b` |
| `notebooks/unit-09/05_session_auth_and_thread_ownership_guard.ipynb` | `33722c04a6be875a04f1f5e6c5acea308cffde1509a305dc186cc42b25629022` |
| `notebooks/unit-09/06_web_dom_events_and_state_rendering.ipynb` | `0482c9d1dbf2c3bec25258dd18ef48d412909bda993579ce946f3c96d757616f` |
| `notebooks/unit-09/07_fetch_sse_stream_reader_and_error_ui.ipynb` | `0e56d7cfd0d0eaa9e79beee04c8367b9c4162867da7ca4653272a00414fbed5d` |
| `notebooks/unit-09/08_hitl_approval_card_and_end_to_end_ui.ipynb` | `2112d36b7a097cbe22849f72856b5404b71222bcd971651fbca0311fdef0a2a6` |
| `notebooks/unit-09/09_frontend_scope_and_project_boilerplate_guide.ipynb` | `c645b834411ad878e40f2ad51729f70057abc939f422ea37488940d011cff3b0` |
| `notebooks/unit-10/01_linux_process_port_and_env_basics.ipynb` | `36a8a434ba63a295cd19d1002729a2ae6a370396c1c107663fefb857f0d912da` |
| `notebooks/unit-10/02_dockerfile_layer_caching_and_api_image.ipynb` | `9ce9dafe59e96832ac018a1ac42f550f860a96b89943c197812848ae7576aae3` |
| `notebooks/unit-10/03_docker_compose_api_postgres_and_volumes.ipynb` | `91ce3dd295ceeb4e1138321b834192215773a629981a6e493a44dcb7ab7823b0` |
| `notebooks/unit-10/04_db_backup_restore_and_restart_drill.ipynb` | `43b486e0bfa62434bc3a30187d4031e20876ba24255b7d9bc16389d2f9db5c23` |
| `notebooks/unit-10/05_aws_iam_security_group_and_billing_alarm.ipynb` | `4f0a3a283634d6679fbde06160838dd8bbece766d29671a7e94c81ef36b6c8dc` |
| `notebooks/unit-10/06_aws_ec2_deploy_reverse_proxy_and_runbook.ipynb` | `e87c51588201832afb97906cb280c532f354a9d7b77b42e26d38528540552f71` |
| `notebooks/unit-10/07_pytest_api_and_agent_smoke_suite.ipynb` | `e7beea591e6d72124b20ce26a823a0538dc1f308d5d745388cb3054965317dce` |
| `notebooks/unit-10/08_github_actions_cicd_and_deploy_gate.ipynb` | `236fd0e3f2358afcd37c5efabf584adc46498749f0efd8f604981c535be8d23a` |
| `notebooks/unit-10b/01_deep_agents_virtual_fs_and_composite_backend.ipynb` | `e1bc89bfe5b8e3f591b7dbe4f68a731642de016109973f8d9e97e2a3cf8784fa` |
| `notebooks/unit-10b/02_coding_and_analysis_harness_skills_subagents.ipynb` | `bae18b2e9a9ac98d25a1ce6b0cb97c5007b9a8084b722185fa155282fe07d704` |
| `notebooks/unit-10b/03_harness_guardrails_hitl_and_deterministic_testing.ipynb` | `fc344e0c507a5fde4cf64af02c1d37cea8aef082fa496eba16f253270844f439` |
| `notebooks/unit-11/01_service_end_to_end_trace_and_version_manifest.ipynb` | `bfefaa7455cf80cd16614d314e36ccaae931e644e5f7b88f388ef39bc9444db6` |
| `notebooks/unit-11/02_production_rag_temporal_and_citation_eval.ipynb` | `b7633177bc41b4762b7c1db2bed61f0b7c26f4ffb71e1043c292ca3cc0b5e43b` |
| `notebooks/unit-11/03_agentevals_trajectory_match_modes.ipynb` | `348a31317a4902765ce9c9cbb0de5f2f1b177d5cd7de75e043bb77b4937b227c` |
| `notebooks/unit-11/04_approval_order_and_db_side_effect_audit.ipynb` | `70b6144efb36c94e774c0c6fb11f0b475f8f34bcd1208a6edadb39d79b257fad` |
| `notebooks/unit-11/05_cost_latency_quality_pareto_comparison.ipynb` | `2db08295ce6273dc0c0cc4536b4765751db67bd33701d6da0d1736b63016f13e` |
| `notebooks/unit-11/06_ci_regression_gate_and_deploy_blocker.ipynb` | `b97434c88da9867da2757a08d753b2ed1add2ed0f4846d76942888f70423ea44` |
| `notebooks/unit-11/07_canary_monitoring_and_feedback_collection.ipynb` | `cf85e993fa77209060a71d96c94c266fb3c8b6d16cc6e146923db57bde519300` |
| `notebooks/unit-11/08_production_incident_to_regression_loop.ipynb` | `215aaa994d62ecd0d016bf4e81d69ff01e6da56ff72b6937646068a84f7e374a` |

</details>
