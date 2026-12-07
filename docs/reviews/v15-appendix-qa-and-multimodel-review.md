# V15 선택 심화 부록(Appendix) 구축 및 다중 모델(Codex · Claude) 검수 반영 보고서

- **작업 브랜치**: `feat/v15-appendix` (기준점 `40d9086`)
- **검수 워크플로우**: `textbook-review-workflow` SOP (`Codex` 기술·보안·논리 검수 `ctx_d1ac0499d7a5` + `Claude` 가독성·초보자 흐름·SVG 렌더링·서식 검수 `ctx_3f3f9b2a4ece` → 단일 편집자 `Gemini 4 Carbon` 일괄 정밀 반영)
- **본선 보호 불변식**: 정규 본선(`Unit 01~12`, `172`페이지 · `145`개 노트북 · `600`시간 시수) 내용 동결, 보호 공유 파일(`pyproject.toml`, `uv.lock`, `.env`, `web/assets/css/style.css`) 변경 **0건**

---

## 1. 신규 구축 산출물 요약

| 구분 | 수량 | 경로 및 핵심 구성 |
|---|---:|---|
| **격리 `uv` 워크스페이스** | 1식 | `appendix/pyproject.toml`, `appendix/uv.lock`, `appendix/.python-version`(`3.12`), `appendix/src/appendix_lab/` (`mcp 2.3.0` · `markitdown` · `alembic` · `ruff` · `pyjwt` · `argon2-cffi` · `torch 0`) |
| **부록 웹 교재** | **11편** | `web/appendix/index.html`(`A-00`) + `01-*.html` ~ `10-*.html`(`A-01` ~ `A-10`) → 전체 포털 **183페이지** |
| **실제 실행 노트북** | **10개** | `appendix/notebooks/01_*.ipynb` ~ `10_*.ipynb` (Live OpenAI API + 로컬 Docker `pgvector:pg16` 실제 실행 출력 저장) → 전체 **155개** |
| **한국어 SVG 다이어그램** | **4종** | `web/assets/images/appendix-01..05.svg` → 전체 **30종** |
| **실행 레퍼런스 앱 & DB** | **2종 + 1식** | `appendix/apps/hardened_care_api.py`, `appendix/apps/multimodal_office_voice_studio.py`, `appendix/alembic/`(3단계 리비전), `appendix/tests/test_appendix_suite.py` |

---

## 2. 다중 모델 검수(`Codex` + `Claude`) 주요 채택 · 반영 내역

### A. 보안 · 코드 · API 정확성 (`Codex` 37건 반영)
1. **`hardened_care_api.py` & `A-05` 상용 하드닝 강화**:
   - 운영 모드(`demo_mode=False`)에서 `CARE_JWT_SECRET` 미설정 시 기동 즉시 차단(`RuntimeError`), 데모 계정은 명시적 실습 모드에만 시드
   - JWT `typ`(`access`/`refresh`) 및 `options={"require": ...}` 강제 검증으로 토큰 타입 혼동(`500 KeyError`) 차단, Access 토큰에 `fam` 클레임을 연동해 Refresh 재사용 탈취 감지 시 **활성 Access 토큰까지 즉시 `401` 무효화**
   - `/auth/login` 무차별 대입 RPM 제한 및 `asyncio.to_thread(ph.verify, ...)` 스레드풀 비차단 실행
   - UTC 정산일 버킷(`(user_id, YYYY-MM-DD)`) 기반 일일 토큰·달러 이중 하드 캡 + 다음 자정까지 동적 `Retry-After` + 서버 측 토큰 예약(`reserve_rate_and_budget_quota`) 및 실측 `usage` 사후 정산(`settle_actual_usage`) 연결
   - `Content-Length` 없는 청크 스트리밍(`Transfer-Encoding: chunked`)까지 실제 수신 바이트 누적으로 `413` 차단
   - `/api/chat/stream` 스레드 소유권 및 `/api/refunds` 주문 소유권·환불 한도 검증 결합, `RequestValidationError`(`422`)·`HTTPException` 포함 전 예외 `RFC 9457`(`application/problem+json`) 통합
2. **`A-04` 금융 규제 · `mcp 2.x` · `AsyncPostgresStore` 정밀화**:
   - 다중 공백 주입(`원금` + 공백 30칸 + `100% 보장`)까지 연속 공백 정규화(`re.sub(r"[ \t]{2,}", " ", ...)`) + `holdback=24`로 원천 차단
   - `JwtScopeTokenVerifier`에 `issuer`·`audience`·필수 클레임 강제 검증 추가 및 사전 승인 핀 레지스트리(`LOCKED_TOOL_PINS`) 대조 마운트 차단 함수(`mount_verified_mcp_tools`) 구현
   - `AsyncPostgresStore` 분 단위 `TTLConfig` 명시, `start_ttl_sweeper()`/`stop_ttl_sweeper()` 수명주기 연결, 하위 네임스페이스 및 만료 숨김 행까지 포함한 PostgreSQL 물리 삭제(`COUNT(*) == 0`) 검증, 감사 해시 체인의 외부 불변 앵커(WORM) 대조(`verify_against_anchor`) 구현
3. **`A-06` Alembic · Multi-stage Docker · Nginx TLS & `A-03`/`A-07`/`A-09`/`A-10` 정합성**:
   - `alembic/env.py`에서 `COURSE_POSTGRES_URI` 우선 참조, `0003_contract`에 과도기 구버전 writer `NULL` 행 최종 `COALESCE` 재백필 추가 및 회귀 테스트 검증
   - Multi-stage `Dockerfile`의 `builder`/`runtime` 경로를 동일 `WORKDIR /app` + `uv sync --locked --no-dev --no-editable` 공식 패턴으로 정정하고 Nginx TLS 설정에 일반 `location /` 프록시 추가
   - `A-03` `index(..., key_encoder="sha256")` 명시, Post-filtering `0건` 기아 결정론 재현, `4.5%` 공개 수수료 응답 및 `hnsw.iterative_scan` 설명 정밀화
   - `A-07` 단일 라벨 퇴화 표본(`p_e == 1.0`)에서 `Cohen's κ` `NaN` 안전 반환, 오류 택소노미 `trace_id`별 1:1 매핑 검증, 복제 표본 대신 독립 문항 대응 차이(Paired Bootstrap) 실험으로 교체
   - `A-08` 스튜디오 앱(`multimodal_office_voice_studio.py`) Rerun 시 `last_streamed_answer` 화면 유지 및 음성 대본 가드레일 정화 연결
   - `A-09` 반올림 전 원비율(`raw_asr`) 기반 배포 게이트 판정(`0.0504` 경계값 차단 검증)
   - `A-10` 루브릭 필수 보안 키 누락 시 Fail-closed `HOLD` 판정 및 ADR 기각 대안·정량 트레이드오프 3대 불리언 전수 검증

### B. 가독성 · 초보자 배려 · SVG 렌더링 · 서식 (`Claude` 약 60건 반영)
1. **서식 결함 전량 제거**: `.output-note` 내 마크다운 백틱 노출 **0건**(`<code>` 자동 변환), `pytest`/`ruff` 출력 ANSI 이스케이프 코드 **0건**, 로컬 절대경로(`/Users/...`) 노출 **0건**, `ruff -S` 오표기를 실제 명령인 `ruff check --select S`로 전수 통일, 미이스케이프 `&` 수정 및 본선 점프 링크 이중 링크 분리.
2. **SVG 헤드리스 렌더링 텍스트 넘침 해결**: `appendix-03`·`04`·`05.svg`의 박스 경계 초과 문구 및 하단 JSON 예시 길이를 조정해 시스템 대체 폰트 환경에서도 잘림·겹침 0건 확보.
3. **비전공자 눈높이 용어 풀이 및 섹션 브리지 보강**: `PagedAttention`, `Continuous Batching`, `GGUF`, `여신·FDS`, `DoW`, `RBAC`, `패밀리`, `RPM`, `SAST/SCA`, `백필`, `Dual-Write`, `HSTS`, `OIDC`, `오류 택소노미`, `Annotation Queue`, `FinOps`, `퍼징`, `ADR` 첫 등장 괄호 풀이 및 `h2` 직후 도입 브리지 문장 보강.

---

## 3. 최종 자동 검증 게이트 통과 결과

| 검증 항목 | 실행 명령 / 대상 | 최종 결과 |
|---|---|---|
| **노트북 ↔ 웹 교재 엄격 동기화** | `uv run python scripts/check_notebook_web_sync.py --strict` | **PASS (`EXIT=0`)** · 웹 `183`편 / 노트북 `155`개 · `>50줄` 코드 셀 `0건` · 미정의 심볼 `0건` · HTML 구조 오류 `0건` |
| **독립 Raw-Exact & 위생 전수 감사** | `appendix/notebooks/*.ipynb` ↔ `web/appendix/*.html` | **PASS (`72/72` 블록 1:1 일치)** · 원시 백틱 `0건` · ANSI 코드 `0건` · 절대경로 노출 `0건` · 깨진 내부 링크 `0건` |
| **부록 격리 스위트 & 보안 린트** | `cd appendix && uv run pytest && uv run ruff check --select S apps src` | **PASS (`5 passed`, `All checks passed!`)** |
| **본선 전체 회귀 테스트 & 배포 게이트** | `uv run pytest` & `uv run python scripts/run_deploy_gate.py` | **PASS (`66 passed`, `"decision": "DEPLOY_ALLOW"`, `exit_code: 0`)** |
| **프론트엔드 JS 문법 검증** | `node --check web/assets/js/app.js` | **PASS (`EXIT=0`)** |
| **보호 공유 파일 무변경 검증** | `git diff -- pyproject.toml uv.lock .env web/assets/css/style.css` | **PASS (변경 `0건`)** |
