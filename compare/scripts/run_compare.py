#!/usr/bin/env python3
"""
비교 러너.
- 두 구현을 N회 반복 실행
- 시나리오(A/B/C)별 속도/성공률/대기코드량 집계
- results/report.html (시각 리포트) + results/summary.json 생성

실행: python scripts/run_compare.py --runs 5
"""
import argparse
import json
import os
import subprocess
import statistics
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
SCENARIOS = {
    "A_dynamic": "동적 로딩 (auto-wait vs 명시적 wait)",
    "B_network": "네트워크 가로채기 (route vs CDP/프록시)",
    "C_locator": "로케이터 (시맨틱 vs CSS/XPath)",
}


def reset():
    for f in ("selenium_raw.jsonl", "playwright_raw.jsonl"):
        p = os.path.join(RESULTS, f)
        if os.path.exists(p):
            os.remove(p)


def run(path, label, runs):
    print(f"\n=== {label} — {runs}회 ===")
    for i in range(runs):
        print(f"  {i+1}/{runs}", end=" ", flush=True)
        subprocess.run(["python", "-m", "pytest", path, "-q", "-p", "no:cacheprovider"],
                       cwd=ROOT, capture_output=True, text=True)
    print()


def load(fname):
    p = os.path.join(RESULTS, fname)
    rows = []
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            rows = [json.loads(l) for l in f if l.strip()]
    return rows


def agg(rows):
    d = defaultdict(lambda: {"times": [], "ok": 0, "total": 0, "loc": None})
    for r in rows:
        s = d[r["tc"]]
        s["total"] += 1
        s["loc"] = r["loc"]
        if r["ok"]:
            s["ok"] += 1
            s["times"].append(r["ms"])
    return d


def summarize(sel, pw, runs):
    out = {"runs": runs, "scenarios": []}
    for key, name in SCENARIOS.items():
        s, p = sel.get(key, {}), pw.get(key, {})
        s_ms = statistics.mean(s["times"]) if s.get("times") else None
        p_ms = statistics.mean(p["times"]) if p.get("times") else None
        out["scenarios"].append({
            "key": key, "name": name,
            "sel_ms": round(s_ms) if s_ms else None,
            "pw_ms": round(p_ms) if p_ms else None,
            "sel_ok": f"{s.get('ok',0)}/{s.get('total',0)}",
            "pw_ok": f"{p.get('ok',0)}/{p.get('total',0)}",
            "sel_loc": s.get("loc"), "pw_loc": p.get("loc"),
        })
    return out


def html_report(summary):
    rows = ""
    for sc in summary["scenarios"]:
        faster = ""
        if sc["sel_ms"] and sc["pw_ms"]:
            ratio = sc["sel_ms"] / sc["pw_ms"]
            faster = f"Playwright {ratio:.1f}× 빠름" if ratio >= 1 else f"Selenium {1/ratio:.1f}× 빠름"
        rows += f"""
        <tr>
          <td class="name">{sc['name']}</td>
          <td>{sc['sel_ms'] or '—'} ms</td>
          <td>{sc['pw_ms'] or '—'} ms</td>
          <td class="hl">{faster}</td>
          <td>{sc['sel_ok']}</td>
          <td>{sc['pw_ok']}</td>
          <td>{sc['sel_loc']}</td>
          <td>{sc['pw_loc']}</td>
        </tr>"""
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<title>Selenium vs Playwright 비교</title>
<style>
  body{{font-family:-apple-system,'Malgun Gothic',sans-serif;max-width:920px;margin:40px auto;color:#1a1a2e;padding:0 16px}}
  h1{{font-size:26px;border-bottom:3px solid #16c79a;padding-bottom:8px}}
  .sub{{color:#666;margin-bottom:24px}}
  table{{width:100%;border-collapse:collapse;margin:20px 0;font-size:14px}}
  th,td{{padding:10px 8px;text-align:center;border-bottom:1px solid #e0e0e0}}
  th{{background:#16213e;color:#fff;font-weight:600}}
  td.name{{text-align:left;font-weight:600}}
  td.hl{{color:#16c79a;font-weight:700}}
  .grp{{background:#0f3460;color:#fff}}
  .note{{background:#f5f7fa;padding:16px;border-radius:8px;font-size:13px;line-height:1.7}}
</style></head><body>
<h1>Selenium vs Playwright — 직접 써본 비교</h1>
<p class="sub">동일 시나리오 3종을 양쪽 도구로 구현 · {summary['runs']}회 반복 실행 · 타깃 practice.expandtesting.com</p>
<table>
  <tr><th rowspan="2">시나리오</th><th colspan="3" class="grp">실행 속도</th>
      <th colspan="2" class="grp">안정성(성공/시도)</th><th colspan="2" class="grp">대기/준비 코드 라인</th></tr>
  <tr><th>Selenium</th><th>Playwright</th><th>비교</th><th>Selenium</th><th>Playwright</th><th>Selenium</th><th>Playwright</th></tr>
  {rows}
</table>
<div class="note">
<b>읽는 법.</b> 속도는 낮을수록 빠름. 안정성은 반복 실행 중 성공 횟수.
'대기/준비 코드 라인'은 같은 작업을 하기 위해 들인 부가 코드량 — 동적 로딩에서 Selenium은
명시적 wait 3줄이 필요하지만 Playwright는 0줄(auto-wait 내장), 네트워크 가로채기도
Selenium은 CDP 준비 4줄 vs Playwright route() 1줄. 숫자가 작을수록 코드가 간결하다는 뜻.
</div>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=5)
    args = ap.parse_args()

    reset()
    run("selenium_impl/test_diff.py", "Selenium", args.runs)
    run("playwright_impl/test_diff.py", "Playwright", args.runs)

    sel = agg(load("selenium_raw.jsonl"))
    pw = agg(load("playwright_raw.jsonl"))
    summary = summarize(sel, pw, args.runs)

    with open(os.path.join(RESULTS, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with open(os.path.join(RESULTS, "report.html"), "w", encoding="utf-8") as f:
        f.write(html_report(summary))

    print(f"\n생성: results/report.html, results/summary.json\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
