"""P1: kiểm toán kết quả hiện có (results_v2) theo chính sách kiểm soát; không gọi LLM."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .governance.policy import analyze_source

ROOT = Path(__file__).resolve().parent.parent


def scan_tests(results: Path) -> pd.DataFrame:
    rows = []
    for tool_dir in sorted(results.glob("tests/rep*/*")):
        rep, tool = tool_dir.parent.name, tool_dir.name
        for f in sorted(tool_dir.glob("*/test_*.py")):
            if "_cleaned" in f.parts or "sources" in f.parts:
                continue
            rep_ = analyze_source(f.read_text(encoding="utf-8", errors="replace"))
            kinds = sorted({x.rule for x in rep_.findings if x.severity == "block"})
            rows.append(dict(rep=rep, tool=tool, module=f.parent.name, file=f.name, tests=rep_.tests,
                             syntax_error=rep_.syntax_error, blocked=rep_.blocked,
                             block_rules=";".join(kinds),
                             block_count=sum(x.severity == "block" for x in rep_.findings),
                             warn_count=sum(x.severity == "warn" for x in rep_.findings),
                             no_assert_tests=rep_.no_assert_tests, xfail_tests=rep_.xfail_tests,
                             duplicate_tests=rep_.duplicate_tests))
    return pd.DataFrame(rows)


def stage_rates(results: Path) -> pd.DataFrame:
    m = pd.read_csv(results / "metrics.csv")
    g = m.groupby("tool")[["tests_raw", "passed_raw", "tests_final", "removed_tests", "dropped_files"]].sum()
    # test nằm trong file mất hoàn toàn vì lỗi cú pháp: ước lượng bằng số test của giai đoạn sửa lỗi cùng rep/module
    lost = 0
    z = m[(m.tool == "llm_zero") & (m.dropped_files > 0)]
    for _, r in z.iterrows():
        rp = m[(m.tool == "llm_repair") & (m.rep == r.rep) & (m.module == r.module)]
        lost += int(rp.tests_raw.iloc[0]) if len(rp) else 0
    g["lost_tests_est"] = 0
    g.loc["llm_zero", "lost_tests_est"] = lost
    g["pass_first_share"] = g.passed_raw / g.tests_raw
    g["a_test_incl_lost"] = g.passed_raw / (g.tests_raw + g.lost_tests_est)
    g["kept_share"] = g.tests_final / g.tests_raw
    return g.reset_index()


def recovery(results: Path) -> dict:
    r = pd.read_csv(results / "repair.csv")
    out = {}
    for stage, d in r.groupby("stage"):
        first = d[d.step == "r0"].set_index(["rep", "module"])
        last = d.sort_values("step").groupby(["rep", "module"]).tail(1).set_index(["rep", "module"])
        f0 = int(first.failed.sum()); ce0 = int(first.collection_error.sum())
        f1 = int(last.loc[first.index].failed.sum()); ce1 = int(last.loc[first.index].collection_error.sum())
        out[stage] = dict(failed_first=f0, failed_last=f1, collection_errors_first=ce0,
                          collection_errors_last=ce1, runs=len(first),
                          recovered_share=(f0 - f1) / f0 if f0 else None)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(ROOT / "results_v2"))
    ap.add_argument("--out", default=str(ROOT / "results_v3"))
    a = ap.parse_args()
    results, out = Path(a.results), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    scan = scan_tests(results)
    scan.to_csv(out / "audit_files.csv", index=False)
    summ = scan.groupby("tool").agg(files=("file", "count"), tests=("tests", "sum"), blocked_files=("blocked", "sum"),
                                    block_findings=("block_count", "sum"), warn_findings=("warn_count", "sum"),
                                    no_assert=("no_assert_tests", "sum"), xfail=("xfail_tests", "sum"),
                                    duplicates=("duplicate_tests", "sum")).reset_index()
    summ.to_csv(out / "audit_by_tool.csv", index=False)
    stage_rates(results).to_csv(out / "audit_stage_rates.csv", index=False)
    (out / "audit_recovery.json").write_text(json.dumps(recovery(results), indent=2), encoding="utf-8")
    print(summ.to_string(index=False))
    print(stage_rates(results).to_string(index=False))
    print(json.dumps(recovery(results), indent=2))
    if len(scan) and scan.block_rules.str.len().gt(0).any():
        print(scan[scan.block_rules.str.len() > 0][["rep", "tool", "module", "block_rules"]].to_string(index=False))


if __name__ == "__main__":
    main()
