# Selenium vs Playwright Comparison

Selenium과 Playwright를 이용하여 동일한 테스트 시나리오를 구현하고 실행 결과를 비교한 프로젝트입니다.

단순히 인터넷에서 알려진 장단점을 정리하는 것이 아니라, 실제로 동일한 환경에서 테스트를 수행하여 실행 속도, 안정성, 코드 작성량 등을 비교해보는 것을 목표로 진행하였습니다.

## 테스트 환경

* Python
* Selenium
* Playwright
* Pytest
* Windows 11

## 테스트 대상

* https://practice.expandtesting.com

## 비교 시나리오

### 1. Dynamic Loading

동적으로 생성되는 요소를 대상으로 대기 및 로딩 처리 비교

### 2. Network Intercept

네트워크 요청 처리 방식 비교

### 3. Locator

요소 탐색 및 상호작용 방식 비교

## 측정 항목

* 실행 시간
* 성공률
* 대기 처리 코드 수
* 테스트 안정성

## 주요 결과

| 시나리오              | Selenium | Playwright |
| ----------------- | -------- | ---------- |
| Dynamic Loading   | 8,610 ms | 3,882 ms   |
| Network Intercept | 4,205 ms | 3,431 ms   |
| Locator           | 6,697 ms | 4,636 ms   |

실험 결과 모든 시나리오에서 Playwright가 더 빠른 실행 속도를 보였으며, 자동 대기(Auto Waiting) 기능으로 인해 별도의 대기 코드 작성이 적었다.

## 주요 트러블슈팅

* UTF-8 / cp949 인코딩 문제 해결
* 광고 iframe으로 인한 Flaky Test 분석 및 해결
* 테스트 결과 집계 스크립트 디버깅

## 프로젝트를 통해 배운 점

* Selenium과 Playwright의 차이를 실제 테스트를 통해 비교할 수 있었다.
* 테스트 자동화에서 속도뿐 아니라 안정성과 유지보수성도 중요하다는 점을 확인하였다.
* Flaky Test 발생 원인을 분석하고 안정화하는 과정을 경험할 수 있었다.
* 프로젝트 목적과 환경에 맞는 도구 선택이 중요하다는 점을 배울 수 있었다.
