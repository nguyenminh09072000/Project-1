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


def pynguin_algorithm():
    """Slide 10: thuật toán tìm kiếm tiến hóa của Pynguin (DynaMOSA)."""
    from matplotlib.patches import FancyArrowPatch

    fig, ax = _canvas(12.1, 4.1)
    ax.text(6.05, 3.85, "Tìm kiếm tiến hóa (DynaMOSA)", ha="center", va="center", fontsize=16, weight="bold",
            color=GREY2)
    y0, h = 2.5, 1.05

    def box(x, w, text, fc, ec, tc=INK):
        _rbox(ax, x, y0, w, h, fc, ec, lw=2.5, r=0.1)
        ax.text(x + w / 2, y0 + h / 2, text, ha="center", va="center", fontsize=12.5, weight="bold", color=tc,
                linespacing=1.3)

    box(0.1, 1.3, "Mã nguồn\nmodule", LIGHT, GREY2)
    xs = [1.75, 3.95, 6.15, 8.35]
    texts = ["① Tạo ngẫu nhiên\ncác test", "② Chạy test,\nđo nhánh đã phủ", "③ Chọn test phủ\nnhánh mới",
             "④ Lai ghép,\nđột biến"]
    for i, (x, t) in enumerate(zip(xs, texts)):
        box(x, 1.85, t, "#FFF4D6" if i == 3 else "white", GOLD2 if i == 3 else GREY2)
    box(10.6, 1.4, "Bộ test", "#E6F6EF", GREEN2)
    _arrow(ax, 1.43, y0 + h / 2, 0.28, w=0.05)
    for x in (3.63, 5.83, 8.03):
        _arrow(ax, x, y0 + h / 2, 0.28, w=0.05)
    _arrow(ax, 10.23, y0 + h / 2, 0.33, w=0.05)
    ax.text(10.4, y0 + h + 0.22, "hết 300 s", ha="center", va="center", fontsize=11, color=GREY2)
    ax.add_patch(FancyArrowPatch((9.27, y0 - 0.05), (4.87, y0 - 0.05), connectionstyle="arc3,rad=-0.16",
                                 arrowstyle="-|>", mutation_scale=18, color=GOLD2, lw=3))
    ax.text(7.07, 1.92, "lặp lại", ha="center", va="center", fontsize=12, weight="bold", color=GOLD2)

    # ví dụ bước ④
    ax.text(0.1, 1.55, "Ví dụ bước ④: mỗi test là một chuỗi lời gọi hàm", ha="left", va="center", fontsize=13,
            weight="bold", color=GREY2)

    def code(x, w, label, lines, fc=LIGHT, ec=GREY2):
        _rbox(ax, x, 0.1, w, 1.05, fc, ec, lw=2, r=0.08)
        ax.text(x + 0.12, 0.98, label, ha="left", va="center", fontsize=10, color=GREY2)
        ax.text(x + 0.12, 0.5, "\n".join(lines), ha="left", va="center", fontsize=12.5, color=INK, family=MONO,
                linespacing=1.5)

    code(0.1, 2.1, "test cha A", ['x = f("a")', "g(x)"])
    ax.text(2.45, 0.62, "+", ha="center", va="center", fontsize=22, weight="bold", color=GREY2)
    code(2.75, 2.1, "test cha B", ['y = f("")', "h(y)"])
    _arrow(ax, 5.0, 0.62, 0.6, w=0.05)
    ax.text(5.3, 0.95, "lai ghép", ha="center", va="center", fontsize=11, color=GOLD2, weight="bold")
    code(6.1, 2.1, "test con", ['x = f("a")', "h(x)"], "#FFF4D6", GOLD2)
    _arrow(ax, 8.35, 0.62, 0.6, w=0.05)
    ax.text(8.65, 0.95, "đột biến", ha="center", va="center", fontsize=11, color=GOLD2, weight="bold")
    code(9.45, 2.1, "test mới", ['x = f("")', "h(x)"], "#E6F6EF", GREEN2)
    _save(fig, "method_pynguin.png")


def llm_method():
    """Slide 11: LLM đọc mã nguồn và viết test như người viết."""
    from matplotlib.patches import Circle

    fig, ax = _canvas(12.1, 3.6)
    ax.text(2.15, 3.3, "Mã nguồn kèm mô tả", ha="center", va="center", fontsize=16, weight="bold", color=GREY2)
    _rbox(ax, 0.1, 0.5, 4.1, 2.45, LIGHT, GREY2, lw=2.5, r=0.1)
    ax.text(0.3, 1.72, 'def is_even(n):\n    """Return True if n is even."""\n    return n % 2 == 0', ha="left",
            va="center", fontsize=11.5, color=INK, family=MONO, linespacing=1.8)
    _arrow(ax, 4.3, 1.72, 0.55, w=0.08)
    ax.add_patch(Circle((5.95, 1.72), 0.85, fc=RED2, ec="none"))
    ax.text(5.95, 1.82, "LLM", ha="center", va="center", fontsize=24, weight="bold", color="white")
    ax.text(5.95, 1.35, "đọc hiểu", ha="center", va="center", fontsize=13, color="white")
    ax.text(5.95, 0.4, "hiểu ý nghĩa của hàm", ha="center", va="center", fontsize=13, weight="bold", color=RED2)
    _arrow(ax, 6.95, 1.72, 0.55, w=0.08)
    ax.text(9.75, 3.3, "Test như người viết", ha="center", va="center", fontsize=16, weight="bold", color=GREEN2)
    _rbox(ax, 7.6, 0.5, 4.4, 2.45, "#E6F6EF", GREEN2, lw=2.5, r=0.1)
    ax.text(7.8, 1.72, "def test_is_even_zero():\n    assert is_even(0) is True\n\n"
            "def test_is_even_negative_odd():\n    assert is_even(-3) is False",
            ha="left", va="center", fontsize=12, color=INK, family=MONO, linespacing=1.6)
    _save(fig, "method_llm.png")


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


# ----------------------------------------------------------------------------
# Hình minh họa cho slide "Tại sao phải có unit test" và "Tại sao viết unit test bằng tay khó khăn"
GREEN_TINT, RED_TINT = "#E6F6EF", "#FBD5D5"


def project_without_tests():
    """Sửa logic một hàm có thể làm hàm khác gọi đến nó cho kết quả sai."""
    from matplotlib.patches import Rectangle

    fig, ax = _canvas(12.1, 3.8)

    # hàm bị sửa
    _rbox(ax, 0.1, 0.7, 5.0, 2.2, LIGHT, GOLD2, lw=3, r=0.1)
    ax.text(2.6, 3.35, "Hàm bị sửa", ha="center", va="center", fontsize=17, weight="bold", color=GOLD2)
    ax.text(0.35, 2.4, "def get_price(item):", ha="left", va="center", fontsize=15, color=INK, family=MONO)
    ax.add_patch(Rectangle((0.13, 1.55), 4.94, 0.5, fc=RED_TINT, ec="none"))
    ax.add_patch(Rectangle((0.13, 0.95), 4.94, 0.5, fc="#CFEFE0", ec="none"))
    ax.text(0.35, 1.8, "-   return item.price", ha="left", va="center", fontsize=15, color=RED2, family=MONO)
    ax.text(0.35, 1.2, "+   return item.price * 1.1", ha="left", va="center", fontsize=15, color="#007a5a",
            family=MONO)

    # hàm gọi đến hàm bị sửa
    _arrow(ax, 5.2, 1.8, 0.55, w=0.08)
    _rbox(ax, 5.85, 0.7, 3.9, 2.2, "white", GREY2, lw=3, r=0.1)
    ax.text(7.8, 3.35, "Hàm gọi đến nó", ha="center", va="center", fontsize=17, weight="bold", color=GREY2)
    ax.text(6.05, 1.8, "def total(cart):\n    return sum(get_price(i)\n               for i in cart)",
            ha="left", va="center", fontsize=14, color=INK, family=MONO, linespacing=1.7)

    # kết quả sai
    _arrow(ax, 9.85, 1.8, 0.5, w=0.08)
    _rbox(ax, 10.45, 0.95, 1.6, 1.7, RED2, RED2, r=0.1)
    ax.text(11.25, 1.8, "✗ Sai\n110 thay\nvì 100", ha="center", va="center", fontsize=15, weight="bold",
            color="white", linespacing=1.4)
    _save(fig, "project_without_tests.png")


def unit_test_definition():
    """Unit test là gì: một đoạn code nhỏ gọi hàm và so kết quả với kỳ vọng."""
    fig, ax = _canvas(12.1, 3.6)
    _rbox(ax, 0.1, 0.9, 4.0, 1.7, LIGHT, GREY2, lw=2.5, r=0.1)
    ax.text(2.1, 3.1, "Hàm cần kiểm tra", ha="center", va="center", fontsize=16, weight="bold", color=GREY2)
    ax.text(0.35, 1.75, "def is_adult(age):\n    return age >= 18", ha="left", va="center", fontsize=15,
            color=INK, family=MONO, linespacing=1.6)
    _rbox(ax, 4.9, 0.9, 4.2, 1.7, "#FFF4D6", GOLD2, lw=2.5, r=0.1)
    ax.text(7.0, 3.1, "Unit test", ha="center", va="center", fontsize=16, weight="bold", color=GOLD2)
    ax.text(5.1, 1.75, "def test_is_adult():\n    assert is_adult(18) is True", ha="left", va="center",
            fontsize=13.5, color=INK, family=MONO, linespacing=1.6)
    _arrow(ax, 4.85, 1.75, -0.7, w=0.07)
    ax.text(4.5, 1.4, "gọi hàm", ha="center", va="center", fontsize=12, color=GREY2)
    _arrow(ax, 9.2, 1.65, 0.65, w=0.07)
    _rbox(ax, 9.95, 1.9, 2.05, 1.0, GREEN2, GREEN2, r=0.1)
    ax.text(10.975, 2.4, "✓ PASS\nđúng kỳ vọng", ha="center", va="center", fontsize=14, weight="bold",
            color="white", linespacing=1.3)
    _rbox(ax, 9.95, 0.4, 2.05, 1.0, RED2, RED2, r=0.1)
    ax.text(10.975, 0.9, "✗ FAIL\nlệch kỳ vọng", ha="center", va="center", fontsize=14, weight="bold",
            color="white", linespacing=1.3)
    ax.text(10.975, 1.65, "hoặc", ha="center", va="center", fontsize=13, color=GREY2)
    _save(fig, "unit_test_definition.png")


def manual_difficulty_icons():
    """Ba hình cho slide 'Tại sao viết unit test bằng tay khó khăn'."""
    from matplotlib.patches import Rectangle

    # 1. Nhiều nhánh -> mỗi nhánh cần ít nhất một test
    fig, ax = _canvas(3.7, 2.2)
    ax.text(0.1, 2.0, "toolz.itertoolz: 180 nhánh", ha="left", va="center", fontsize=11, weight="bold", color=GREY2)

    def node(x, y):
        from matplotlib.patches import Polygon
        ax.add_patch(Polygon([[x - 0.3, y], [x, y + 0.2], [x + 0.3, y], [x, y - 0.2]], fc="white", ec=GREY2, lw=2))

    for (x1, y1), (x2, y2) in [((1.85, 1.6), (0.9, 1.05)), ((1.85, 1.6), (2.8, 1.05)),
                               ((0.9, 1.05), (0.45, 0.54)), ((0.9, 1.05), (1.35, 0.54)),
                               ((2.8, 1.05), (2.35, 0.54)), ((2.8, 1.05), (3.25, 0.54))]:
        ax.plot([x1, x2], [y1 - 0.2, y2 + 0.2 if y2 > 0.6 else y2], color=GREY2, lw=2, zorder=1)
    node(1.85, 1.6)
    node(0.9, 1.05)
    node(2.8, 1.05)
    for x in (0.45, 1.35, 2.35, 3.25):
        _rbox(ax, x - 0.33, 0.2, 0.66, 0.34, GREEN_TINT, GREEN2, lw=1.8, r=0.05)
        ax.text(x, 0.37, "test", ha="center", va="center", fontsize=10.5, color=INK, family=MONO)
    ax.text(3.55, 1.6, "…", ha="center", va="center", fontsize=18, color=GREY2)
    _save(fig, "manual_branches.png")

    # 2. Phải nghĩ ra nhiều trường hợp đầu vào
    fig, ax = _canvas(3.7, 2.2)
    ax.text(1.85, 2.0, "f(x): cần thử những đầu vào nào?", ha="center", va="center", fontsize=11.5,
            weight="bold", color=GREY2)
    chips = [('""', True), ("None", True), ("0", True), ("-1", False), ('"\\n"', False), ("10**9", False)]
    for i, (t, thought) in enumerate(chips):
        x = 0.2 + (i % 3) * 1.15
        y = 1.15 - (i // 3) * 0.75
        ax.add_patch(FancyBboxPatch((x, y), 1.0, 0.5, boxstyle="round,pad=0,rounding_size=0.08",
                                    fc=GREEN_TINT if thought else "white", ec=GREEN2 if thought else GOLD2,
                                    lw=2, ls="-" if thought else (0, (3, 2))))
        ax.text(x + 0.5, y + 0.25, t, ha="center", va="center", fontsize=12.5, color=INK, family=MONO)
        if not thought:
            ax.text(x + 0.87, y + 0.36, "?", ha="center", va="center", fontsize=12, weight="bold", color=GOLD2)
    _save(fig, "manual_cases.png")

    # 3. Code đổi thì test phải sửa theo
    fig, ax = _canvas(3.7, 2.2)
    _rbox(ax, 0.1, 0.55, 1.45, 1.1, LIGHT, GREY2, r=0.08)
    ax.add_patch(Rectangle((0.12, 1.1), 1.41, 0.28, fc=RED_TINT, ec="none"))
    ax.add_patch(Rectangle((0.12, 0.78), 1.41, 0.28, fc="#CFEFE0", ec="none"))
    ax.text(0.18, 1.24, "- x > 0", ha="left", va="center", fontsize=10.5, color=RED2, family=MONO)
    ax.text(0.18, 0.92, "+ x >= 0", ha="left", va="center", fontsize=10.5, color="#007a5a", family=MONO)
    ax.text(0.82, 1.52, "code đổi", ha="center", va="center", fontsize=9.5, color=GREY2)
    _arrow(ax, 1.62, 1.1, 0.3, w=0.07)
    ax.text(2.75, 2.02, "test phải sửa theo", ha="center", va="center", fontsize=11, weight="bold", color=GOLD2)
    for i in range(4):
        y = 1.55 - i * 0.43
        bad = i < 3
        _rbox(ax, 2.0, y - 0.15, 1.6, 0.34, RED_TINT if bad else GREEN_TINT, RED2 if bad else GREEN2, lw=1.8, r=0.05)
        ax.text(2.12, y + 0.02, f"test_{i + 1}", ha="left", va="center", fontsize=10.5, color=INK, family=MONO)
        ax.text(3.45, y + 0.02, "✗" if bad else "✓", ha="center", va="center", fontsize=11, weight="bold",
                color=RED2 if bad else GREEN2)
    _save(fig, "manual_maintenance.png")


if __name__ == "__main__":
    pipeline()
    story()
    problem_icons()
    difficulty_icons()
    pynguin_algorithm()
    llm_method()
    metric_icons()
    oracle_icon()
    project_without_tests()
    unit_test_definition()
    manual_difficulty_icons()
