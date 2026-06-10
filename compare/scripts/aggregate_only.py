#!/usr/bin/env python3
"""
집계 전용 스크립트.
- 테스트를 실행하지 않고, 이미 쌓여 있는 results/*.jsonl 기록만 읽어 집계한다.
- run_compare.py의 자동 실행(subprocess)이 에러를 삼키는 문제를 디버깅하기 위해,
  '실행'과 '집계'를 분리한 버전. (트러블슈팅 3-3 참고)

사용법:
  1) 테스트를 직접 N회 실행 (에러가 터미널에 그대로 보임)
     for i in 1 2 3 4 5; do python -m pytest selenium_impl/test_diff.py -q; done
     for i in 1 2 3 4 5; do python -m pytest playwright_impl/test_diff.py -q; done
  2) 집계만 수행
     python scripts/aggregate_only.py --runs 5
"""
import argparse
import json
import os

# run_compare.py의 집계/리포트 함수를 그대로 재사용 (로직 중복 방지)
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_compare import RESULTS, load, agg, summarize, html_report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=5,
                    help="리포트에 표시할 반복 횟수 (실제 실행은 하지 않음)")
    args = ap.parse_args()

    sel = agg(load("selenium_raw.jsonl"))
    pw = agg(load("playwright_raw.jsonl"))

    if not sel and not pw:
        print("results/ 에 기록이 없습니다. 먼저 pytest로 테스트를 실행하세요.")
        return

    summary = summarize(sel, pw, args.runs)

    with open(os.path.join(RESULTS, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with open(os.path.join(RESULTS, "report.html"), "w", encoding="utf-8") as f:
        f.write(html_report(summary))

    print("생성: results/report.html, results/summary.json\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
