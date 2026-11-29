"""Aggregate results/metrics.csv into a Markdown report + charts."""
from __future__ import annotations

from itertools import product
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .config import Config  # noqa: E402

# fixed tool order -> fixed categorical slot (validated default palette, light mode)
TOOL_ORDER = ["pynguin", "llm_zero", "llm_repair", "llm_cov", "llm_mut"]
TOOL_LABEL = {"pynguin": "Pynguin (DynaMOSA)", "llm_zero": "LLM – zero-shot",
              "llm_repair": "LLM + repair", "llm_cov": "LLM + repair + coverage",
              "llm_mut": "LLM + repair + cov + mutation"}
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
METRICS = [("line_coverage", "Line coverage"), ("branch_coverage", "Branch coverage"),
           ("mutation_score", "Mutation score")]


def _tools(df: pd.DataFrame) -> list[str]:
    known = [t for t in TOOL_ORDER if t in set(df.tool)]
    return known + sorted(set(df.tool) - set(known))


def _a12(x: list[float], y: list[float]) -> float:
    """Vargha–Delaney A12: P(X > Y) + 0.5 P(X = Y)."""
    if not x or not y:
        return float("nan")
    gt = sum(a > b for a, b in product(x, y))
    eq = sum(a == b for a, b in product(x, y))
    return (gt + 0.5 * eq) / (len(x) * len(y))


def _magnitude(a: float) -> str:
    d = abs(a - 0.5)
    return "negligible" if d < 0.06 else "small" if d < 0.14 else "medium" if d < 0.21 else "large"


def _wilcoxon(x, y) -> str:
    try:
        from scipy.stats import wilcoxon
        diffs = [a - b for a, b in zip(x, y)]
        if all(d == 0 for d in diffs) or len(diffs) < 5:
            return "n/a"
        return f"{wilcoxon(x, y).pvalue:.4f}"
    except Exception:
        return "n/a (scipy?)"


def _bar_chart(df: pd.DataFrame, metric: str, title: str, path: Path) -> None:
    tools = _tools(df)
    pivot = df.groupby(["module", "tool"])[metric].mean().unstack("tool").reindex(columns=tools)
    pivot.loc["MEAN"] = pivot.mean()
    n_mod, n_tool = len(pivot.index), len(tools)
    fig, ax = plt.subplots(figsize=(max(8, 1.25 * n_mod * max(1, n_tool) / 3), 4.6), dpi=150)
    width = 0.8 / n_tool
    for i, tool in enumerate(tools):
        xs = [m + (i - (n_tool - 1) / 2) * width for m in range(n_mod)]
        ax.bar(xs, pivot[tool].fillna(0) * 100, width=width - 0.02, color=PALETTE[i % len(PALETTE)],
               label=TOOL_LABEL.get(tool, tool), edgecolor="white", linewidth=1)
        # direct label only on the MEAN group
        ax.text(xs[-1], pivot[tool].iloc[-1] * 100 + 1, f"{pivot[tool].iloc[-1]:.0%}",
                ha="center", va="bottom", fontsize=7, color=TEXT)
    ax.set_xticks(range(n_mod))
    ax.set_xticklabels([m.replace(".", ".\n", 1) for m in pivot.index], fontsize=8, color=TEXT)
    ax.set_ylim(0, 105)
    ax.set_ylabel(f"{title} (%)", color=TEXT2)
    ax.set_title(f"{title} by module", loc="left", color=TEXT, fontsize=11)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(TEXT2)
    ax.tick_params(colors=TEXT2, length=0)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=min(n_tool, 3), frameon=False,
              fontsize=8)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def build(cfg: Config) -> Path:
    csv_path = cfg.results_dir / "metrics.csv"
    df = pd.read_csv(csv_path)
    for c in ["line_coverage", "branch_coverage", "mutation_score", "pass_rate_raw", "cost_usd",
              "generation_seconds", "tests_final", "tests_raw"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    tools = _tools(df)
    out_dir = cfg.results_dir / "report"
    out_dir.mkdir(parents=True, exist_ok=True)

    md = ["# Kết quả thí nghiệm C1 – Sinh unit test bằng AI vs. Pynguin", ""]
    md.append(f"Số module: {df.module.nunique()} · số lần lặp: {df.rep.nunique()} · "
              f"công cụ: {', '.join(tools)}")
    md.append("")

    # ---- overall table
    agg = df.groupby("tool").agg(
        line=("line_coverage", "mean"), branch=("branch_coverage", "mean"),
        mutation=("mutation_score", "mean"), tests=("tests_final", "mean"),
        pass_raw=("pass_rate_raw", "mean"), time=("generation_seconds", "mean"),
        cost=("cost_usd", "mean")).reindex(tools)
    md += ["## 1. Tổng hợp (trung bình trên các module × lần lặp)", "",
           "| Công cụ | Line cov. | Branch cov. | Mutation score | #test (sau làm sạch) | "
           "Tỉ lệ test pass ban đầu | Thời gian sinh (s) | Chi phí LLM (USD) |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for tool, r in agg.iterrows():
        md.append(f"| {TOOL_LABEL.get(tool, tool)} | {r.line:.1%} | {r.branch:.1%} | {r.mutation:.1%} | "
                  f"{r.tests:.1f} | {r.pass_raw:.1%} | {r.time:.0f} | {r.cost:.3f} |")
    md.append("")

    # ---- per-module tables
    for metric, title in METRICS:
        piv = df.groupby(["module", "tool"])[metric].agg(["mean", "std"]).unstack("tool")
        md += [f"## {title} theo module", "",
               "| Module | " + " | ".join(TOOL_LABEL.get(t, t) for t in tools) + " |",
               "|---|" + "---:|" * len(tools)]
        for mod in piv.index:
            cells = []
            for t in tools:
                m = piv.loc[mod, ("mean", t)] if ("mean", t) in piv.columns else float("nan")
                s = piv.loc[mod, ("std", t)] if ("std", t) in piv.columns else float("nan")
                cells.append("–" if pd.isna(m) else f"{m:.1%}" + ("" if pd.isna(s) else f" ±{s:.1%}"))
            md.append(f"| `{mod}` | " + " | ".join(cells) + " |")
        md.append("")
        png = out_dir / f"{metric}.png"
        _bar_chart(df, metric, title, png)
        md += [f"![{title}]({png.name})", ""]

    # ---- statistical comparison: every LLM variant vs Pynguin
    if "pynguin" in tools:
        md += ["## So sánh thống kê với Pynguin", "",
               "Ghép cặp theo (module, lần lặp). Wilcoxon signed-rank (hai phía) và hiệu ứng "
               "Vargha–Delaney Â12 (> 0.5 nghĩa là biến thể LLM tốt hơn).", "",
               "| Biến thể | Chỉ số | Δ trung bình | p (Wilcoxon) | Â12 | Độ lớn |",
               "|---|---|---:|---:|---:|---|"]
        base = df[df.tool == "pynguin"].set_index(["module", "rep"])
        for tool in [t for t in tools if t != "pynguin"]:
            other = df[df.tool == tool].set_index(["module", "rep"])
            idx = base.index.intersection(other.index)
            for metric, title in METRICS:
                x = other.loc[idx, metric].fillna(0).tolist()
                y = base.loc[idx, metric].fillna(0).tolist()
                if not x:
                    continue
                a = _a12(x, y)
                delta = sum(x) / len(x) - sum(y) / len(y)
                md.append(f"| {TOOL_LABEL.get(tool, tool)} | {title} | {delta:+.1%} | "
                          f"{_wilcoxon(x, y)} | {a:.2f} | {_magnitude(a)} |")
        md.append("")

    md += ["## Ghi chú phương pháp", "",
           "- Mọi bộ test (của mọi công cụ) đi qua cùng một bước làm sạch: loại file không import "
           "được, loại test fail hoặc flaky (chạy lại 2 lần). Coverage và mutation score được đo "
           "trên bộ test đã làm sạch.",
           "- Coverage: coverage.py (`--branch`), chỉ tính file module đang kiểm thử.",
           "- Mutation score = killed / (killed + survived) theo mutmut; mutant timeout được tính là killed.",
           "- Các biến thể `llm_*` là các ảnh chụp liên tiếp của cùng một lần chạy LLM (nghiên cứu "
           "loại bỏ – ablation): chi phí/thời gian là luỹ kế đến giai đoạn đó.", ""]
    report = out_dir / "report.md"
    report.write_text("\n".join(md), encoding="utf-8")
    print(f"[report] {report}")
    return report
