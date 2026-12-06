"""P4/P6: các thước đo độ chính xác (recall bug, báo động giả, doctest, model chấm đã hiệu chỉnh)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .config import ROOT, load_config
from .governance import doctest_oracle
from .stats import rogan_gladen, wilson

V3 = ROOT / "results_v3"


def load_bug_sets() -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, alarms = [], []
    for d in sorted((V3 / "sets").glob("*")):
        if (d / "bugs.csv").exists():
            b = pd.read_csv(d / "bugs.csv"); b["set"] = d.name; rows.append(b)
            a = pd.read_csv(d / "bugs_false_alarms.csv"); a["set"] = d.name; alarms.append(a)
    return pd.concat(rows, ignore_index=True), pd.concat(alarms, ignore_index=True)


def bug_table(b: pd.DataFrame) -> pd.DataFrame:
    out = []
    for tool, g in b.groupby("tool"):
        n = len(g)
        for outcome in ("detected", "enshrined", "missed"):
            k = int((g.outcome == outcome).sum())
            p, lo, hi = wilson(k, n)
            out.append(dict(tool=tool, outcome=outcome, k=k, n=n, rate=p, ci_low=lo, ci_high=hi,
                            bugs=g[["set", "module", "bug"]].drop_duplicates().shape[0]))
    return pd.DataFrame(out)


def alarm_table(a: pd.DataFrame) -> pd.DataFrame:
    out = []
    for tool, g in a.groupby("tool"):
        k, n = int(g.fail_on_correct_code.sum()), int(g.tests.sum())
        p, lo, hi = wilson(k, n)
        out.append(dict(tool=tool, fail_on_correct=k, tests=n, rate=p, ci_low=lo, ci_high=hi))
    return pd.DataFrame(out)


def doctest_table(cfg) -> pd.DataFrame:
    rows = []
    for t in cfg.targets():
        ex = doctest_oracle.collect_examples(t.module, t.src_root)
        for tool in ("pynguin", "llm_zero", "llm_cov"):
            touched = contra = 0
            for rep in range(3):
                d = ROOT / "results_v2" / "tests" / f"rep{rep}" / tool / t.module
                files = sorted((d / "_cleaned").glob("test_*.py")) or sorted(d.glob("test_*.py"))
                r = doctest_oracle.check_suite(ex, files)
                touched += r["touched"]; contra += r["contradicted"]
            rows.append(dict(module=t.module, tool=tool, examples=len(ex), touched=touched, contradicted=contra))
    return pd.DataFrame(rows)


def calibration_metrics() -> dict | None:
    f = V3 / "review" / "calibration.jsonl"
    if not f.exists():
        return None
    df = pd.DataFrame([json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()])
    df = df[df.verdict.isin(["correct", "incorrect", "unsure"])]
    neg = df[df.label == "incorrect"]; pos = df[df.label == "correct"]
    tp = int((neg.verdict == "incorrect").sum()); fn = len(neg) - tp
    fp = int((pos.verdict == "incorrect").sum()); tn = len(pos) - fp
    tpr_p, tpr_lo, tpr_hi = wilson(tp, len(neg)); fpr_p, fpr_lo, fpr_hi = wilson(fp, len(pos))
    prec = tp / (tp + fp) if tp + fp else float("nan")
    unsure = float((df.verdict == "unsure").mean())
    return dict(n=len(df), n_incorrect=len(neg), n_correct=len(pos), tp=tp, fn=fn, fp=fp, tn=tn,
                tpr=tpr_p, tpr_ci=(tpr_lo, tpr_hi), fpr=fpr_p, fpr_ci=(fpr_lo, fpr_hi), precision=prec, unsure_share=unsure)


def applied_table(cal: dict | None) -> pd.DataFrame | None:
    f = V3 / "review" / "applied.jsonl"
    if not f.exists():
        return None
    df = pd.DataFrame([json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()])
    df = df[df.verdict.isin(["correct", "incorrect", "unsure"])]
    out = []
    for tool, g in df.groupby("tool"):
        k, n = int((g.verdict == "incorrect").sum()), len(g)
        p, lo, hi = wilson(k, n)
        row = dict(tool=tool, n=n, flagged_incorrect=k, flag_rate=p, ci_low=lo, ci_high=hi,
                   unsure_rate=float((g.verdict == "unsure").mean()))
        if cal:
            row["corrected_wrong_rate"] = rogan_gladen(p, cal["tpr"], cal["fpr"])
            row["corrected_low"] = rogan_gladen(lo, cal["tpr"], cal["fpr"])
            row["corrected_high"] = rogan_gladen(hi, cal["tpr"], cal["fpr"])
        out.append(row)
    return pd.DataFrame(out)


def main() -> None:
    cfg = load_config(ROOT / "config_v2.yaml")
    out = V3 / "accuracy"; out.mkdir(parents=True, exist_ok=True)
    b, a = load_bug_sets()
    bug_table(b).to_csv(out / "bug_recall.csv", index=False)
    alarm_table(a).to_csv(out / "false_alarms.csv", index=False)
    d = doctest_table(cfg); d.to_csv(out / "doctest.csv", index=False)
    cal = calibration_metrics()
    if cal:
        (out / "judge_calibration.json").write_text(json.dumps(cal, indent=2), encoding="utf-8")
    ap = applied_table(cal)
    if ap is not None:
        ap.to_csv(out / "judge_applied.csv", index=False)
    pd.set_option("display.width", 200)
    print(bug_table(b).to_string(index=False)); print(alarm_table(a).to_string(index=False))
    print(d.groupby("tool")[["examples", "touched", "contradicted"]].sum())
    print(cal); print(ap)


if __name__ == "__main__":
    main()
