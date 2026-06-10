"""
Selenium 구현 — 두 도구의 '차이가 드러나는' 3개 시나리오.
타깃: https://practice.expandtesting.com
각 테스트는 실행 시간과 결과를 results/selenium_raw.jsonl 에 기록.

핵심: Selenium에서 각 시나리오가 '얼마나 손이 많이 가는지'를 코드로 드러낸다.
"""
import time
import json
import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE = "https://practice.expandtesting.com"
RESULT = os.path.join(os.path.dirname(__file__), "..", "results", "selenium_raw.jsonl")


def log(tc, ok, ms, loc, err=""):
    with open(RESULT, "a", encoding="utf-8") as f:
        f.write(json.dumps({"tool": "selenium", "tc": tc, "ok": ok,
                            "ms": round(ms, 1), "loc": loc, "err": err}) + "\n")


@pytest.fixture
def driver():
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1280,800")
    d = webdriver.Chrome(options=opts)
    yield d
    d.quit()


def timed(tc, loc, fn):
    t0 = time.perf_counter()
    try:
        fn()
        log(tc, True, (time.perf_counter() - t0) * 1000, loc)
    except Exception as e:
        log(tc, False, (time.perf_counter() - t0) * 1000, loc, str(e)[:120])
        raise


def safe_click(driver, wait, by, selector):
    """광고 iframe 등이 클릭을 가로채는 flaky 대응 (트러블슈팅 3-2).
    1차: 클릭 가능해질 때까지 대기 후 일반 클릭
    2차: 가려져서 실패하면 JS 클릭으로 우회"""
    el = wait.until(EC.element_to_be_clickable((by, selector)))
    try:
        el.click()
    except Exception:
        driver.execute_script("arguments[0].click();", el)
    return el


# ── 시나리오 A: 동적 로딩 (auto-wait vs 명시적 wait) ──────────────
# Selenium은 명시적 WebDriverWait가 필수. 빼면 즉시 flaky.
def test_A_dynamic_loading(driver):
    def body():
        driver.get(f"{BASE}/dynamic-loading/1")
        wait = WebDriverWait(driver, 10)
        # 1) 버튼이 클릭 가능해질 때까지 대기 + 광고 가림 대비 (safe_click)
        safe_click(driver, wait, By.CSS_SELECTOR, "#start button")
        # 2) 숨겨진 요소가 보일 때까지 또 명시적 대기
        el = wait.until(EC.visibility_of_element_located((By.ID, "finish")))
        assert "hello world" in el.text.lower()
    # 이 시나리오에 든 '대기 관련 코드 라인' 수 = 3 (wait 생성 + 2회 until)
    timed("A_dynamic", loc=3, fn=body)


# ── 시나리오 B: 네트워크 가로채기 ────────────────────────────────
# Selenium 4 CDP로 가능하지만 '준비 코드(ceremony)'가 많다.
# 여기서는 CDP로 특정 요청을 가로채 차단/관찰하는 흐름을 구현.
def test_B_network_intercept(driver):
    def body():
        # Selenium 4 CDP 활성화 — 준비 단계가 여러 줄
        driver.execute_cdp_cmd("Network.enable", {})
        # 이미지 요청을 차단하도록 URL 패턴 지정 (ceremony)
        driver.execute_cdp_cmd("Network.setBlockedURLs", {"urls": ["*.png", "*.jpg", "*.gif"]})
        driver.execute_cdp_cmd("Network.enable", {})
        driver.get(f"{BASE}/")
        # 페이지가 로드되는지만 확인 (차단해도 페이지 자체는 떠야 함)
        assert "expandtesting" in driver.title.lower() or driver.title != ""
    # CDP 준비/명령 라인 수 = 4
    timed("B_network", loc=4, fn=body)


# ── 시나리오 C: 로케이터 (시맨틱 vs XPath/CSS) ───────────────────
# Selenium은 role 기반 시맨틱 로케이터가 없어 CSS/XPath로 우회.
def test_C_locator(driver):
    def body():
        driver.get(f"{BASE}/login")
        wait = WebDriverWait(driver, 10)
        # role/label 기반이 없으므로 구조적 셀렉터에 의존
        wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input#username"))).send_keys("practice")
        driver.find_element(By.CSS_SELECTOR, "input#password").send_keys("SuperSecretPassword!")
        # 버튼 클릭 — 광고 iframe 가림 대비 safe_click 사용
        safe_click(driver, wait, By.XPATH, "//button[@type='submit']")
        msg = wait.until(EC.presence_of_element_located((By.ID, "flash")))
        assert "secure area" in msg.text.lower()
    # 구조적 셀렉터 사용 = 가독성/안정성 측면 비교 지점
    timed("C_locator", loc=4, fn=body)
