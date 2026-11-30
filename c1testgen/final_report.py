"""Build the course report: figures + tables from results_v2, merged into a template.

    python -m c1testgen.final_report [config.yaml]

``docs/bao_cao.template.md`` holds the narrative; lines ``{{table:name}}`` and
``{{fig:name}}`` are replaced. Output: docs/bao_cao.md and docs/bao_cao.docx.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .config import ROOT, load_config  # noqa: E402
from .errors import LABELS  # noqa: E402
from .report import PALETTE  # noqa: E402

DOCS = ROOT / "docs"
FIG = DOCS / "figures"
NAMES = {"pynguin": "Pynguin", "llm_zero": "LLM zero-shot", "llm_repair": "LLM + sửa lỗi",
         "llm_cov": "LLM + coverage", "llm_mut": "LLM đầy đủ",
         "llm_code": "LLM (tin vào code)", "llm_spec": "LLM (tin vào tài liệu)"}
METRICS = {"line_coverage": "Line coverage", "branch_coverage": "Branch coverage",
           "mutation_score": "Mutation score"}
ORDER = ["pynguin", "llm_zero", "llm_repair", "llm_cov", "llm_mut"]


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" + "---:|" * (len(header) - 1)]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def pct(x) -> str:
    return "–" if pd.isna(x) else f"{x * 100:.1f}%"


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.png", dpi=160, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def bars(frame: pd.DataFrame, name: str, title: str, ylabel: str, stacked=False, horizontal=False,
         labels=True, size=(9, 4.4)) -> None:
    fig, ax = plt.subplots(figsize=size)
    frame.plot(kind="barh" if horizontal else "bar", stacked=stacked, ax=ax,
               color=(PALETTE * 3)[:len(frame.columns)], width=0.8, edgecolor="white")
    ax.set_title(title, loc="left", fontsize=11)
    (ax.set_xlabel if horizontal else ax.set_ylabel)(ylabel)
    ax.set_xlabel("") if not horizontal else ax.set_ylabel("")
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)
    if not horizontal:
        plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
    if labels and not stacked:
        for c in ax.containers:
            ax.bar_label(c, fmt="%.0f", fontsize=7, padding=1)
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3)
    save(fig, name)


def build_assets(cfg) -> tuple[dict, dict]:
    FIG.mkdir(parents=True, exist_ok=True)
    tables: dict[str, str] = {}
    res = cfg.results_dir
    m = pd.read_csv(res / "metrics.csv")
    for c in [*METRICS, "pass_rate_raw", "generation_seconds", "cost_usd", "tests_final",
              "llm_calls", "output_tokens"]:
        m[c] = pd.to_numeric(m[c], errors="coerce")
    tools = [t for t in ORDER if t in set(m.tool)]

    # ---- dataset
    rows = []
    for t in cfg.targets():
        loc = len(t.file.read_text(encoding="utf-8").splitlines())
        r = m[(m.module == t.module) & (m.tool == "pynguin")]
        rows.append([f"`{t.module}`", t.project.dist, loc, int(r.statements.iloc[0]),
                     int(r.branches.iloc[0]), int(pd.to_numeric(r.mutants).max())])
    tables["dataset"] = md_table(["Module", "Gói", "Dòng", "Câu lệnh", "Nhánh", "Mutant"], rows)

    # ---- coverage of data
    tables["runs"] = md_table(["Công cụ", "Số bộ test được đánh giá"],
                              [[NAMES[t], int((m.tool == t).sum())] for t in tools])

    # ---- overall
    agg = m.groupby("tool")[[*METRICS, "pass_rate_raw", "tests_final", "generation_seconds",
                             "llm_calls", "output_tokens", "cost_usd"]].mean().reindex(tools)
    tables["overall"] = md_table(
        ["Công cụ", "Line", "Branch", "Mutation", "Test pass ngay", "Số test", "Thời gian (s)"],
        [[NAMES[t], pct(r.line_coverage), pct(r.branch_coverage), pct(r.mutation_score),
          pct(r.pass_rate_raw), f"{r.tests_final:.1f}", f"{r.generation_seconds:.0f}"]
         for t, r in agg.iterrows()])
    bars(agg[list(METRICS)].rename(index=NAMES, columns=METRICS) * 100, "overall",
         "Chất lượng trung bình theo công cụ / giai đoạn", "%")
    tables["cost"] = md_table(
        ["Giai đoạn (luỹ kế)", "Lượt gọi", "Token đầu ra", "Giá niêm yết ước tính (USD/module)"],
        [[NAMES[t], f"{r.llm_calls:.1f}", f"{r.output_tokens:,.0f}", f"{r.cost_usd:.4f}"]
         for t, r in agg.iterrows() if t != "pynguin"])

    # ---- per module
    for metric, title in METRICS.items():
        piv = m[m.tool.isin(["pynguin", "llm_zero", "llm_mut"])].pivot_table(
            index="module", columns="tool", values=metric)
        piv = piv[[t for t in ["pynguin", "llm_zero", "llm_mut"] if t in piv]]
        tables[f"module_{metric}"] = md_table(
            ["Module", *[NAMES[t] for t in piv.columns]],
            [[f"`{i}`", *[pct(v) for v in r]] for i, r in piv.iterrows()])
        bars(piv.rename(columns=NAMES) * 100, f"module_{metric}", f"{title} theo module", "%",
             labels=False)

    # ---- stability across repetitions
    std = m.groupby(["tool", "module"])[list(METRICS)].std().groupby("tool").mean().reindex(tools)
    tables["stability"] = md_table(["Công cụ", *[f"Độ lệch chuẩn {v}" for v in METRICS.values()]],
                                   [[NAMES[t], *[pct(v) for v in r]] for t, r in std.iterrows()])

    # ---- statistics against Pynguin (paired by module, repetitions averaged)
    from scipy.stats import wilcoxon

    from .report import _a12
    mean = m.groupby(["module", "tool"])[list(METRICS)].mean()
    rows = []
    for t in [t for t in tools if t != "pynguin"]:
        for metric, title in METRICS.items():
            piv = mean[metric].unstack()[["pynguin", t]].dropna()
            d = piv[t] - piv.pynguin
            p = wilcoxon(piv[t], piv.pynguin).pvalue if (d != 0).sum() >= 5 else float("nan")
            rows.append([NAMES[t], title, f"{d.mean() * 100:+.1f}", len(piv),
                         "–" if pd.isna(p) else f"{p:.4f}", f"{_a12(list(piv[t]), list(piv.pynguin)):.2f}"])
    tables["stats"] = md_table(["Biến thể", "Chỉ số", "Chênh lệch (điểm %)", "Số module",
                                "p (Wilcoxon)", "Â12"], rows)

    # ---- traditional baseline difficulties
    p = m[m.tool == "pynguin"].groupby("module")[["generation_seconds", "line_coverage",
                                                  "mutation_score"]].mean()
    budget = int(cfg.pynguin.get("max_search_time", 300))
    tables["pynguin_time"] = md_table(
        ["Module", "Thời gian sinh (s)", f"So với ngân sách {budget}s", "Line", "Mutation"],
        [[f"`{i}`", f"{r.generation_seconds:.0f}", f"{r.generation_seconds / budget:.1f}×",
          pct(r.line_coverage), pct(r.mutation_score)] for i, r in p.iterrows()])
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.barh(p.index, p.generation_seconds, color=PALETTE[0])
    ax.axvline(budget, color=PALETTE[1], linestyle="--", label=f"ngân sách tìm kiếm {budget}s")
    ax.set_title("Pynguin: thời gian sinh test thực tế", loc="left", fontsize=11)
    ax.set_xlabel("giây")
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)
    save(fig, "pynguin_time")

    # ---- readability
    q = pd.read_csv(res / "quality.csv").groupby("tool").mean(numeric_only=True)
    q = q.reindex([t for t in ["pynguin", "llm_zero", "llm_mut"] if t in q.index])
    labels = {"numbered_name_share": ("Tên test dạng test_0, test_1", True),
              "generic_var_share": ("Biến tên vô nghĩa (var_0, x...)", True),
              "xfail_share": ("Test đánh dấu xfail", True),
              "no_oracle_share": ("Test không có assert", True),
              "asserts_per_test": ("Số kiểm tra / test", False),
              "lines_per_test": ("Số dòng / test", False),
              "longest_literal": ("Chuỗi literal dài nhất (ký tự, TB)", False)}
    tables["quality"] = md_table(
        ["Chỉ số", *[NAMES[t] for t in q.index]],
        [[lab, *[pct(v) if share else f"{v:.1f}" for v in q[key]]] for key, (lab, share) in labels.items()])
    shares = q[[k for k, (_, s) in labels.items() if s]].T * 100
    shares.index = [labels[k][0] for k in shares.index]
    bars(shares.rename(columns=NAMES), "quality", "Dấu hiệu test khó đọc / yếu", "%")

    # ---- error taxonomy of raw suites
    e = pd.read_csv(res / "errors_raw.csv")
    totals = e.drop_duplicates(["rep", "tool", "module"]).groupby("tool")[["tests", "passed"]].sum()
    tables["error_totals"] = md_table(
        ["Công cụ", "Số test sinh ra", "Pass ngay", "Fail ngay", "Tỉ lệ fail"],
        [[NAMES[t], int(r.tests), int(r.passed), int(r.tests - r.passed),
          pct((r.tests - r.passed) / r.tests)] for t, r in totals.iterrows()])
    cat = e[e.category != "none"].pivot_table(index="category", columns="tool", values="count",
                                              aggfunc="sum", fill_value=0)
    cat = cat.loc[cat.sum(axis=1).sort_values(ascending=False).index].rename(index=LABELS, columns=NAMES)
    tables["error_categories"] = md_table(["Loại lỗi", *cat.columns],
                                          [[i, *[int(v) for v in r]] for i, r in cat.iterrows()])
    bars(cat.iloc[::-1], "error_categories", "Loại lỗi trong bộ test thô", "số test lỗi", horizontal=True)
    by_mod = e[(e.tool == "llm_zero") & (e.category != "none")].pivot_table(
        index="module", columns="category", values="count", aggfunc="sum", fill_value=0)
    bars(by_mod.rename(columns=LABELS), "error_modules", "LLM zero-shot: lỗi theo module",
         "số test lỗi (cộng 3 lần lặp)", stacked=True)

    # ---- inside the feedback loops
    r = pd.read_csv(res / "repair.csv")
    r["iter"] = r["step"].str.extract(r"^r(\d+)$")[0]
    loop = r.dropna(subset=["iter"]).copy()
    loop["kind"] = loop.stage.str.replace(r"\d+$", "", regex=True).map(
        {"initial": "Sinh ban đầu", "coverage": "Vòng coverage", "mutation": "Vòng mutation"})
    g = loop.groupby(["kind", "iter"])[["passed", "failed", "collection_error"]].sum()
    tables["repair"] = md_table(
        ["Giai đoạn", "Lần chạy (0 = trước khi sửa)", "Test pass", "Test fail", "File không import được"],
        [[k, i, int(v.passed), int(v.failed), int(v.collection_error)] for (k, i), v in g.iterrows()])
    cats: Counter = Counter()
    for s in r.categories:
        cats.update(json.loads(s))
    tables["loop_categories"] = md_table(["Loại lỗi (mọi lần chạy trong vòng lặp)", "Số lần gặp"],
                                         [[LABELS[k], v] for k, v in cats.most_common()])

    # ---- seeded bugs
    b = pd.read_csv(res / "bugs.csv")
    order = [t for t in ["pynguin", "llm_code", "llm_spec"] if t in set(b.tool)]
    c = pd.crosstab(b.tool, b.outcome, normalize="index").reindex(order) * 100
    c = c.reindex(columns=["detected", "enshrined", "missed"], fill_value=0)
    n = b.groupby("tool").size()
    names = {"detected": "Phát hiện", "enshrined": "Hợp thức hoá", "missed": "Không chạm tới"}
    tables["bugs"] = md_table(["Công cụ / prompt", "Số lượt (bug × lần lặp)", *names.values()],
                              [[NAMES[t], int(n[t]), *[f"{v:.1f}%" for v in c.loc[t]]] for t in order])
    bars(c.rename(index=NAMES, columns=names), "bugs", "Số phận của bug được cài", "%", stacked=True,
         size=(7, 4))
    seeded = []
    for path in sorted((res / "bugs" / "sources").glob("*/bugs.json")):
        for x in json.loads(path.read_text(encoding="utf-8")):
            seeded.append([f"`{path.parent.name}.{x['function']}`", x["line"],
                           f"`{x['original'].strip()}`".replace("|", "\\|"),
                           f"`{x['buggy'].strip()}`".replace("|", "\\|")])
    tables["seeded"] = md_table(["Hàm", "Dòng", "Code gốc", "Code bị cài lỗi"], seeded)
    fa = pd.read_csv(res / "bugs_false_alarms.csv").groupby("tool")[["tests", "fail_on_correct_code"]].sum()
    tables["alarms"] = md_table(
        ["Công cụ / prompt", "Số test", "Fail trên code đúng", "Tỉ lệ"],
        [[NAMES[t], int(fa.tests[t]), int(fa.fail_on_correct_code[t]),
          pct(fa.fail_on_correct_code[t] / fa.tests[t])] for t in order])
    ctl = pd.read_csv(res / "control.csv").groupby("tool").ok.agg(["sum", "count"]).reindex(tools)
    tables["control"] = md_table(["Công cụ", "Bộ test qua đối chứng", "Tổng"],
                                 [[NAMES[t], int(r["sum"]), int(r["count"])] for t, r in ctl.iterrows()])
    return tables, {}


def to_docx(markdown: str, path) -> None:
    """Small converter for the subset of Markdown used by the template."""
    from docx import Document
    from docx.shared import Inches, Pt

    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    def inline(par, text):
        for part in re.split(r"(\*\*.+?\*\*|`.+?`)", text):
            if part.startswith("**"):
                par.add_run(part[2:-2]).bold = True
            elif part.startswith("`"):
                par.add_run(part[1:-1]).font.name = "Consolas"
            elif part:
                par.add_run(part)

    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            run = doc.add_paragraph().add_run("\n".join(block))
            run.font.name, run.font.size = "Consolas", Pt(9)
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", lines[i])[1:-1]]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            table = doc.add_table(rows=len(rows), cols=len(rows[0]))
            table.style = "Light Grid Accent 1"
            for r, row in enumerate(rows):
                for c, value in enumerate(row):
                    par = table.cell(r, c).paragraphs[0]
                    inline(par, value)
                    for run in par.runs:
                        run.font.size = Pt(8.5)
            continue
        elif m := re.match(r"(#{1,4}) (.*)", line):
            doc.add_heading(m[2], level=len(m[1]) - 1)
        elif m := re.match(r"!\[(.*)\]\((.*)\)", line):
            doc.add_picture(str(DOCS / m[2]), width=Inches(6.2))
            doc.add_paragraph(m[1], style="Caption")
        elif m := re.match(r"(-|\d+\.) (.*)", line):
            inline(doc.add_paragraph(style="List Bullet" if m[1] == "-" else "List Number"), m[2])
        elif line.strip():
            inline(doc.add_paragraph(), line)
        i += 1
    doc.save(path)


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    cfg = load_config(argv[0] if argv else ROOT / "config_v2.yaml")
    tables, _ = build_assets(cfg)
    template = DOCS / "bao_cao.template.md"
    if not template.exists():
        print("\n\n".join(f"== {k}\n{v}" for k, v in tables.items()))
        return
    text = template.read_text(encoding="utf-8")
    text = re.sub(r"\{\{table:(\w+)\}\}", lambda m: tables[m[1]], text)
    text = re.sub(r"\{\{fig:(\w+)(?:\|([^}]*))?\}\}", lambda m: f"![{m[2] or m[1]}](figures/{m[1]}.png)", text)
    (DOCS / "bao_cao.md").write_text(text, encoding="utf-8", newline="\n")
    to_docx(text, DOCS / "bao_cao.docx")
    print("[final_report] docs/bao_cao.md, docs/bao_cao.docx")


if __name__ == "__main__":
    main()
