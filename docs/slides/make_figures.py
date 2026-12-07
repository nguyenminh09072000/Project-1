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
    """Pipeline LLM 4 giai đoạn, mỗi giai đoạn một cảnh minh họa 'trước → phản hồi → sau'."""
    from matplotlib.patches import Circle, Rectangle

    fig, ax = _canvas(12.1, 3.8)
    GREEN_T, RED_T, GOLD_T = "#E6F6EF", "#FBD5D5", "#FFF4D6"
    heads = [("① Sinh ban đầu", "zero-shot", "#257de0"), ("② + Sửa lỗi", "chạy test, gửi lỗi", "#f47230"),
             ("③ + Coverage", "đo độ phủ", "#00b894"), ("④ + Mutation", "chạy mutant", "#6a4ce2")]
    xs = [0.1, 3.15, 6.2, 9.25]
    W = 2.75
    for x, (title, sub, col) in zip(xs, heads):
        _rbox(ax, x, 0.1, W, 3.6, "white", col, lw=2.5, r=0.12)
        ax.add_patch(Rectangle((x + 0.03, 3.05), W - 0.06, 0.62, fc=col, ec="none"))
        ax.text(x + W / 2, 3.46, title, ha="center", va="center", fontsize=13.5, weight="bold", color="white")
        ax.text(x + W / 2, 3.2, sub, ha="center", va="center", fontsize=10, color="white")
    for x in (2.85, 5.9, 8.95):
        _arrow(ax, x, 1.9, 0.3, w=0.06, color=GREY2)

    def row(x, y, text, fc, ec, w=1.9, mark=None, mark_color=None, mono=False):
        _rbox(ax, x, y - 0.12, w, 0.24, fc, ec, lw=1.5, r=0.05)
        ax.text(x + 0.1, y, text, ha="left", va="center", fontsize=10, color=INK, family=MONO if mono else None)
        if mark:
            ax.text(x + w - 0.08, y, mark, ha="right", va="center", fontsize=10, weight="bold", color=mark_color)

    def down(x, label):
        _arrow(ax, x + W / 2 - 0.55, 1.78, 0, -0.35, w=0.05, color=GOLD2)
        ax.text(x + W / 2 - 0.4, 1.6, label, ha="left", va="center", fontsize=9, weight="bold", color=GOLD2)

    # ① sinh ban đầu: mã nguồn -> LLM -> file test
    x = xs[0]
    _rbox(ax, x + 0.15, 1.7, 0.7, 0.9, LIGHT, GREY2, lw=2, r=0.06)
    for i in range(3):
        ax.add_patch(Rectangle((x + 0.25, 2.4 - i * 0.22), 0.5 - (0.15 if i == 1 else 0), 0.08, fc="#9AA3AE", ec="none"))
    ax.text(x + 0.5, 1.5, "code", ha="center", va="center", fontsize=9.5, color=GREY2)
    _arrow(ax, x + 0.9, 2.15, 0.2, w=0.05, color=GOLD2)
    ax.add_patch(Circle((x + 1.55, 2.15), 0.33, fc=RED2, ec="none"))
    ax.text(x + 1.55, 2.15, "LLM", ha="center", va="center", fontsize=10, weight="bold", color="white")
    _arrow(ax, x + 1.92, 2.15, 0.2, w=0.05, color=GOLD2)
    _rbox(ax, x + 2.15, 1.7, 0.45, 0.9, GOLD_T, GOLD2, lw=2, r=0.06)
    ax.text(x + 2.375, 2.15, "?", ha="center", va="center", fontsize=18, weight="bold", color=GOLD2)
    ax.text(x + W / 2, 1.05, "một lần gọi", ha="center", va="center", fontsize=11.5, weight="bold", color=INK)
    ax.text(x + W / 2, 0.7, "test thô, chưa\nbiết chạy được không", ha="center", va="center", fontsize=10,
            color=GREY2, linespacing=1.3)

    # ② sửa lỗi: danh sách test có lỗi -> traceback -> tất cả đạt
    x = xs[1]
    row(x + 0.4, 2.7, "test_1", GREEN_T, GREEN2, mark="✓", mark_color=GREEN2, mono=True)
    row(x + 0.4, 2.4, "test_2", RED_T, RED2, mark="✗", mark_color=RED2, mono=True)
    row(x + 0.4, 2.1, "test_3", RED_T, RED2, mark="✗", mark_color=RED2, mono=True)
    down(x, "traceback → LLM")
    row(x + 0.4, 1.12, "test_1", GREEN_T, GREEN2, mark="✓", mark_color=GREEN2, mono=True)
    row(x + 0.4, 0.82, "test_2", GREEN_T, GREEN2, mark="✓", mark_color=GREEN2, mono=True)
    row(x + 0.4, 0.52, "test_3", GREEN_T, GREEN2, mark="✓", mark_color=GREEN2, mono=True)
    ax.text(x + W / 2, 0.2, "tối đa 3 vòng", ha="center", va="center", fontsize=9.5, color=GREY2)

    # ③ coverage: dòng chưa phủ -> LLM viết thêm -> phủ hết
    x = xs[2]
    for i, (w, hit) in enumerate([(1.5, True), (1.1, True), (1.7, False), (1.3, False)]):
        y = 2.78 - i * 0.27
        ax.add_patch(Rectangle((x + 0.4, y - 0.1), 1.95, 0.2, fc=GREEN_T if hit else RED_T, ec="none"))
        ax.add_patch(Rectangle((x + 0.5, y - 0.03), w * 0.9, 0.06, fc="#9AA3AE", ec="none"))
        ax.text(x + 0.27, y, "" if hit else ">>", ha="center", va="center", fontsize=10, weight="bold", color=RED2)
    down(x, "chưa phủ → LLM")
    ax.add_patch(Rectangle((x + 0.4, 0.62), 1.95, 0.24, fc="#F3F3F3", ec=GREY2, lw=1.5))
    ax.add_patch(Rectangle((x + 0.4, 0.62), 1.95, 0.24, fc="#00b894", ec="none"))
    ax.text(x + W / 2, 1.1, "viết thêm test", ha="center", va="center", fontsize=10, color=GREY2)
    ax.text(x + W / 2, 0.3, "phủ hết dòng, nhánh", ha="center", va="center", fontsize=10.5, weight="bold",
            color=GREEN2)

    # ④ mutation: mutant survived -> LLM viết test kill -> mutant killed
    x = xs[3]
    for i, t in enumerate(["a != b", "x + 1", "not ok"]):
        row(x + 0.35, 2.7 - i * 0.3, t, RED_T, RED2, w=2.05, mark="survived", mark_color=RED2, mono=True)
    down(x, "mutant survived → LLM")
    for i, t in enumerate(["a != b", "x + 1", "not ok"]):
        row(x + 0.35, 1.05 - i * 0.3, t, GREEN_T, GREEN2, w=2.05, mark="✓ killed", mark_color=GREEN2, mono=True)
    _save(fig, "pipeline.png")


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
        ("Test \"enshrine\" bug:\n88,3% bug bị khóa chặt", "Prompt: tin vào tài liệu,\nkhông tin vào code", "Phát hiện bug 91,7%", GREEN),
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
    """Ba hình minh họa cho slide 'Tác vụ': regression bug, không có test, viết test tay tốn thời gian."""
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

    # 1. Lỗi regression: sửa f() thì g() đang chạy tốt bị hỏng theo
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
    """Hướng evolutionary search: ví dụ crossover và mutation để phủ một nhánh cần hai điều kiện."""
    from matplotlib.patches import Rectangle

    fig, ax = _canvas(12.1, 3.8)
    BLUE, ORANGE, HI, GREYBG, RED_T = "#DDEBFB", "#FCE3D2", "#F7D774", "#EEF0F2", "#FBD5D5"

    # --- code cần phủ
    _rbox(ax, 0.1, 0.1, 3.3, 3.6, LIGHT, GREY2, lw=2, r=0.1)
    ax.text(0.25, 3.5, "Code cần phủ", ha="left", va="center", fontsize=11, weight="bold", color=GREY2)
    lines = ['def checkout(cart, coupon):', '    if len(cart.items) >= 3:', '        if coupon == "SALE10":',
             '            return "discount"', '    return "full price"']
    for i, t in enumerate(lines):
        y = 3.05 - i * 0.36
        if i == 3:
            ax.add_patch(Rectangle((0.14, y - 0.16), 3.22, 0.32, fc=RED_T, ec="none"))
        ax.text(0.2, y, t, ha="left", va="center", fontsize=9.5, color=INK, family=MONO)
    ax.text(1.75, 1.0, "nhánh chưa được phủ:", ha="center", va="center", fontsize=11, weight="bold", color=RED2)
    ax.text(1.75, 0.55, "cần giỏ có ≥ 3 món\nVÀ mã đúng là SALE10", ha="center", va="center", fontsize=11,
            color=INK, linespacing=1.4)

    # --- hộp test
    def code(x, y, label, rows, ec, hi_line=None):
        w, h = 2.35, 1.17
        _rbox(ax, x, y, w, h, "white", ec, lw=2.2, r=0.08)
        ax.text(x + 0.1, y + h - 0.13, label, ha="left", va="center", fontsize=9, color=GREY2)
        for k, (txt, bg) in enumerate(rows):
            cy = y + h - 0.36 - k * 0.22
            ax.add_patch(Rectangle((x + 0.05, cy - 0.1), w - 0.1, 0.2, fc=HI if hi_line == k else bg, ec="none"))
            ax.text(x + 0.1, cy, txt, ha="left", va="center", fontsize=10, color=INK, family=MONO)

    ADD = ['cart.add("a")', 'cart.add("b")', 'cart.add("c")']
    CHK_X, CHK_S = 'checkout(cart, "xx")', 'checkout(cart, "SALE10")'

    # hàng 1: crossover
    ax.text(3.7, 3.66, "Crossover: mỗi parent đúng một nửa", ha="left", va="center", fontsize=12.5, weight="bold",
            color=GREY2)
    y1 = 2.35
    code(3.7, y1, "parent A", [(a, BLUE) for a in ADD] + [(CHK_X, BLUE)], GREY2)
    ax.text(4.875, 2.17, "đủ 3 món ✓   sai mã ✗", ha="center", va="center", fontsize=10, weight="bold", color=GREY2)
    ax.text(6.3, y1 + 0.6, "+", ha="center", va="center", fontsize=22, weight="bold", color=GREY2)
    code(6.5, y1, "parent B", [('cart.add("a")', ORANGE), (CHK_S, ORANGE)], GREY2)
    ax.text(7.675, 2.17, "đúng mã ✓   thiếu món ✗", ha="center", va="center", fontsize=10, weight="bold", color=GREY2)
    _arrow(ax, 8.95, y1 + 0.6, 0.5, w=0.05)
    ax.text(9.24, y1 + 0.95, "crossover", ha="center", va="center", fontsize=8.5, weight="bold", color=GOLD2)
    code(9.6, y1, "child (đầu A + cuối B)", [(a, BLUE) for a in ADD] + [(CHK_S, ORANGE)], GREEN2)
    ax.text(10.775, 2.17, "phủ nhánh ✓", ha="center", va="center", fontsize=10.5, weight="bold", color=GREEN2)

    # hàng 2: mutation
    ax.text(3.7, 1.9, "Mutation: sửa nhẹ một test", ha="left", va="center", fontsize=12.5, weight="bold",
            color=GREY2)
    y2 = 0.55
    code(3.7, y2, "test", [(ADD[0], GREYBG), (ADD[1], GREYBG), (CHK_S, GREYBG)], GREY2)
    ax.text(4.875, 0.37, "đúng mã ✓   mới 2 món ✗", ha="center", va="center", fontsize=10, weight="bold",
            color=GREY2)
    _arrow(ax, 6.2, y2 + 0.6, 0.5, w=0.05)
    ax.text(6.45, y2 + 0.95, "mutation", ha="center", va="center", fontsize=8.5, weight="bold", color=GOLD2)
    ax.text(6.45, y2 + 0.25, "thêm 1\nlời gọi", ha="center", va="center", fontsize=9.5, color=GOLD2, linespacing=1.2)
    code(6.8, y2, "test mới", [(ADD[0], GREYBG), (ADD[1], GREYBG), (ADD[2], GREYBG), (CHK_S, GREYBG)], GREEN2,
         hi_line=2)
    ax.text(7.975, 0.37, "phủ nhánh ✓", ha="center", va="center", fontsize=10.5, weight="bold", color=GREEN2)

    # chú giải màu
    for i, (bg, t) in enumerate([(BLUE, "lấy từ test A"), (ORANGE, "lấy từ test B"), (HI, "phần mới do mutation")]):
        ax.add_patch(Rectangle((9.2 + 0.0, 1.55 - i * 0.3), 0.28, 0.18, fc=bg, ec=GREY2, lw=1))
        ax.text(9.58, 1.64 - i * 0.3, t, ha="left", va="center", fontsize=10, color=GREY2)
    _save(fig, "method_pynguin.png")


def random_method():
    """Hướng ngẫu nhiên: bốc ngẫu nhiên, nối thành chuỗi, chạy thử, giữ hoặc bỏ (kiểu Randoop)."""
    from matplotlib.patches import Circle, FancyArrowPatch, Polygon

    fig, ax = _canvas(12.1, 3.6)
    gold_arrow = dict(arrowstyle="-|>", mutation_scale=22, color=GOLD2, lw=3, shrinkA=0, shrinkB=0)

    # pool
    _rbox(ax, 0.1, 0.85, 2.7, 2.05, LIGHT, GREY2, lw=3, r=0.2)
    for i, t in enumerate(["Stack()", "push()", "pop()", "0", "5", '""', "-1", "None"]):
        cx, cy = 0.28 + (i % 3) * 0.84, 2.3 - (i // 3) * 0.55
        _rbox(ax, cx, cy, 0.76, 0.4, "white", GREY2, lw=1.8, r=0.06)
        ax.text(cx + 0.38, cy + 0.2, t, ha="center", va="center", fontsize=9.5, color=INK, family=MONO)
    ax.text(1.45, 0.5, "Pool", ha="center", va="center", fontsize=15, weight="bold", color=GREY2)

    # xúc xắc: bốc ngẫu nhiên
    _arrow(ax, 2.9, 1.9, 0.55, w=0.07)
    _rbox(ax, 3.55, 1.3, 1.2, 1.2, "white", GREY2, lw=3, r=0.18)
    for px, py in [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)]:
        ax.add_patch(Circle((3.55 + px * 1.2, 1.3 + py * 1.2), 0.09, fc=RED2, ec="none"))
    ax.text(4.15, 0.9, "Bốc ngẫu nhiên", ha="center", va="center", fontsize=13, weight="bold", color=GREY2)

    # chuỗi các khối
    _arrow(ax, 4.9, 1.9, 0.5, w=0.07)
    blocks = [(5.5, 1.05, "Stack()", "#E6F6EF", GREEN2, "-"), (6.67, 1.05, "push(5)", "#E6F6EF", GREEN2, "-"),
              (7.84, 0.95, "pop()", "#FFF4D6", GOLD2, "--")]
    for x, w, t, fc, ec, ls in blocks:
        ax.add_patch(__import__("matplotlib.patches", fromlist=["FancyBboxPatch"]).FancyBboxPatch(
            (x, 1.5), w, 0.8, boxstyle="round,pad=0,rounding_size=0.08", fc=fc, ec=ec, lw=2.5, ls=ls))
        ax.text(x + w / 2, 1.9, t, ha="center", va="center", fontsize=12.5, weight="bold", color=INK, family=MONO)
    for x in (6.55, 7.72):
        ax.plot([x, x + 0.12], [1.9, 1.9], color=GREY2, lw=4)
    ax.text(7.15, 0.9, "Nối thành chuỗi", ha="center", va="center", fontsize=13, weight="bold", color=GREY2)

    # chạy thử
    _arrow(ax, 8.9, 1.9, 0.45, w=0.07)
    ax.add_patch(Circle((9.95, 1.9), 0.5, fc=GOLD2, ec="none"))
    ax.add_patch(Polygon([[9.8, 1.68], [9.8, 2.12], [10.2, 1.9]], fc="white", ec="none"))
    ax.text(9.95, 1.15, "Chạy thử", ha="center", va="center", fontsize=13, weight="bold", color=GREY2)

    # giữ hoặc bỏ
    ax.add_patch(FancyArrowPatch((10.45, 2.1), (11.0, 2.55), **gold_arrow))
    ax.add_patch(FancyArrowPatch((10.45, 1.7), (11.0, 1.25), **gold_arrow))
    ax.add_patch(Circle((11.5, 2.65), 0.4, fc=GREEN2, ec="none"))
    ax.text(11.5, 2.63, "✓", ha="center", va="center", fontsize=24, weight="bold", color="white")
    ax.text(11.5, 2.05, "Giữ", ha="center", va="center", fontsize=13, weight="bold", color=GREEN2)
    ax.add_patch(Circle((11.5, 1.15), 0.4, fc=RED2, ec="none"))
    ax.text(11.5, 1.13, "✗", ha="center", va="center", fontsize=24, weight="bold", color="white")
    ax.text(11.5, 0.55, "Bỏ", ha="center", va="center", fontsize=13, weight="bold", color=RED2)

    # vòng lặp: chuỗi giữ lại quay về pool
    ax.add_patch(FancyArrowPatch((11.5, 3.1), (1.45, 2.95), connectionstyle="arc3,rad=0.07", **gold_arrow))
    ax.text(6.4, 3.15, "lặp lại hàng nghìn lần", ha="center", va="center", fontsize=13, weight="bold", color=GOLD2)
    _save(fig, "method_random.png")


def naive_method():
    """Phương pháp naive: đưa code cho LLM, nhận file test, dùng luôn."""
    from matplotlib.patches import Circle, Rectangle

    fig, ax = _canvas(12.1, 3.6)
    cy = 2.35

    # mã nguồn
    _rbox(ax, 0.1, 1.45, 2.3, 1.8, LIGHT, GREY2, lw=3, r=0.12)
    ax.text(1.25, 3.0, "module.py", ha="center", va="center", fontsize=12, weight="bold", color=GREY2, family=MONO)
    for i, w in enumerate([1.7, 1.3, 1.9, 1.1, 1.5]):
        ax.add_patch(Rectangle((0.3, 2.65 - i * 0.28), w, 0.12, fc="#9AA3AE", ec="none"))
    ax.text(1.25, 1.1, "Mã nguồn", ha="center", va="center", fontsize=13, weight="bold", color=GREY2)

    _arrow(ax, 2.5, cy, 0.5, w=0.08)
    # lời nhắc
    _rbox(ax, 3.1, 1.6, 2.6, 1.5, "#FFF4D6", GOLD2, lw=3, r=0.15)
    ax.text(4.4, 2.35, "“Viết file test\npytest cho module\nnày”", ha="center", va="center", fontsize=12.5, color=INK,
            linespacing=1.4)
    ax.text(4.4, 1.1, "Một lời nhắc", ha="center", va="center", fontsize=13, weight="bold", color=GREY2)

    _arrow(ax, 5.8, cy, 0.5, w=0.08)
    # LLM
    ax.add_patch(Circle((7.2, cy), 0.8, fc=RED2, ec="none"))
    ax.text(7.2, cy, "LLM", ha="center", va="center", fontsize=22, weight="bold", color="white")
    ax.text(7.2, 1.1, "Một lần gọi", ha="center", va="center", fontsize=13, weight="bold", color=GREY2)

    _arrow(ax, 8.1, cy, 0.5, w=0.08)
    # file test dùng luôn
    _rbox(ax, 8.7, 1.45, 3.2, 1.8, "#E6F6EF", GREEN2, lw=3, r=0.12)
    ax.text(10.3, 2.95, "test_module.py", ha="center", va="center", fontsize=12, weight="bold", color=GREEN2,
            family=MONO)
    ax.text(10.3, 2.4, "def test_...():\n    assert ...", ha="center", va="center", fontsize=11, color=INK,
            family=MONO, linespacing=1.5)
    ax.text(10.3, 1.1, "Dùng luôn", ha="center", va="center", fontsize=13, weight="bold", color=GREEN2)

    # những việc không làm
    ax.text(0.1, 0.45, "Không làm gì thêm:", ha="left", va="center", fontsize=12.5, weight="bold", color=GREY2)
    for i, t in enumerate(["Chạy thử test", "Sửa lỗi", "Đo coverage"]):
        x = 3.1 + i * 2.9
        _rbox(ax, x, 0.2, 2.6, 0.5, "#F3F3F3", GREY2, lw=2, r=0.1)
        ax.text(x + 1.3, 0.45, "✗  " + t, ha="center", va="center", fontsize=12.5, weight="bold", color=RED2)
    _save(fig, "method_naive.png")


def approach_overview_icons():
    """Slide 10: ba hướng sinh test tự động, mỗi hướng một hình nhỏ."""
    import math

    from matplotlib.patches import Arc, Circle, FancyArrowPatch, Rectangle

    # ngẫu nhiên: hai con xúc xắc và chuỗi lời gọi
    fig, ax = _canvas(3.7, 2.2)
    for x, pips in [(0.5, [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)]),
                    (2.0, [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)])]:
        _rbox(ax, x, 1.0, 1.1, 1.1, "white", GREY2, lw=3, r=0.15)
        for px, py in pips:
            ax.add_patch(Circle((x + px * 1.1, 1.0 + py * 1.1), 0.09, fc=RED2, ec="none"))
    for i, t in enumerate(["f()", "g()", "h()"]):
        _rbox(ax, 0.35 + i * 1.1, 0.2, 0.8, 0.45, LIGHT, GREY2, lw=2, r=0.06)
        ax.text(0.75 + i * 1.1, 0.425, t, ha="center", va="center", fontsize=12, color=INK, family=MONO)
        if i < 2:
            _arrow(ax, 1.17 + i * 1.1, 0.425, 0.25, w=0.04)
    _save(fig, "overview_random.png")

    # evolutionary search: vòng lặp quanh một mục tiêu
    fig, ax = _canvas(3.7, 2.2)
    cx, cy = 1.85, 1.1
    for r, c in [(0.55, RED2), (0.38, "white"), (0.2, RED2)]:
        ax.add_patch(Circle((cx, cy), r, fc=c, ec="none"))
    ax.add_patch(Arc((cx, cy), 1.9, 1.9, theta1=30, theta2=330, color=GOLD2, lw=5))
    ang = math.radians(330)
    ex, ey = cx + 0.95 * math.cos(ang), cy + 0.95 * math.sin(ang)
    tx, ty = -math.sin(ang), math.cos(ang)
    ax.add_patch(FancyArrowPatch((ex - 0.05 * tx, ey - 0.05 * ty), (ex, ey), arrowstyle="-|>", mutation_scale=30,
                                 color=GOLD2, lw=5, shrinkA=0, shrinkB=0))
    for dx, dy in [(-1.35, 0.5), (-1.35, -0.4), (1.35, 0.5), (1.35, -0.4)]:
        _rbox(ax, cx + dx - 0.25, cy + dy - 0.2, 0.5, 0.4, LIGHT, GREY2, lw=2, r=0.06)
    _save(fig, "overview_search.png")

    # LLM: mã nguồn, mô hình, test
    fig, ax = _canvas(3.7, 2.2)
    _rbox(ax, 0.1, 0.55, 1.0, 1.1, LIGHT, GREY2, lw=2.5, r=0.08)
    for i in range(3):
        ax.add_patch(Rectangle((0.25, 1.4 - i * 0.28), 0.7 - (0.2 if i == 1 else 0), 0.1, fc="#9AA3AE", ec="none"))
    _arrow(ax, 1.2, 1.1, 0.35, w=0.06)
    ax.add_patch(Circle((2.05, 1.1), 0.5, fc=RED2, ec="none"))
    ax.text(2.05, 1.1, "LLM", ha="center", va="center", fontsize=15, weight="bold", color="white")
    _arrow(ax, 2.65, 1.1, 0.35, w=0.06)
    _rbox(ax, 3.05, 0.55, 0.55, 1.1, "#E6F6EF", GREEN2, lw=2.5, r=0.08)
    ax.text(3.325, 1.1, "✓", ha="center", va="center", fontsize=18, weight="bold", color=GREEN2)
    _save(fig, "overview_llm.png")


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
    ax.text(1.5, 0.12, "test fail → mutant killed", ha="center", va="center", fontsize=9, color=GREY2)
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
    """Sửa một hàm (vẫn đúng khi đứng riêng) làm hàm gọi đến nó bị lỗi vì dựa vào hành vi cũ."""
    from matplotlib.patches import Rectangle

    fig, ax = _canvas(12.1, 3.8)

    # hàm được sửa: tối ưu bộ nhớ, bản thân hàm vẫn đúng
    _rbox(ax, 0.1, 0.7, 5.3, 2.2, LIGHT, GOLD2, lw=3, r=0.1)
    ax.text(2.75, 3.5, "Hàm được sửa", ha="center", va="center", fontsize=17, weight="bold", color=GOLD2)
    ax.text(2.75, 3.17, "tối ưu bộ nhớ, bản thân hàm vẫn đúng", ha="center", va="center", fontsize=12.5, color=GREY2)
    ax.text(0.35, 2.4, "def get_items(cart):", ha="left", va="center", fontsize=15, color=INK, family=MONO)
    ax.add_patch(Rectangle((0.13, 1.55), 5.24, 0.5, fc=RED_TINT, ec="none"))
    ax.add_patch(Rectangle((0.13, 0.95), 5.24, 0.5, fc="#CFEFE0", ec="none"))
    ax.text(0.35, 1.8, "-   return [i for i in cart.items]", ha="left", va="center", fontsize=14, color=RED2,
            family=MONO)
    ax.text(0.35, 1.2, "+   return (i for i in cart.items)", ha="left", va="center", fontsize=14, color="#007a5a",
            family=MONO)

    # hàm gọi đến hàm bị sửa, dựa vào hành vi cũ (kết quả là list, có len)
    _arrow(ax, 5.5, 1.8, 0.5, w=0.08)
    _rbox(ax, 6.1, 0.7, 3.9, 2.2, "white", GREY2, lw=3, r=0.1)
    ax.text(8.05, 3.5, "Hàm gọi đến nó", ha="center", va="center", fontsize=17, weight="bold", color=GREY2)
    ax.text(8.05, 3.17, "dựa vào hành vi cũ", ha="center", va="center", fontsize=12.5, color=GREY2)
    ax.text(6.3, 1.8, "def count_items(cart):\n    return len(get_items(cart))", ha="left", va="center",
            fontsize=13, color=INK, family=MONO, linespacing=1.8)

    # kết quả lỗi
    _arrow(ax, 10.1, 1.8, 0.45, w=0.08)
    _rbox(ax, 10.65, 1.05, 1.4, 1.5, RED2, RED2, r=0.1)
    ax.text(11.35, 1.8, "✗ Lỗi\nTypeError", ha="center", va="center", fontsize=14, weight="bold",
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
    random_method()
    naive_method()
    approach_overview_icons()
    llm_method()
    metric_icons()
    oracle_icon()
    project_without_tests()
    unit_test_definition()
    manual_difficulty_icons()
