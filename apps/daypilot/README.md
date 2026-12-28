# DayPilot — AI 스마트 할 일·일정 분해 & 데일리 브리핑 비서

`DayPilot`은 **Unit 12: 실전 바이브 코딩 & 에이전틱 소프트웨어 공학** 단원의 관통 실습용 풀스택 레퍼런스 프로젝트입니다.
하나의 `AGENTS.md`(SSOT 헌법)를 중심으로 **Claude Code**, **OpenAI Codex**, **Google Antigravity 2.0** 3대 코딩 에이전트의 스킬·훅·서브에이전트·커스텀 `MCPServer` 하네스가 연결되어 있습니다.

---

43일차에는 팀 문서 RAG 저장소에 지침과 명세를 작성합니다. 이 앱은 86~87일차에 엽니다. 05강에서는 먼저 기존 동작을 테스트로 확인하고, 11강에서 백엔드와 DB를 연결합니다. 12강 화면을 시작할 때 아래 프론트엔드 환경을 준비하세요.

## 1. 핵심 기능

- **AI 목표 자동 분해 (`POST /api/goals/decompose`)**: LangChain v1 `create_agent` + `@tool`에 `gpt-6-luna`를 연결해 상위 목표를 마감일 이내의 실행 가능한 3~4개 하위 할 일로 분해합니다.
- **일정 블록 충돌 탐지 (`POST /api/time-blocks`)**: KST(`Asia/Seoul`, `+09:00`) 타임존 불변식과 끝점 접촉(`10:00~11:00` 직후 `11:00~12:00`) 허용 규칙을 적용해 실제 시간 교집합만 정밀 탐지합니다.
- **로컬 데모 사용자 구분 칸반 보드 (`demo-alice` / `demo-bob`)**: 로컬 실습용 `X-User-Id` 헤더로 사용자를 구분하여 헤더 누락(`401`) 및 타 사용자 리소스 변경(`403 Forbidden`)을 차단합니다(실제 본인 인증이 아니며, 운영 환경에서는 검증된 세션·토큰에서 사용자 주체를 도출해야 합니다).
- **파괴적 일괄 정리 2단계 확인 & 원자적 동시성 제어 (`409 Conflict`)**: 미완료 할 일이 **3건 이상**일 때 즉시 삭제하지 않고 `PENDING` 확인 레코드를 생성하며, 조건부 원자적 SQL 갱신으로 중복·동시 요청을 방어합니다.
- **실시간 SSE 데일리 브리핑 (`POST /api/agent/briefing/stream`)**: `token` · `summary` · `done` 이벤트를 `ReadableStream`으로 실시간 렌더링합니다.

---

## 2. 로컬 빠른 실행 가이드

> 아래 명령은 모두 **저장소 루트(`langchain-lecture/`)에서 출발**하는 상대 경로입니다.

### 2.0 0단계 · 프론트엔드 실행 환경 확인 (12강 사전 과제)
```bash
node --version   # Node.js v22.12+ LTS (또는 v20.19+)이어야 합니다 (예: v22.14.0). 없으면 nodejs.org LTS 또는 `brew install node@22`
npx --version    # 07강 `npx skills ...`에도 필요
```

### 2.1 트랙 A · 로컬 터미널 단독 개발 모드 (`:15432` 공유 DB + `:8000` API + `:5173` UI)
66일차부터 띄워 둔 공유 PostgreSQL(`hk-toss-pgvector` · `127.0.0.1:15432/tossbank_llm`)의 격리 스키마(`DAYPILOT_DB_SCHEMA=daypilot_dev`)에 붙어 코드를 실시간 수정(`--reload`)할 때 사용합니다.

#### 백엔드 서버 기동 (터미널 1 · 루트 `uv` 환경 활용)
```bash
# macOS / Linux
cd apps/daypilot
PYTHONPATH=backend/src DAYPILOT_DB_SCHEMA=daypilot_dev uv run uvicorn daypilot.api.app:app --reload --port 8000
```
```powershell
# Windows (PowerShell)
cd apps/daypilot
$env:PYTHONPATH="backend/src"; $env:DAYPILOT_DB_SCHEMA="daypilot_dev"
uv run uvicorn daypilot.api.app:app --reload --port 8000
```

> 목표 분해와 데일리 브리핑은 기본 설정(`DAYPILOT_AGENT_MODE=llm`)에서 `gpt-6-luna`를 호출합니다. 저장소 루트의 `.env`에 `OPENAI_API_KEY`를 준비하세요. 키가 비어 있으면 모델 요청을 진행할 수 없습니다.

#### 프론트엔드 개발 서버 기동 (터미널 2 · 새 창)
```bash
cd apps/daypilot/frontend
npm install      # 최초 1회 (node_modules/ 생성 · 파이썬 `uv sync`와 같은 역할)
npm run dev      # Vite 개발 서버 → http://localhost:5173 (기본 API 대상: http://127.0.0.1:8000)
```
브라우저에서 `http://localhost:5173`에 접속해 상단 사용자 전환기(`demo-alice` / `demo-bob`)로 멀티테넌트 격리와 일괄 정리 2단계 확인 모달(`BulkConfirmModal`)을 실습할 수 있습니다.

### 2.2 트랙 B · Docker Compose 올인원 실행 모드 (`:8020` Compose API + `:15434` 격리 DB + `:5173` UI)
`apps/daypilot/docker-compose.yml`은 기존 수업 컨테이너(`hk-toss-pgvector` `:15432`, `Care Agent API` `:8000`)와 **포트가 겹치지 않도록 전용 포트로 분리**되어 있으므로, 기존 컨테이너를 중지하지 않고도 즉시 공존 실행할 수 있습니다!

- **격리 PostgreSQL**: `127.0.0.1:15434` (컨테이너 내부 통신은 `postgres:5432`)
- **DayPilot Compose API**: `http://localhost:8020` (헬스체크: `http://localhost:8020/api/health`)
- **DayPilot React 프론트엔드**: `http://localhost:5173` (`VITE_API_BASE_URL=http://localhost:8020` 자동 주입)

```bash
cd apps/daypilot
docker compose --env-file ../../.env up --build
```

### 2.3 초보자 트러블슈팅 Top 3 (증상 → 1줄 해결)

| 증상 | 원인 | 1줄 해결 |
| :--- | :--- | :--- |
| **CORS**: 화면에 오류 배너, 브라우저 콘솔에 `blocked by CORS policy` / `Failed to fetch` | 백엔드 CORS는 `localhost:5173`·`127.0.0.1:5173`·`localhost:8020`·`127.0.0.1:8020`을 허용합니다. Vite가 다른 포트(예: `5174`)로 떴거나 백엔드(`:8000` 또는 Compose `:8020`)가 꺼져 있음 | `npm run dev` 출력의 `Local:` 주소가 `:5173`인지 확인, `curl http://127.0.0.1:8000/api/health`(Compose는 `:8020`)로 백엔드 생존 확인 |
| **포트 충돌**: `Port 5173 is in use, trying another one...` / uvicorn `Address already in use` | 예전에 띄운 서버가 다른 터미널에 남아 있거나 Unit 09 Care Agent(`:8000`)와 동시 실행됨 | macOS/Linux: `lsof -i :5173 -i :8000 -i :8020` / Windows PS: `Get-NetTCPConnection -LocalPort 5173,8000,8020`, 또는 Compose 트랙(`:8020` / `:15434`) 사용 |
| **`node_modules` 없음**: `sh: vite: command not found` / `Cannot find module 'react'` | `frontend/`에서 `npm install`을 안 했거나 다른 폴더에서 실행 | `cd apps/daypilot/frontend && npm install` 후 다시 `npm run dev` |

> 12강 2분 미션: `src/components/BulkConfirmModal.tsx`의 버튼 문구 하나를 바꾼 뒤 `npx tsc --noEmit`이 아무 출력 없이 끝나는지 확인하세요. React는 최종 프로젝트의 **선택지 중 하나**입니다(Streamlit · Unit 09 바닐라 HTML/JS도 가능 — 12강 5절 「UI 스택 선택 가이드」).

---

## 3. 표준 자동 검증 명령

```bash
cd apps/daypilot   # 아래 명령은 apps/daypilot/ 에서 실행합니다
# 1. 백엔드 + 가드레일 + MCP + 05강 레거시 특성화 테스트 전수 실행
PYTHONPATH=backend/src uv run pytest backend/tests legacy/test_characterize_legacy.py -v

# 2. FastAPI Pydantic <-> TypeScript API 계약 정합성 검사
python3 scripts/check_api_types.py

# 3. 프론트엔드 TypeScript 타입 체크 및 프로덕션 빌드
cd frontend && npm install && npx tsc --noEmit && npm run build
```

---

## 4. 3대 코딩 에이전트 하네스 구성표

| 구분 | Claude Code | OpenAI Codex | Google Antigravity 2.0 |
| :--- | :--- | :--- | :--- |
| **헌법 진입점** | `CLAUDE.md` (`@AGENTS.md`) | `AGENTS.md` | `AGENTS.md` |
| **공용 스킬** | `.claude/skills/{sdd-spec,fullstack-contract-sync}` | `.agents/skills/{sdd-spec,fullstack-contract-sync}` | `.agents/skills/{sdd-spec,fullstack-contract-sync}` |
| **실행 훅 가드** | `.claude/settings.json` | `.codex/hooks.json` + `.codex/rules/daypilot.rules` | `.agents/hooks.json` |
| **MCP 인스펙터** | `.mcp.json` (`daypilot-dev`) | `.codex/config.toml` (`daypilot_dev`) | `.agents/mcp_config.json` (`daypilot-dev`) |
| **감사 서브에이전트** | `.claude/agents/qa-security-auditor.md` | `.codex/agents/qa-security-auditor.toml` | `.agents/agents/qa-security-auditor.md` |
