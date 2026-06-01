"""
Playwright 구현 — Selenium과 '동일한' 3개 시나리오.
같은 작업을 Playwright로 하면 얼마나 간결/안정적인지 대비.
"""
import time
import json
import os
import pytest
from playwright.sync_api import sync_playwright, expect

BASE = "https://practice.expandtesting.com"
RESULT = os.path.join(os.path.dirname(__file__), "..", "results", "playwright_raw.jsonl")


def log(tc, ok, ms, loc, err=""):
    with open(RESULT, "a", encoding="utf-8") as f:
        f.write(json.dumps({"tool": "playwright", "tc": tc, "ok": ok,
                            "ms": round(ms, 1), "loc": loc, "err": err}) + "\n")


@pytest.fixture
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        pg = ctx.new_page()
        yield pg
        browser.close()


def timed(tc, loc, fn):
    t0 = time.perf_counter()
    try:
        fn()
        log(tc, True, (time.perf_counter() - t0) * 1000, loc)
    except Exception as e:
        log(tc, False, (time.perf_counter() - t0) * 1000, loc, str(e)[:120])
        raise


# ── 시나리오 A: 동적 로딩 (auto-wait) ────────────────────────────
# 명시적 wait 코드가 0줄. expect()와 click()이 자동으로 대기.
def test_A_dynamic_loading(page):
    def body():
        page.goto(f"{BASE}/dynamic-loading/1")
        page.click("#start button")          # 클릭 가능해질 때까지 auto-wait
        expect(page.locator("#finish")).to_contain_text("hello world", ignore_case=True)
    # 대기 관련 코드 라인 = 0 (전부 내장)
    timed("A_dynamic", loc=0, fn=body)


# ── 시나리오 B: 네트워크 가로채기 (route) ────────────────────────
# route() 한 줄로 요청을 가로채 차단. 외부 프록시/CDP 준비 불필요.
def test_B_network_intercept(page):
    def body():
        # 이미지 요청을 한 줄로 차단
        page.route("**/*.{png,jpg,gif}", lambda route: route.abort())
        page.goto(f"{BASE}/")
        assert page.title() != ""
    # 가로채기 코드 라인 = 1
    timed("B_network", loc=1, fn=body)


# ── 시나리오 C: 시맨틱 로케이터 ──────────────────────────────────
# get_by_label / get_by_role 로 '사용자가 보는 방식'대로 요소 지정.
def test_C_locator(page):
    def body():
        page.goto(f"{BASE}/login")
        # 구조(css/xpath)가 아니라 의미(label/role)로 지정
        page.get_by_label("Username").fill("practice")
        page.get_by_label("Password").fill("SuperSecretPassword!")
        page.get_by_role("button", name="Login").click()
        expect(page.locator("#flash")).to_contain_text("secure area", ignore_case=True)
    # 시맨틱 로케이터 사용 = 가독성/안정성 우위
    timed("C_locator", loc=4, fn=body)
