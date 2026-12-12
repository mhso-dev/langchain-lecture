# Unit 10 별책 미션 · API 이미지 (해설용 완성본)
# 빌드 (이 파일이 있는 폴더에서):  docker build -t dalbit-schedule-api:local --build-arg APP_VERSION=local .

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /srv/app

# ① 의존성 목록만 먼저 복사하고 설치합니다. 앱 코드를 고쳐도 이 층은 캐시에서 다시 씁니다.
COPY app/requirements.txt ./requirements.txt
RUN pip install -r requirements.txt

# ② 자주 바뀌는 앱 코드는 그 뒤에 복사합니다.
COPY app/ ./

# ③ 어떤 코드로 만든 이미지인지 /health에서 보이게 합니다.
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}

# ④ root가 아닌 사용자로 실행합니다.
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000

# ⑤ 컨테이너가 '떠 있다'와 '요청을 받을 수 있다'는 다릅니다. /health로 확인합니다.
HEALTHCHECK --interval=5s --timeout=3s --start-period=20s --retries=10 \
    CMD python -c "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2).status == 200 else 1)"

CMD ["uvicorn", "schedule_api:app", "--host", "0.0.0.0", "--port", "8000"]
