"""Vẽ hai hình minh họa cho slide: pipeline LLM và sơ đồ khó khăn -> giải pháp -> insight.

    python docs/slides/make_figures.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

OUT = Path(__file__).parent / "figures"
BLUE, ORANGE, GREEN, GREY = "#257de0", "#f47230", "#00b894", "#5f6b7a"


def box(ax, x, y, w, h, text, color, size=12, fill=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=color if fill else "white", ec=color, lw=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            color="white" if fill else "#1f2933", linespacing=1.4)


def arrow(ax, x1, y1, x2, y2, color=GREY):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2))


def pipeline():
    fig, ax = plt.subplots(figsize=(11, 3.4))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    stages = ["Sinh ban đầu\n(zero-shot)", "+ Sửa lỗi", "+ Coverage", "Đầy đủ\n(+ mutation)"]
    feedback = ["", "traceback của\ntest fail", "dòng/nhánh\nchưa phủ", "mutant\ncòn sống"]
    x = 0.2
    for i, (s, f) in enumerate(zip(stages, feedback)):
        box(ax, x, 1.0, 2.2, 1.3, s, BLUE if i == 0 else ORANGE if i == 1 else GREEN if i == 2 else "#6a4ce2")
        if i:
            arrow(ax, x - 0.55, 1.65, x - 0.02, 1.65)
            ax.text(x - 0.3, 0.55, f, ha="center", va="center", fontsize=10, color=GREY)
        x += 2.7
    fig.savefig(OUT / "pipeline.png", dpi=160, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def story():
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    heads = [(1.65, "Khó khăn"), (5.5, "Cách xử lý"), (9.35, "Kết quả")]
    for x, t in heads:
        ax.text(x, 4.95, t, ha="center", fontsize=13, weight="bold", color=GREY)
    rows = [
        ("Pynguin: coverage cao,\nmutation chỉ 56,9%", "LLM đọc hiểu hàm,\nassert giá trị cụ thể", "Mutation 90,8%", BLUE),
        ("Test LLM sinh ra có lỗi,\n2 file mất vì lỗi cú pháp", "Chạy pytest, đưa lỗi\nlại cho model sửa", "100% test pass", ORANGE),
        ("Test \"hợp thức hóa\" bug:\n88,3% bug bị khóa chặt", "Prompt: tin vào tài liệu,\nkhông tin vào code", "Phát hiện bug 91,7%", GREEN),
    ]
    y = 3.4
    for a, b, c, col in rows:
        box(ax, 0.2, y, 2.9, 1.2, a, col, size=11)
        arrow(ax, 3.2, y + 0.6, 3.95, y + 0.6)
        box(ax, 4.05, y, 2.9, 1.2, b, col, size=11, fill=False)
        arrow(ax, 7.05, y + 0.6, 7.8, y + 0.6)
        box(ax, 7.9, y, 2.9, 1.2, c, col, size=11)
        y -= 1.5
    fig.savefig(OUT / "story.png", dpi=160, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def problem_icons():
    """Ba hình minh họa cho slide 'Tác vụ': lỗi hồi quy, không có test, viết test tay tốn thời gian."""
    import math

    from matplotlib.patches import Circle, FancyArrow, Rectangle

    grey, light, red, gold, green = "#8A8F98", "#F3F3F3", "#C00000", "#E5A00D", "#00a07a"
    mono = "DejaVu Sans Mono"

    def canvas():
        fig = plt.figure(figsize=(3.7, 2.2))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 3.7)
        ax.set_ylim(0, 2.2)
        ax.axis("off")
        return fig, ax

    def save(fig, name):
        fig.savefig(OUT / name, dpi=220, transparent=True)
        plt.close(fig)

    def rbox(ax, x, y, w, h, fc, ec, lw=2, r=0.08):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))

    def link(ax, x, y1, y2, color):
        ax.add_patch(FancyArrow(x, y1, 0, y2 - y1, width=0.03, head_width=0.13, head_length=0.1,
                                length_includes_head=True, fc=color, ec="none"))

    # 1. Lỗi hồi quy: sửa f() thì g() đang chạy tốt bị hỏng theo
    fig, ax = canvas()
    ax.text(0.8, 2.05, "Trước", ha="center", va="center", fontsize=12, weight="bold", color=grey)
    ax.text(2.9, 2.05, "Sau khi sửa f()", ha="center", va="center", fontsize=12, weight="bold", color=grey)
    for x, ff, fe, ft, gf, ge, gt, fmark, gmark in [
        (0.15, "#E6F6EF", green, "#1F2933", "#E6F6EF", green, "#1F2933", "✓", "✓"),
        (2.25, "#FFF4D6", gold, "#1F2933", red, red, "white", "✎", "✗")]:
        rbox(ax, x, 1.2, 1.3, 0.6, ff, fe)
        ax.text(x + 0.65, 1.5, f"f()  {fmark}", ha="center", va="center", fontsize=15, weight="bold",
                color=ft, family=mono)
        rbox(ax, x, 0.25, 1.3, 0.6, gf, ge)
        ax.text(x + 0.65, 0.55, f"g()  {gmark}", ha="center", va="center", fontsize=15, weight="bold",
                color=gt, family=mono)
        link(ax, x + 0.65, 1.2, 0.88, grey)
    ax.add_patch(FancyArrow(1.62, 1.5, 0.5, 0, width=0.12, head_width=0.3, head_length=0.18,
                            length_includes_head=True, fc=gold, ec="none"))
    save(fig, "problem_regression.png")

    # 2. Không có test: có thay đổi code nhưng báo cáo test trống
    fig, ax = canvas()
    rbox(ax, 0.1, 0.3, 2.0, 1.65, light, grey, r=0.1)
    ax.add_patch(Rectangle((0.12, 1.65), 1.96, 0.28, fc=grey, ec="none"))
    ax.text(0.22, 1.79, "git diff", ha="left", va="center", fontsize=10, color="white", family=mono)
    ax.add_patch(Rectangle((0.12, 1.02), 1.96, 0.4, fc="#FBD5D5", ec="none"))
    ax.add_patch(Rectangle((0.12, 0.5), 1.96, 0.4, fc="#CFEFE0", ec="none"))
    ax.text(0.2, 1.22, "- if x > 0:", ha="left", va="center", fontsize=11.5, color=red, family=mono)
    ax.text(0.2, 0.7, "+ if x >= 0:", ha="left", va="center", fontsize=11.5, color="#007a5a", family=mono)
    ax.add_patch(FancyArrow(2.2, 1.1, 0.28, 0, width=0.1, head_width=0.26, head_length=0.15,
                            length_includes_head=True, fc=gold, ec="none"))
    rbox(ax, 2.6, 0.3, 1.0, 1.65, "white", grey, r=0.1)
    ax.text(3.1, 1.75, "Test", ha="center", va="center", fontsize=12, weight="bold", color=grey)
    ax.text(3.1, 1.1, "0", ha="center", va="center", fontsize=40, weight="bold", color=red)
    ax.add_patch(Circle((3.4, 0.4), 0.27, fc=gold, ec="white", lw=2))
    ax.text(3.4, 0.39, "?", ha="center", va="center", fontsize=18, weight="bold", color="white")
    save(fig, "problem_no_test.png")

    # 3. Viết test tay tốn thời gian: module lớn cần rất nhiều test
    fig, ax = canvas()
    rbox(ax, 0.1, 0.3, 1.35, 1.6, light, grey, r=0.1)
    ax.text(0.775, 1.72, "itertoolz", ha="center", va="center", fontsize=10.5, weight="bold", color=grey, family=mono)
    for i, t in enumerate(["1058 dòng", "363 câu lệnh", "180 nhánh"]):
        ax.text(0.775, 1.32 - i * 0.38, t, ha="center", va="center", fontsize=11.5, color="#1F2933")
    ax.add_patch(FancyArrow(1.52, 1.1, 0.3, 0, width=0.1, head_width=0.26, head_length=0.15,
                            length_includes_head=True, fc=gold, ec="none"))
    for i in range(9):
        y = 1.95 - i * 0.2
        ax.add_patch(Rectangle((1.95, y - 0.07), 0.14, 0.14, fc="white", ec=grey, lw=1.5))
        ax.add_patch(FancyBboxPatch((2.15, y - 0.04), 0.7 - (0.15 if i % 3 == 1 else 0), 0.08,
                                    boxstyle="round,pad=0,rounding_size=0.04", fc="#C7CBD1", ec="none"))
    ax.text(2.4, 0.07, "…", ha="center", va="center", fontsize=14, color=grey)
    cx, cy = 3.25, 1.2
    ax.add_patch(Circle((cx, cy), 0.36, fc="white", ec=grey, lw=3.5))
    for k in range(4):
        a = math.radians(k * 90)
        ax.plot([cx + 0.27 * math.sin(a), cx + 0.32 * math.sin(a)], [cy + 0.27 * math.cos(a), cy + 0.32 * math.cos(a)],
                color=grey, lw=2)
    ax.plot([cx, cx], [cy, cy + 0.24], color=red, lw=3, solid_capstyle="round")
    ax.plot([cx, cx + 0.17], [cy, cy - 0.1], color=red, lw=3, solid_capstyle="round")
    save(fig, "problem_time.png")


# ----------------------------------------------------------------------------
# Hình minh họa khái niệm cho các slide 6, 8, 9, 18
GREY2, LIGHT, RED2, GOLD2, GREEN2, INK = "#8A8F98", "#F3F3F3", "#C00000", "#E5A00D", "#00a07a", "#1F2933"
MONO = "DejaVu Sans Mono"


def _canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def _save(fig, name):
    fig.savefig(OUT / name, dpi=220, transparent=True)
    plt.close(fig)


def _rbox(ax, x, y, w, h, fc, ec, lw=2, r=0.08):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))


def _arrow(ax, x, y, dx, dy=0.0, color=GOLD2, w=0.09):
    from matplotlib.patches import FancyArrow
    ax.add_patch(FancyArrow(x, y, dx, dy, width=w, head_width=w * 2.6, head_length=w * 1.7,
                            length_includes_head=True, fc=color, ec="none"))


def _window(ax, x, y, w, h, title):
    from matplotlib.patches import Rectangle
    _rbox(ax, x, y, w, h, LIGHT, GREY2, r=0.1)
    ax.add_patch(Rectangle((x + 0.02, y + h - 0.3), w - 0.04, 0.28, fc=GREY2, ec="none"))
    ax.text(x + 0.12, y + h - 0.16, title, ha="left", va="center", fontsize=9.5, color="white", family=MONO)


def difficulty_icons():
    """Slide 6: ba khó khăn của sinh test tự động."""
    import math

    from matplotlib.patches import Circle, Rectangle

    # a. Coverage cao nhưng bug vẫn lọt qua
    fig, ax = _canvas(3.7, 2.2)
    _window(ax, 0.1, 0.25, 2.35, 1.9, "module.py")
    for i in range(5):
        y = 1.55 - i * 0.28
        bad = i == 2
        ax.add_patch(Rectangle((0.12, y - 0.12), 2.31, 0.24, fc="#FBD5D5" if bad else "#CFEFE0", ec="none"))
        ax.text(0.2, y, "✓", ha="left", va="center", fontsize=9, color=GREEN2, weight="bold")
        ax.add_patch(FancyBboxPatch((0.5, y - 0.04), 1.5 - (0.35 if i % 2 else 0), 0.08,
                                    boxstyle="round,pad=0,rounding_size=0.04", fc=RED2 if bad else "#9AA3AE", ec="none"))
    _rbox(ax, 2.65, 1.25, 0.95, 0.5, GREEN2, GREEN2)
    ax.text(3.125, 1.5, "PASS ✓", ha="center", va="center", fontsize=11.5, weight="bold", color="white")
    _rbox(ax, 2.65, 0.55, 0.95, 0.5, RED2, RED2)
    ax.text(3.125, 0.8, "BUG", ha="center", va="center", fontsize=12, weight="bold", color="white")
    _save(fig, "difficulty_coverage_bug.png")

    # b. Test khó đọc
    fig, ax = _canvas(3.7, 2.2)
    _window(ax, 0.1, 0.25, 3.5, 1.9, "test_module.py")
    lines = ["def test_0():", '    var_0 = "\\\\uK]!p^"', "    var_1 = f(var_0)", '    assert var_1 == "s"']
    for i, t in enumerate(lines):
        y = 1.55 - i * 0.33
        ax.text(0.25, y, t, ha="left", va="center", fontsize=11, color=INK, family=MONO)
        if i < 3:
            ax.add_patch(Circle((3.35, y), 0.12, fc=GOLD2, ec="none"))
            ax.text(3.35, y - 0.01, "?", ha="center", va="center", fontsize=10, weight="bold", color="white")
    _save(fig, "difficulty_readability.png")

    # c. Chậm và không ổn định
    fig, ax = _canvas(3.7, 2.2)
    cx, cy, r = 0.95, 1.4, 0.62
    ax.add_patch(Circle((cx, cy), r, fc="white", ec=GREY2, lw=4))
    ax.add_patch(Rectangle((cx - 0.08, cy + r), 0.16, 0.14, fc=GREY2, ec="none"))
    for k in range(12):
        a = math.radians(k * 30)
        r1 = 0.46 if k % 3 == 0 else 0.51
        ax.plot([cx + r1 * math.sin(a), cx + 0.57 * math.sin(a)], [cy + r1 * math.cos(a), cy + 0.57 * math.cos(a)],
                color=GREY2, lw=1.5)
    ax.plot([cx, cx + 0.05], [cy, cy + 0.38], color=RED2, lw=3.5, solid_capstyle="round")
    ax.plot([cx, cx + 0.25], [cy, cy - 0.12], color=RED2, lw=3.5, solid_capstyle="round")
    ax.text(cx, 0.35, "370 s", ha="center", va="center", fontsize=17, weight="bold", color=RED2)
    ax.text(2.85, 2.0, "3 lần chạy", ha="center", va="center", fontsize=11.5, weight="bold", color=GREY2)
    for x, hgt in [(2.15, 0.8), (2.7, 1.15), (3.25, 0.95)]:
        ax.add_patch(Rectangle((x, 0.55), 0.4, hgt, fc=RED2, ec="none"))
    ax.plot([2.05, 3.75], [0.55, 0.55], color=GREY2, lw=2)
    for x, t in [(2.35, "1"), (2.9, "2"), (3.45, "3")]:
        ax.text(x, 0.35, t, ha="center", va="center", fontsize=11, color=GREY2)
    _save(fig, "difficulty_slow_unstable.png")


def method_icons():
    """Slide 8: cách hoạt động của Pynguin và LLM."""
    from matplotlib.patches import FancyArrowPatch

    def flow(name, labels, mid_style):
        fig, ax = _canvas(5.6, 1.8)
        xs = [0.1, 2.05, 4.1]
        ws = [1.4, 1.5, 1.4]
        for i, (x, w, t) in enumerate(zip(xs, ws, labels)):
            if i == 1:
                fc, ec, tc = (RED2, RED2, "white") if mid_style == "llm" else ("#FFF4D6", GOLD2, INK)
            elif i == 2:
                fc, ec, tc = "#E6F6EF", GREEN2, INK
            else:
                fc, ec, tc = LIGHT, GREY2, INK
            _rbox(ax, x, 0.35, w, 0.85, fc, ec)
            ax.text(x + w / 2, 0.775, t, ha="center", va="center", fontsize=12, weight="bold", color=tc,
                    linespacing=1.25)
        _arrow(ax, 1.55, 0.775, 0.42, w=0.07)
        _arrow(ax, 3.58, 0.775, 0.42, w=0.07)
        if mid_style == "search":
            ax.add_patch(FancyArrowPatch((3.35, 1.25), (2.2, 1.25), connectionstyle="arc3,rad=0.55",
                                         arrowstyle="-|>", mutation_scale=16, color=GOLD2, lw=2.5))
        _save(fig, name)

    flow("method_pynguin.png", ["Chuỗi lời gọi\nngẫu nhiên", "Lai ghép,\nđột biến", "Test"], "search")
    flow("method_llm.png", ["Mã nguồn", "LLM đọc hiểu\nhàm", "Test"], "llm")


def metric_icons():
    """Slide 9: ba chỉ số đánh giá."""
    from matplotlib.patches import Circle, Polygon, Rectangle

    # line coverage
    fig, ax = _canvas(2.4, 1.25)
    for i in range(5):
        y = 1.1 - i * 0.22
        hit = i != 3
        ax.add_patch(Rectangle((0.1, y - 0.08), 2.2, 0.16, fc="#CFEFE0" if hit else "#E1E3E6", ec="none"))
        ax.add_patch(FancyBboxPatch((0.2, y - 0.03), 1.3 - (0.3 if i % 2 else 0), 0.06,
                                    boxstyle="round,pad=0,rounding_size=0.03", fc="#9AA3AE", ec="none"))
        ax.text(2.1, y, "✓" if hit else "✗", ha="center", va="center", fontsize=9,
                color=GREEN2 if hit else RED2, weight="bold")
    _save(fig, "metric_line.png")

    # branch coverage
    fig, ax = _canvas(2.4, 1.25)
    ax.add_patch(Polygon([[0.15, 0.625], [0.65, 1.05], [1.15, 0.625], [0.65, 0.2]], fc="white", ec=GREY2, lw=2.5))
    ax.text(0.65, 0.625, "if", ha="center", va="center", fontsize=12, weight="bold", color=INK, family=MONO)
    for y, fc, ec, t in [(0.95, "#CFEFE0", GREEN2, "✓"), (0.3, "#E1E3E6", GREY2, "✗")]:
        ax.plot([1.15, 1.45], [0.625, y], color=GREY2, lw=2)
        _rbox(ax, 1.45, y - 0.18, 0.85, 0.36, fc, ec, lw=2, r=0.06)
        ax.text(1.875, y, t, ha="center", va="center", fontsize=11, weight="bold", color=GREEN2 if t == "✓" else RED2)
    _save(fig, "metric_branch.png")

    # mutation score
    fig, ax = _canvas(2.4, 1.25)
    _rbox(ax, 0.03, 0.4, 0.78, 0.45, LIGHT, GREY2, r=0.06)
    ax.text(0.42, 0.625, "a == b", ha="center", va="center", fontsize=10.5, color=INK, family=MONO)
    _arrow(ax, 0.84, 0.625, 0.14, w=0.045)
    _rbox(ax, 1.0, 0.4, 0.78, 0.45, "#FBD5D5", RED2, r=0.06)
    ax.text(1.39, 0.625, "a != b", ha="center", va="center", fontsize=10.5, color=RED2, family=MONO)
    _arrow(ax, 1.81, 0.625, 0.14, w=0.045)
    ax.add_patch(Circle((2.18, 0.625), 0.2, fc=GREEN2, ec="none"))
    ax.text(2.18, 0.61, "✓", ha="center", va="center", fontsize=13, weight="bold", color="white")
    ax.text(1.39, 1.1, "mutant", ha="center", va="center", fontsize=10, color=GREY2)
    ax.text(1.5, 0.12, "test fail → bị phát hiện", ha="center", va="center", fontsize=9, color=GREY2)
    _save(fig, "metric_mutation.png")


def oracle_icon():
    """Slide 18: test khóa chặt hành vi sai của code có bug."""
    fig, ax = _canvas(3.4, 3.1)
    _rbox(ax, 0.1, 2.15, 3.2, 0.8, "#FBD5D5", RED2)
    ax.text(0.25, 2.55, "return a or b", ha="left", va="center", fontsize=13, color=RED2, family=MONO, weight="bold")
    _rbox(ax, 2.35, 2.35, 0.8, 0.4, RED2, RED2, r=0.06)
    ax.text(2.75, 2.55, "bug", ha="center", va="center", fontsize=12, weight="bold", color="white")
    _arrow(ax, 1.7, 2.1, 0, -0.5, w=0.07)
    ax.text(2.0, 1.85, "model sinh test", ha="left", va="center", fontsize=11, color=GREY2)
    _rbox(ax, 0.1, 0.85, 3.2, 0.7, "#E6F6EF", GREEN2)
    ax.text(0.25, 1.2, "assert f(x) is True", ha="left", va="center", fontsize=12.5, color=INK, family=MONO)
    ax.text(3.05, 1.2, "✓", ha="center", va="center", fontsize=18, weight="bold", color=GREEN2)
    ax.text(1.7, 0.4, "Test pass, bug bị khóa chặt", ha="center", va="center", fontsize=12, weight="bold", color=RED2)
    _save(fig, "oracle_validates_bug.png")


if __name__ == "__main__":
    pipeline()
    story()
    problem_icons()
    difficulty_icons()
    method_icons()
    metric_icons()
    oracle_icon()
