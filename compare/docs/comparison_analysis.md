# Selenium vs Playwright — 직접 써보고 정리한 차이

> 동일한 3개 시나리오를 양쪽 도구로 구현해보며 느낀 실질적 차이.
> 이력서/면접에서 "둘 다 써봤고 이런 점에서 Playwright가 낫더라"를 근거 있게 말하기 위한 정리.

## 한 줄 결론
새 프로젝트라면 Playwright가 낫다. auto-wait로 flaky가 크게 줄고, 네트워크 가로채기·시맨틱 로케이터가 내장이라 같은 작업을 훨씬 적은 코드로 안정적으로 짤 수 있었다. 다만 레거시 Selenium 자산, Ruby/Kotlin, Appium 모바일이 필요하면 Selenium이 여전히 유효하다.

---

## 차이 1. 대기 방식 — flaky의 근본 원인

**겪은 것**: 동적 로딩 시나리오(버튼 클릭 → 잠시 후 요소 등장)에서, Selenium은 `WebDriverWait`로 "클릭 가능해질 때까지", "보일 때까지"를 매번 명시해야 했다. 이 명시적 wait를 빼면 바로 깨진다. Playwright는 `click()`과 `expect()`가 요소가 준비될 때까지 자동으로 기다려서 wait 코드가 0줄이었다.

**왜 그런가 (아키텍처)**: Selenium은 테스트 코드 → 브라우저 드라이버(ChromeDriver 등) → 브라우저로 가는 번역 계층이 있고, 이 추가 홉에서 "명령을 보냈는데 요소가 아직 준비 안 됨" 같은 레이스 컨디션이 생긴다. 이게 Selenium flaky의 역사적 원인이다. Playwright는 CDP(Chrome DevTools Protocol) 기반 WebSocket 단일 연결로 브라우저와 직접 통신하고, 액션 전에 요소의 actionability(보이는지·활성인지·가려지지 않았는지)를 자동 체크한다.

**면접 한 줄**: "Selenium은 모든 동적 요소에 명시적 wait를 걸어야 했고 빼면 flaky가 났는데, Playwright는 actionability를 자동 체크해서 wait 코드 없이도 안정적이었습니다. 벤치마크상으로도 auto-wait가 flaky를 약 60% 줄이는 걸로 보고됩니다."

---

## 차이 2. 네트워크 가로채기 — 코드량이 극적으로 갈림

**겪은 것**: 특정 요청(이미지)을 차단하는 작업에서, Playwright는 `page.route("**/*.{png,jpg,gif}", lambda r: r.abort())` 한 줄이면 됐다. Selenium은 내장 기능이 없어서 CDP 명령(`Network.enable`, `Network.setBlockedURLs`)을 직접 호출하는 준비 코드가 여러 줄 필요했다.

**왜 그런가**: Selenium은 네트워크 가로채기가 기본 제공되지 않는다. 전통적으로 외부 프록시(BrowserMob — 2017년 이후 방치됨)나 WireMock 같은 별도 목 서버, 또는 Selenium 4의 실험적 BiDi 네트워크 모듈이 필요하다. Playwright는 `route()`가 1급 기능이다.

**면접 한 줄**: "API 응답을 목킹하거나 요청을 차단하는 시나리오에서 차이가 가장 컸습니다. Playwright는 route() 한 줄, Selenium은 CDP를 직접 다루거나 외부 프록시를 붙여야 했습니다."

---

## 차이 3. 로케이터 — 구조 기반 vs 의미 기반

**겪은 것**: 로그인 폼에서 Playwright는 `get_by_label("Username")`, `get_by_role("button", name="Login")`처럼 "사용자가 화면에서 보는 의미"로 요소를 지정할 수 있었다. Selenium은 `By.CSS_SELECTOR`, `By.XPATH` 같은 구조적 셀렉터가 주력이라, 버튼을 XPath로 잡는 식이었다.

**왜 그런가**: Playwright는 6가지 내장 로케이터 전략(getByRole/getByLabel/getByText 등)을 제공하고, Selenium은 By.* 기반 ID/CSS/XPath 2가지가 주력이다. 시맨틱 로케이터는 개발자가 HTML을 어떻게 짰는지가 아니라 사용자가 페이지를 보는 방식과 일치해서, UI 구조가 바뀌어도 덜 깨지고 가독성도 좋다.

**면접 한 줄**: "Playwright의 role/label 기반 로케이터가 XPath보다 읽기 쉽고, UI 구조 변경에 덜 취약했습니다. 접근성 속성에 기반하니 사용자 관점과도 맞고요."

---

## 객관적 맥락 (2026 기준)
- Playwright가 QA 채택률 약 45%로 Selenium(약 22%)을 처음 추월
- 직접 브라우저 프로토콜(CDP) vs WebDriver 번역 계층 → Playwright가 속도 우위
- 설치: Playwright는 한 명령으로 러너+브라우저+디버깅 도구까지, Selenium은 드라이버 별도 관리
- Selenium도 4 이후 BiDi(WebSocket) 도입으로 격차를 좁히는 중 — "Selenium이 옛날 그대로다"라고 단정하면 안 됨 (면접에서 균형 잡힌 시각으로 보임)

## Selenium이 여전히 나은 경우 (균형)
- 이미 수천 개의 안정적인 Selenium 테스트 자산이 있을 때 (마이그레이션 비용 > 이득)
- Ruby, Kotlin 등 Playwright가 약한 언어가 필요할 때
- Appium을 통한 네이티브 모바일 테스트가 필요할 때
- 레거시 브라우저(구형 IE 등) 지원이 필요할 때
