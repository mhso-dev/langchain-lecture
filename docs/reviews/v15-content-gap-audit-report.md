# V15 교재 콘텐츠 공백 전수 감사 및 격리 부록(Appendix) 전환 기록

- **감사 기준 커밋**: `40d9086` (V14 172페이지 전수 교정 마감 기준)
- **검증 및 의사결정 일자**: 2026-12-07
- **최종 채택 아키텍처**: 정규 본선(`Unit 01~12`, `172`페이지 · `145`개 노트북 · 정규 `600`시간 · 루트 `pyproject.toml`/`uv.lock`/`.venv`)을 100% 동결해 비전공자·입문자 학습 호흡을 보호하고, 5대 구조적 공백(P0 13개 + 핵심 P1 + 워크숍 3종 + `mcp 2.x` 선제 마이그레이션) 전량을 좌측 사이드바 하단 접힘형 **`부록 (선택 심화) · 실무/금융/취업 핸드북`**(`web/appendix/` 11페이지 + 격리 `appendix/` `uv` 워크스페이스 노트북 10개 · SVG 4종 · 실행 앱 2종)으로 구축.

## 사전 검증에서 교정 반영된 6대 기술 사항

1. **`ruff` 미설치 정정**: 루트 `.venv`에 없던 `ruff`를 격리 `appendix/pyproject.toml` dev 의존성에 정식 추가해 `ruff check --select S` 오프라인 SAST 게이트 보장.
2. **LangChain v1.5 `RecordManager` 표준 경로**: 레거시 `langchain_classic` 대신 `langchain_core.indexing`(`RecordManager` · `index`) 표준 인터페이스로 증분 색인 구현.
3. **전이 의존성 직접 명시**: `pyjwt[crypto]`, `argon2-cffi`, `opentelemetry-sdk`, `prometheus-client`를 `appendix/pyproject.toml` 직접 의존성으로 선언.
4. **LangGraph `Store` `TTLConfig` 정합성**: `InMemoryStore` 미지원 인자 대신 실제 PostgreSQL `AsyncPostgresStore(ttl=TTLConfig(...))`에서 만료 거버넌스 실측.
5. **V14 `KoreanPIIStreamMasker` 계승 확장**: 본선 `09-04`의 슬라이딩 버퍼 PII 마스커와 중복되지 않도록 금소법 단정 표현 스트리밍 가드레일 및 `CredentialBroker`로 확장.
6. **`mcp 2.x`(`MCPServer`) 선제 반영 & `MarkItDown` 무충돌 통합**: 루트 `mcp 1.30`(`FastMCP`)을 건드리지 않고 격리 `appendix/`에서 `mcp>=2.0.0`(`mcp.server.mcpserver.MCPServer`) 및 `markitdown[docx,pptx,xlsx]`(`torch` 0)를 실측 검증(`deepteam`만 원격 텔레메트리 방지를 위해 `--extra redteam` 분리).
