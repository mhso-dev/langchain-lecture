# Unit 10 별책 미션 · API 이미지 (학생용 뼈대)
# 빌드 (이 파일이 있는 폴더에서):  docker build -t dalbit-schedule-api:local --build-arg APP_VERSION=local .
# 이미지에 담을 앱은 app/ 폴더에 있습니다(Unit 09의 API). 실행 의존성은 app/requirements.txt 입니다.
# 이 앱은 실제 OpenAI 모델을 부르지만, 키는 이미지에 넣지 않습니다. OPENAI_API_KEY를 ARG·ENV로 받지 마세요(실행할 때 Compose가 넣습니다).

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /srv/app

# TODO(S2): 아래 다섯 가지를 순서대로 채웁니다. 다 쓰면 이 TODO 줄들은 지우세요.
#   ① 의존성 목록(app/requirements.txt)만 먼저 복사하고 pip install — 앱 코드를 고쳐도 이 층은 캐시에서 다시 쓰이게
#   ② 그 뒤에 app/ 폴더 전체를 복사
#   ③ ARG APP_VERSION(기본 dev)을 받아 ENV APP_VERSION으로 넘기기 — /health에서 보입니다
#   ④ root가 아닌 사용자(예: uid 10001)를 만들고 USER로 전환
#   ⑤ EXPOSE 8000, HEALTHCHECK(/health가 200인지 — 이미지에 curl이 없으므로 python -c 와 urllib.request를 씁니다),
#      CMD ["uvicorn", "schedule_api:app", "--host", "0.0.0.0", "--port", "8000"]
