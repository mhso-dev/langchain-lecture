"""Unit 10 미션의 app/ 폴더를 Unit 09 완성본에서 다시 만듭니다.

Unit 10은 'Unit 09에서 만든 API를 컨테이너로 내보내는' 단원입니다. 같은 코드를 두 군데서 따로 고치지 않도록,
unit-09/solution의 파일을 복사한 뒤 컨테이너에 필요한 다섯 가지만 바꿉니다.

  1) 과정 패키지(langchain_lecture) 의존 제거 → DATABASE_URL 환경변수
  2) API 키는 컨테이너 환경변수 OPENAI_API_KEY로만 받음 (.env를 찾아 읽는 코드 제거 — 이미지 안에는 .env가 없어야 합니다)
  3) 데이터 폴더 → app/seed/ (이미지 안에 함께 들어감)
  4) /health에 버전 표시(APP_VERSION)
  5) 훈련용 결함 스위치 PB_FAULT=no_auth (스모크 테스트가 결함을 잡는지 확인할 때만 씀)

모델은 Unit 09와 똑같이 실제 OpenAI 모델입니다. 키 없이 도는 대체 모델은 없습니다.

실행 (저장소 루트에서):  uv run python web/practice-book/post/tools/sync_unit10_app.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

POST = Path(__file__).resolve().parents[1]
SRC = POST / "unit-09" / "solution"
DST = POST / "unit-10" / "solution" / "app"

REQUIREMENTS = """# 이미지에 들어가는 실행 의존성(버전 고정). 테스트 도구(pytest 등)는 넣지 않습니다.
fastapi==0.165.2
uvicorn==0.56.0
langchain==1.5.2
langchain-openai==1.8.7
openai==3.65.0
langgraph==1.2.25
langgraph-checkpoint-postgres==3.2.1
psycopg[binary]==3.3.9
psycopg-pool==3.3.3
pydantic==2.14.4
"""

# schedule_model.py에서 '.env를 찾아 읽는 부분'(함수 두 개)을 통째로 아래 한 함수로 바꿉니다.
_MODEL_SRC = (SRC / "schedule_model.py").read_text(encoding="utf-8")
_KEY_BLOCK = _MODEL_SRC[_MODEL_SRC.index("def _key_from_dotenv() -> str:"):_MODEL_SRC.index("class UsageMeter(BaseCallbackHandler):")]
_KEY_BLOCK_CONTAINER = (
    'def require_api_key() -> None:\n'
    '    """컨테이너에서는 환경변수로만 받습니다. 없으면 RuntimeError로 멈춥니다. 키 값은 어디에도 출력하지 않습니다."""\n'
    '    if not os.environ.get("OPENAI_API_KEY", "").strip():\n'
    '        raise RuntimeError(KEY_HELP)\n'
    '\n\n'
)

PATCHES: dict[str, list[tuple[str, str]]] = {
    "schedule_core.py": [
        ('"""Unit 09 별책 미션 · 편성 변경 승인 API — ① 데이터 계층 (해설용 완성본)',
         '"""편성 변경 승인 API — ① 데이터 계층 (Unit 10 미션 제공 파일 · Unit 09 완성본을 컨테이너용으로 옮긴 것)'),
        ("단계(S1~S4)가 이 파일에 있습니다. 학생용 뼈대는 ../starter/schedule_core.py 에 있습니다.",
         "이 파일은 고치지 않습니다. Unit 10에서 만드는 것은 이 앱을 담는 그릇(이미지·Compose·백업·검사)입니다."),
        ("접속 정보는 본 교재와 같습니다: 환경변수 COURSE_POSTGRES_URI (없으면 로컬 실습 컨테이너 127.0.0.1:15432).\n"
         "이 미션의 테이블은 전용 스키마(기본 pb_u09)에만 만듭니다. 다른 단원의 스키마는 건드리지 않습니다.",
         "접속 정보는 환경변수 DATABASE_URL 하나로 받습니다(코드에 주소·비밀번호를 적지 않습니다).\n"
         "테이블은 스키마 APP_SCHEMA(기본 sched)에 만듭니다."),
        ("from langchain_lecture.post_mid_db import get_postgres_uri\n", ""),
        ('DATA_DIR = Path(__file__).resolve().parents[2] / "data"  # web/practice-book/post/data\n'
         'DEFAULT_SCHEMA = os.environ.get("PB_U09_SCHEMA", "pb_u09")',
         'DATA_DIR = Path(os.environ.get("APP_SEED_DIR", Path(__file__).resolve().parent / "seed"))\n'
         'DEFAULT_SCHEMA = os.environ.get("APP_SCHEMA", "sched")\n\n\n'
         'def get_postgres_uri() -> str:\n'
         '    """DATABASE_URL이 없으면 바로 멈춥니다. 기본값으로 엉뚱한 DB에 붙는 것보다 켜지지 않는 편이 안전합니다."""\n'
         '    uri = os.environ.get("DATABASE_URL")\n'
         '    if not uri:\n'
         '        raise RuntimeError("환경변수 DATABASE_URL이 없습니다. .env 파일과 compose.yaml의 environment를 확인하세요.")\n'
         '    return uri'),
    ],
    "schedule_agent.py": [
        ('"""Unit 09 별책 미션 · 편성 변경 승인 API — ② 에이전트 계층 (해설용 완성본)',
         '"""편성 변경 승인 API — ② 에이전트 계층 (Unit 10 미션 제공 파일)'),
    ],
    "schedule_model.py": [
        ('"""Unit 09 별책 미션 · 실제 모델 연결과 사용량 계측 (제공 파일 — 고치지 않아도 됩니다)',
         '"""실제 모델 연결과 사용량 계측 (Unit 10 미션 제공 파일 · Unit 09 완성본을 컨테이너용으로 옮긴 것)'),
        ("이 미션은 **실제 OpenAI API**를 두 군데에서 부릅니다.", "이 서비스는 **실제 OpenAI API**를 두 군데에서 부릅니다."),
        ("- API 키가 꼭 필요합니다. 저장소 루트의 .env 파일에 OPENAI_API_KEY를 적어 두세요(.env.example 참고).\n"
         "  키가 없으면 require_api_key()가 바로 멈춥니다. 키 없이 도는 대체 모델은 없습니다.",
         "- API 키가 꼭 필요합니다. 컨테이너는 환경변수 OPENAI_API_KEY로만 받습니다(compose.yaml의 environment가 넘겨 줍니다).\n"
         "  이미지 안에는 키도 .env도 넣지 않습니다. 키가 없으면 require_api_key()가 바로 멈추고 서버가 켜지지 않습니다."),
        ('KEY_HELP = ("OPENAI_API_KEY가 없습니다. 이 미션은 실제 OpenAI 모델을 부릅니다. 저장소 루트의 .env 파일에 "\n'
         '            "OPENAI_API_KEY=... 한 줄을 넣거나 환경변수로 넘긴 뒤 다시 실행하세요.")',
         'KEY_HELP = ("OPENAI_API_KEY가 없습니다. 이 서비스는 실제 OpenAI 모델을 부릅니다. 셸 환경변수로 넘기거나 "\n'
         '            "스택의 .env 파일에 OPENAI_API_KEY=... 한 줄을 넣은 뒤 다시 띄우세요(compose.yaml이 컨테이너로 전달합니다).")'),
        (_KEY_BLOCK, _KEY_BLOCK_CONTAINER),
        ("import os\nimport time\nfrom pathlib import Path\nfrom typing import Any", "import os\nimport time\nfrom typing import Any"),
    ],
    "schedule_api.py": [
        ('"""Unit 09 별책 미션 · 편성 변경 승인 API — ③ API 계층 (해설용 완성본)', '"""편성 변경 승인 API — ③ API 계층 (Unit 10 미션 제공 파일)'),
        ("실행 (저장소 루트에서 — .env의 OPENAI_API_KEY를 읽습니다. 키가 없으면 서버가 켜지지 않습니다):\n"
         "    uv run uvicorn schedule_api:app --app-dir web/practice-book/post/unit-09/solution --port 18090\n"
         "확인: http://127.0.0.1:18090/docs (계약) · http://127.0.0.1:18090/ (브라우저 콘솔)",
         "컨테이너 안에서:  uvicorn schedule_api:app --host 0.0.0.0 --port 8000  (Dockerfile의 CMD)\n"
         "OPENAI_API_KEY는 컨테이너 환경변수로 받습니다. 없으면 서버가 켜지지 않습니다(컨테이너가 unhealthy로 남습니다)."),
        ('    schema = os.environ.get("PB_U09_SCHEMA", core.DEFAULT_SCHEMA)\n', '    schema = core.DEFAULT_SCHEMA\n'),
        ('    if not x_user_id:\n        raise fail(401, "NO_SESSION", "X-User-Id 헤더가 필요합니다.")',
         '    if not x_user_id and os.environ.get("PB_FAULT") == "no_auth":\n'
         '        x_user_id = "u_mgr_bora"  # 훈련용 결함: 인증이 빠진 배포를 흉내 냅니다. 스모크 테스트가 이것을 잡아야 합니다.\n'
         '    if not x_user_id:\n        raise fail(401, "NO_SESSION", "X-User-Id 헤더가 필요합니다.")'),
        ('    return {"status": "ok", "schema": request.app.state.schema, "model": MODEL_NAME, **counts}',
         '    return {"status": "ok", "version": os.environ.get("APP_VERSION", "dev"), "schema": request.app.state.schema,\n'
         '            "model": MODEL_NAME, **counts}'),
    ],
}


def main() -> None:
    if DST.exists():
        shutil.rmtree(DST)
    (DST / "static").mkdir(parents=True)
    (DST / "seed" / "schedule").mkdir(parents=True)
    (DST / "seed" / "policy").mkdir(parents=True)
    for name, pairs in PATCHES.items():
        text = (SRC / name).read_text(encoding="utf-8")
        for old, new in pairs:
            assert text.count(old) == 1, (name, old[:50], text.count(old))
            text = text.replace(old, new)
        for banned in ("langchain_lecture", "PB_U09", "dotenv", "standin", "RuleChatModel"):
            assert banned not in text, (name, banned)
        (DST / name).write_text(text, encoding="utf-8")
    for name in ("console.html", "console.js"):
        shutil.copy2(SRC / "static" / name, DST / "static" / name)
    data = POST / "data"
    shutil.copy2(data / "members.csv", DST / "seed" / "members.csv")
    for name in ("broadcast_schedule.csv", "change_requests.csv"):
        shutil.copy2(data / "schedule" / name, DST / "seed" / "schedule" / name)
    shutil.copy2(data / "policy" / "schedule_change_policy.md", DST / "seed" / "policy" / "schedule_change_policy.md")
    (DST / "requirements.txt").write_text(REQUIREMENTS, encoding="utf-8")
    print("unit-10/solution/app:", ", ".join(sorted(p.relative_to(DST).as_posix() for p in DST.rglob("*") if p.is_file())))


if __name__ == "__main__":
    main()
