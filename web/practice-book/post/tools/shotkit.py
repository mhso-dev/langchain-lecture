"""화면 캡처 도우미 — 실제 Streamlit 앱을 띄우고 Playwright로 눌러 가며 PNG를 남깁니다.

별책의 캡처는 모두 이 도구로 찍었습니다. 과정 저장소의 의존성에는 playwright가 없으므로 따로 설치해 실행합니다.

    uv venv /tmp/pw && uv pip install -p /tmp/pw/bin/python playwright && /tmp/pw/bin/playwright install chromium
    /tmp/pw/bin/python web/practice-book/post/tools/shoot_unit07.py

앱 실행에는 과정 저장소의 파이썬(STREAMLIT_PYTHON 환경변수, 기본 .venv/bin/python)을 씁니다.
"""

from __future__ import annotations

import os
import subprocess
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

POST = Path(__file__).resolve().parents[1]
REPO = POST.parents[2]
PYTHON = os.environ.get("STREAMLIT_PYTHON", str(REPO / ".venv" / "bin" / "python"))


@contextmanager
def streamlit_app(app_path: Path, port: int, env: dict | None = None):
    """Streamlit 앱을 백그라운드로 띄우고, 끝나면 반드시 내립니다."""
    cmd = [PYTHON, "-m", "streamlit", "run", str(app_path), "--server.port", str(port), "--server.headless", "true",
           "--browser.gatherUsageStats", "false", "--server.fileWatcherType", "none"]
    proc = subprocess.Popen(cmd, cwd=str(REPO), env={**os.environ, **(env or {})},
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(120):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=1) as r:
                    if r.status == 200:
                        break
            except Exception:
                time.sleep(0.5)
        else:
            raise RuntimeError(f"Streamlit이 {port} 포트에서 뜨지 않았습니다")
        yield f"http://127.0.0.1:{port}"
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


def start_process(cmd: list[str], health_url: str, env: dict | None = None, cwd: Path | None = None) -> subprocess.Popen:
    """서버 프로세스(uvicorn 등)를 띄우고 health_url이 200을 돌려줄 때까지 기다립니다. 내리는 것은 부른 쪽 몫입니다."""
    proc = subprocess.Popen(cmd, cwd=str(cwd or REPO), env={**os.environ, "PYTHONWARNINGS": "ignore", **(env or {})},
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(120):
        try:
            with urllib.request.urlopen(health_url, timeout=1) as r:
                if r.status == 200:
                    return proc
        except Exception:
            time.sleep(0.25)
    proc.kill()
    raise RuntimeError(f"서버가 뜨지 않았습니다: {health_url}")


def stop_process(proc: subprocess.Popen, hard: bool = False) -> None:
    proc.kill() if hard else proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()


@contextmanager
def browser_page(url: str, width: int = 1440, height: int = 960, wait_selector: str = '[data-testid="stAppViewContainer"]'):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1, locale="ko-KR")
        page.goto(url)
        page.wait_for_selector(wait_selector)
        settle(page)
        try:
            yield page
        finally:
            browser.close()


def settle(page: Page, extra_ms: int = 600) -> None:
    """Streamlit이 다시 그리기를 마칠 때까지 기다립니다(상단 'Running' 표시가 사라질 때까지)."""
    page.wait_for_timeout(300)
    for _ in range(200):
        if page.locator('[data-testid="stStatusWidget"]').count() == 0:
            break
        page.wait_for_timeout(150)
    page.wait_for_timeout(extra_ms)


def click(page: Page, name: str, exact: bool = False, nth: int = 0) -> None:
    page.get_by_role("button", name=name, exact=exact).nth(nth).click()
    settle(page)


def chat(page: Page, text: str) -> None:
    box = page.get_by_test_id("stChatInputTextArea")
    box.fill(text)
    box.press("Enter")
    settle(page)


def select(page: Page, label: str, option: str) -> None:
    box = page.get_by_role("combobox", name=label)
    for _ in range(4):  # 목록이 다시 그려지며 닫히는 경우가 있어 몇 번 다시 시도합니다
        box.click()
        page.wait_for_timeout(500)
        try:
            page.get_by_role("option", name=option).first.click(force=True, timeout=3000)
            break
        except Exception:
            page.keyboard.press("Escape")
            page.wait_for_timeout(400)
    else:
        raise RuntimeError(f"선택 실패: {label} → {option}")
    settle(page)


def fill(page: Page, label: str, text: str) -> None:
    field = page.get_by_label(label)
    field.fill(text)
    field.press("Enter")
    settle(page)


def expect(page: Page, text: str, timeout_ms: int = 20000) -> None:
    page.get_by_text(text, exact=False).first.wait_for(timeout=timeout_ms)


def shot(page: Page, path: Path, full_page: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    page.mouse.move(5, 5)
    page.wait_for_timeout(250)
    page.screenshot(path=str(path), full_page=full_page)
    print(f"  📸 {path.relative_to(POST)}  ({path.stat().st_size // 1024} KB)")
