# 선택 심화 부록 (`appendix/`) — 프로덕션 · 금융 규제 · 보안 · 취업 완결팩

정규 본선(`Unit 01~12`, 루트 `.venv`)을 오염시키지 않도록 완전히 분리된 **`uv` 독립 워크스페이스**입니다.
중간·최종 팀 프로젝트, 금융권(토스뱅크) 보안·컴플라이언스 적용, AI 엔지니어 채용 면접 준비가 필요한 학습자만 선택적으로 실행합니다.

## 1분 환경 세팅

저장소 루트의 `.env`(`OPENAI_API_KEY` 포함)와 로컬 PostgreSQL 컨테이너(`hk-toss-pgvector`, 호스트 포트 `15432`)를 그대로 재사용합니다.

```bash
cd appendix
uv sync --locked
uv run python -m ipykernel install --user --name hk-toss-appendix --display-name "Python (HK-Toss Appendix V15)"
uv run jupyter lab
```

## 테스트 및 실행 앱 구동

```bash
# 1) 부록 통합 테스트 스위트 (JWT/Argon2 · 429 쿼터 · RFC 9457 · Alembic · Streamlit AppTest)
cd appendix
uv run --locked pytest -v

# 2) 상용 하드닝 FastAPI 레퍼런스 서버 (JWT · Argon2id · Refresh · RBAC · 429 · RFC 9457 · OTel)
uv run uvicorn hardened_care_api:app --app-dir apps --port 8010 --reload

# 3) 다형식 오피스(MarkItDown) · 음성 AI(STT→Agent→TTS) · 실시간 st.write_stream 스튜디오
uv run streamlit run apps/multimodal_office_voice_studio.py
```
