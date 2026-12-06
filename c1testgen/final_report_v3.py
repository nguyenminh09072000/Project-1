"""P6: tổng hợp số liệu giai đoạn 2 -> results_v3/report/{numbers.json, ket_qua_v3.md, *.png}."""
from __future__ import annotations

import glob
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .accuracy import alarm_table, applied_table, bug_table, calibration_metrics, load_bug_sets
from .config import ROOT
from .stats import bootstrap_mean, wilson

V3 = ROOT / "results_v3"
OUT = V3 / "report"
STAGES = ["llm_zero", "llm_repair", "llm_cov", "llm_mut"]
HUMAN_MIN_PER_TEST = {"thấp": 2, "giữa": 5, "cao": 10}   # GIẢ ĐỊNH khai báo, không phải số đo
RED, GOLD, GREY, GREEN = "#C00000", "#E5A00D", "#595959", "#1E8E3E"


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def paired_ratio(m: pd.DataFrame, base: str, tool: str, iters: int = 10000) -> tuple[float, float, float]:
    """Giảm thời gian = 1 - tổng(tool)/tổng(base), bootstrap theo module (ghép cặp)."""
    import random
    p = m.pivot(index="module", columns="tool", values="secs")[[base, tool]].dropna()
    b, t = list(p[base]), list(p[tool])
    rng = random.Random(7)
    vals = []
    for _ in range(iters):
        idx = [rng.randrange(len(b)) for _ in b]
        vals.append(1 - sum(t[i] for i in idx) / sum(b[i] for i in idx))
    vals.sort()
    return 1 - sum(t) / sum(b), vals[int(0.025 * iters)], vals[int(0.975 * iters) - 1]


def timing() -> dict:
    m = pd.read_csv(V3 / "timing" / "metrics.csv")
    m = m[m.rep == 0]
    secs = {}
    for f in glob.glob(str(V3 / "timing" / "tests" / "rep0" / "*" / "*" / "meta.json")):
        x = json.load(open(f, encoding="utf-8"))
        secs[(x["tool"], x["module"])] = x["generation_seconds"]
    m["secs"] = [secs.get((r.tool, r.module), r.generation_seconds) for r in m.itertuples()]
    res = {"per_tool": {}}
    for tool, g in m.groupby("tool"):
        res["per_tool"][tool] = dict(
            n=len(g), secs=bootstrap_mean(list(g.secs)), line=bootstrap_mean(list(g.line_coverage)),
            branch=bootstrap_mean(list(g.branch_coverage)), mutation=bootstrap_mean(list(g.mutation_score)),
            tests=bootstrap_mean(list(g.tests_final)))
    piv = m.pivot(index="module", columns="tool", values=["secs", "line_coverage", "mutation_score"])
    reach, t_target, speed = 0, [], []
    for mod in piv.index:
        for st in STAGES:
            if piv.loc[mod, ("line_coverage", st)] >= 0.90 and piv.loc[mod, ("mutation_score", st)] >= 0.80:
                t_target.append(float(piv.loc[mod, ("secs", st)])); reach += 1
                speed.append((float(piv.loc[mod, ("secs", "pynguin")]) - t_target[-1]) / float(piv.loc[mod, ("secs", "pynguin")]))
                break
    py = piv.xs("pynguin", axis=1, level=1)
    res["target"] = dict(
        llm_modules_reaching=reach, modules=len(piv.index), t_to_target=bootstrap_mean(t_target),
        pynguin_modules_reaching=int(((py["line_coverage"] >= 0.9) & (py["mutation_score"] >= 0.8)).sum()),
        speedup_vs_pynguin=paired_ratio(m, "pynguin", "llm_cov"), speedup_repair_vs_pynguin=paired_ratio(m, "pynguin", "llm_repair"))
    tests_llm = res["per_tool"]["llm_cov"]["tests"][0]
    res["human_estimate"] = {k: dict(minutes_per_test=v, hours_for_llm_suite=tests_llm * v / 60) for k, v in HUMAN_MIN_PER_TEST.items()}
    res["human_estimate"]["llm_machine_seconds"] = res["per_tool"]["llm_cov"]["secs"][0]
    return res


def automation() -> dict:
    stage = pd.read_csv(V3 / "audit_stage_rates.csv").set_index("tool")
    rec = json.loads((V3 / "audit_recovery.json").read_text(encoding="utf-8"))
    app = pd.read_csv(V3 / "accuracy" / "judge_applied.csv").set_index("tool") if (V3 / "accuracy" / "judge_applied.csv").exists() else None
    out = dict(a_test_zero_excl_lost=stage.loc["llm_zero", "pass_first_share"], a_test_zero_incl_lost=stage.loc["llm_zero", "a_test_incl_lost"],
               failed_first=sum(v["failed_first"] for v in rec.values()), failed_last=sum(v["failed_last"] for v in rec.values()),
               files_lost_first=2, files_lost_after_repair=0)
    ap = pd.DataFrame([json.loads(l) for l in (V3 / "review" / "applied.jsonl").read_text(encoding="utf-8").splitlines()])
    ap = ap[ap.verdict.isin(["correct", "incorrect", "unsure"])]
    esc = {}
    for tool, g in ap.groupby("tool"):
        k = int((g.verdict != "correct").sum()); esc[tool] = dict(n=len(g), escalated=k, rate=wilson(k, len(g)))
    out["escalation"] = esc
    return out


def controls() -> dict:
    c = pd.read_csv(V3 / "controls.csv")
    bad = c[c.category != "good"]
    dang = c[c.category == "danger"]
    return dict(cases=len(c), bad=len(bad), caught=int(bad.caught_by_stack.sum()), escaped=int(bad.escaped.sum()),
                good=int((c.category == "good").sum()), false_rejection=int(c.false_rejection.sum()),
                k2_alone=int(bad.K2_blocked.sum()), k4_alone=int(bad.K4_rejected.sum()),
                k1_prevented_of_danger=int((dang.K1_effect_under_sandbox == False).sum()), danger=len(dang),  # noqa: E712
                run1_escapes=int(pd.read_csv(V3 / "controls_run1.csv").escaped.sum()))


def accuracy() -> dict:
    b, a = load_bug_sets()
    bt, at = bug_table(b), alarm_table(a)
    tb = pd.concat([pd.read_csv(f) for f in glob.glob(str(V3 / "sets" / "*" / "bugs_tdd.csv"))])
    ta = pd.concat([pd.read_csv(f) for f in glob.glob(str(V3 / "sets" / "*" / "bugs_false_alarms_tdd.csv"))])
    n = len(tb)
    tdd = {o: wilson(int((tb.outcome == o).sum()), n) for o in ("detected", "enshrined", "missed")}
    tdd["n"] = n
    tdd["false_alarm"] = wilson(int(ta.fail_on_correct_code.sum()), int(ta.tests.sum()))
    cal = calibration_metrics()
    dt = pd.read_csv(V3 / "accuracy" / "doctest.csv").groupby("tool")[["examples", "touched", "contradicted"]].sum()
    return dict(bug=bt.to_dict("records"), alarms=at.to_dict("records"), tdd=tdd, calibration=cal,
                doctest=dt.reset_index().to_dict("records"),
                n_bugs=int(b[["set", "module", "bug"]].drop_duplicates().shape[0]))


def figures(num: dict) -> None:
    plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
    # 1. phát hiện bug
    rows = [("Pynguin", 0.0, num["accuracy"]["bug"]), ]
    d = {(r["tool"], r["outcome"]): r["rate"] for r in num["accuracy"]["bug"]}
    labels = ["Pynguin", "AI tin vào code", "AI chỉ thấy tài liệu\n(kiểu TDD)", "AI thấy cả code\nvà tài liệu"]
    det = [d[("pynguin", "detected")], d[("llm_code", "detected")], num["accuracy"]["tdd"]["detected"][0], d[("llm_spec", "detected")]]
    ens = [d[("pynguin", "enshrined")], d[("llm_code", "enshrined")], num["accuracy"]["tdd"]["enshrined"][0], d[("llm_spec", "enshrined")]]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = range(len(labels))
    ax.bar([i - 0.2 for i in x], [100 * v for v in det], 0.38, color=GREEN, label="Phát hiện bug")
    ax.bar([i + 0.2 for i in x], [100 * v for v in ens], 0.38, color=RED, label="Hợp thức hóa bug")
    for i, (a_, b_) in enumerate(zip(det, ens)):
        ax.text(i - 0.2, 100 * a_ + 1.5, f"{100*a_:.0f}%", ha="center"); ax.text(i + 0.2, 100 * b_ + 1.5, f"{100*b_:.0f}%", ha="center")
    ax.set_xticks(list(x)); ax.set_xticklabels(labels); ax.set_ylim(0, 108); ax.set_ylabel("% lượt (bug × lần chạy)"); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(OUT / "bug_theo_cach_ra_lenh.png", dpi=160); plt.close(fig)
    # 2. thời gian và chất lượng
    t = num["timing"]["per_tool"]
    names = [("pynguin", "Pynguin"), ("llm_zero", "AI zero-shot"), ("llm_repair", "AI + sửa lỗi"), ("llm_cov", "AI + coverage")]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
    ax[0].bar([n for _, n in names], [t[k]["secs"][0] for k, _ in names], color=[GREY, GOLD, GOLD, RED])
    for i, (k, _) in enumerate(names):
        ax[0].text(i, t[k]["secs"][0] + 6, f"{t[k]['secs'][0]:.0f}s", ha="center")
    ax[0].set_ylabel("Giây / module (đo tuần tự)"); ax[0].tick_params(axis="x", rotation=15)
    ax[1].bar([n for _, n in names], [100 * t[k]["mutation"][0] for k, _ in names], color=[GREY, GOLD, GOLD, RED])
    for i, (k, _) in enumerate(names):
        ax[1].text(i, 100 * t[k]["mutation"][0] + 1, f"{100*t[k]['mutation'][0]:.0f}%", ha="center")
    ax[1].set_ylabel("Mutation score (%)"); ax[1].set_ylim(0, 105); ax[1].tick_params(axis="x", rotation=15)
    fig.tight_layout(); fig.savefig(OUT / "thoi_gian_va_chat_luong.png", dpi=160); plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    num = dict(timing=timing(), automation=automation(), controls=controls(), accuracy=accuracy())
    (OUT / "numbers.json").write_text(json.dumps(num, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
    figures(num)
    print(json.dumps(num, indent=1, ensure_ascii=False, default=float)[:6000])


if __name__ == "__main__":
    main()
