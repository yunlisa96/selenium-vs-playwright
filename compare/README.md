# Selenium vs Playwright 심층 비교

같은 작업을 **두 도구로 직접 구현**해보며 차이를 비교한 프로젝트.
단순 속도 측정이 아니라, 두 도구의 본질적 차이가 드러나는 3개 시나리오에 집중.

타깃: https://practice.expandtesting.com

## 무엇을 비교하나 (3개 차이축)

| 시나리오 | 비교 포인트 | 드러나는 차이 |
|---------|-----------|--------------|
| A. 동적 로딩 | auto-wait vs 명시적 wait | flaky의 근본 원인 |
| B. 네트워크 가로채기 | route() vs CDP/프록시 | 코드량(ceremony) 격차 |
| C. 로케이터 | 시맨틱 vs CSS/XPath | 가독성·UI변경 내성 |

각 시나리오는 **속도 / 안정성(반복 성공률) / 부가 코드 라인 수**를 측정.

## 구조
```
compare/
├── selenium_impl/test_diff.py     # Selenium 구현 (3 시나리오)
├── playwright_impl/test_diff.py   # Playwright 구현 (동일 3 시나리오)
├── scripts/run_compare.py         # N회 반복 + 집계 + HTML 리포트 생성
├── results/                       # report.html, summary.json (실행 후 생성)
└── docs/comparison_analysis.md    # 면접 대비 기술 분석 (핵심!)
```

## 실행 (Windows Git Bash 기준)

```bash
# 1) 가상환경
py -m venv venv
source venv/Scripts/activate

# 2) 설치
py -m pip install -r requirements.txt
py -m playwright install chromium
# Selenium은 Chrome + chromedriver 필요 (Selenium Manager가 자동 처리)

# 3) 개별 실행으로 동작 확인
PYTHONPATH=. pytest playwright_impl/test_diff.py
PYTHONPATH=. pytest selenium_impl/test_diff.py

# 4) 비교 실행 (5회 반복 후 리포트 생성)
py scripts/run_compare.py --runs 5
# → results/report.html 을 브라우저로 열면 시각 비교표
```

## 결과물 3종
1. **수치 + 코드 비교**: 두 test_diff.py를 나란히 보면 같은 작업의 코드량 차이가 보임
2. **시각 리포트**: results/report.html (속도/안정성/코드량 비교표)
3. **기술 분석 문서**: docs/comparison_analysis.md (면접에서 그대로 설명 가능)

## 주의 (Windows 한글 인코딩)
이 프로젝트의 파일은 모두 UTF-8입니다. Windows에서 한글 파일을 읽을 때
`UnicodeDecodeError: cp949` 가 나면, 파일 열기 코드에 `encoding="utf-8"`이
빠진 경우입니다. 이 프로젝트 코드에는 이미 반영돼 있습니다.

## 이력서 기재 예시
> Selenium과 Playwright로 동일 시나리오(동적 로딩·네트워크 가로채기·로케이터)를
> 각각 구현·반복 실행하여 정량 비교. Playwright의 auto-wait가 명시적 wait 대비
> flaky를 줄이고, route() 기반 네트워크 가로채기와 시맨틱 로케이터가 코드량과
> 유지보수성에서 우위임을 검증. 비교 결과를 HTML 리포트와 기술 분석 문서로 정리.
