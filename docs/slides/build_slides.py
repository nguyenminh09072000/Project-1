"""Dựng file slide từ docs/slides/slide_outline.md theo template HUST.

    python docs/slides/build_slides.py [template.pptx] [output.pptx]

Nội dung trên slide viết trực tiếp trong script này (giữ tối giản); phần ghi chú
thuyết trình được lấy từ mục "Ghi chú" của từng slide trong slide_outline.md.
"""
from __future__ import annotations

import io
import re
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).parent
FIG = HERE / "figures"
FIG_V3 = HERE.parent / "figures"
DOCS_FIG = HERE.parent / "figures"
HUST_TEMPLATE = Path(r"C:\Users\GB4\Downloads\[HUST] - RED PPT TEMPLATE 2026 - 16x9.pptx")
DEFAULT_OUT = HERE / "Sinh_Unit_test_tu_dong.pptx"
# Không có file template gốc thì dùng chính bản slide đã dựng (giữ nguyên layout và logo).
DEFAULT_TEMPLATE = HUST_TEMPLATE if HUST_TEMPLATE.exists() else DEFAULT_OUT

RED = RGBColor(0xC0, 0x00, 0x00)
GOLD = RGBColor(0xE5, 0xA0, 0x0D)
DARK = RGBColor(0x26, 0x26, 0x26)
GREY = RGBColor(0x59, 0x59, 0x59)
CARD = RGBColor(0xF3, 0xF3, 0xF3)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CODE_BG = RGBColor(0x26, 0x26, 0x26)
CODE_FG = RGBColor(0xF2, 0xF2, 0xF2)
FONT = "Lato"

L, W = 0.6, 12.13          # lề trái và bề rộng vùng nội dung (inch)
TOP, BOTTOM = 1.25, 6.7    # vùng nội dung theo chiều dọc (inch)

LAYOUT_TITLE_PAGE, LAYOUT_CONTENT, LAYOUT_DIVIDER, LAYOUT_END = 0, 1, 12, 10


# ---------------------------------------------------------------- helpers
def para(text, size=20, bold=False, color=DARK, align=PP_ALIGN.LEFT, after=6, bullet=False,
         font=FONT, italic=False):
    return dict(text=text, size=size, bold=bold, color=color, align=align, after=after,
                bullet=bullet, font=font, italic=italic)


def fill_paragraphs(tf, paras):
    first = True
    for p in paras:
        para_obj = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        para_obj.alignment = p["align"]
        para_obj.space_after = Pt(p["after"])
        para_obj.space_before = Pt(0)
        para_obj.line_spacing = 1.0
        runs = p["text"] if isinstance(p["text"], list) else [(p["text"], {})]
        for text, over in runs:
            r = para_obj.add_run()
            r.text = text
            f = r.font
            f.name = over.get("font", p["font"])
            f.size = Pt(over.get("size", p["size"]))
            f.bold = over.get("bold", p["bold"])
            f.italic = over.get("italic", p["italic"])
            f.color.rgb = over.get("color", p["color"])
        pPr = para_obj._p.get_or_add_pPr()
        if p["bullet"]:
            pPr.set("marL", "285750")
            pPr.set("indent", "-285750")
            bu = etree.SubElement(pPr, qn("a:buFont"))
            bu.set("typeface", "Arial")
            ch = etree.SubElement(pPr, qn("a:buChar"))
            ch.set("char", "•")
        else:
            pPr.set("marL", "0")
            pPr.set("indent", "0")
            etree.SubElement(pPr, qn("a:buNone"))


def textbox(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margin=0.05, name=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    fill_paragraphs(tf, paras)
    return tb


def shape(slide, kind, x, y, w, h, fill, paras=None, anchor=MSO_ANCHOR.MIDDLE, margin=0.2,
          radius=0.06, name=None):
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin * 0.7)
    if paras:
        fill_paragraphs(tf, paras)
    return s


def card(slide, x, y, w, h, paras, fill=CARD, anchor=MSO_ANCHOR.TOP, margin=0.25, name=None):
    return shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, paras, anchor, margin, name=name)


def code_block(slide, x, y, w, h, lines, size=16, name="Code"):
    s = shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, CODE_BG, None, MSO_ANCHOR.MIDDLE, 0.25,
              radius=0.05, name=name)
    paras = [para(t, size=size, color=CODE_FG, font="Consolas", after=2) for t in lines]
    fill_paragraphs(s.text_frame, paras)
    return s


def picture(slide, path, w, y, x=None, name=None):
    pic = slide.shapes.add_picture(str(path), Inches(0), Inches(y), width=Inches(w))
    pic.left = Inches(x) if x is not None else int((slide.part.package.presentation_part.presentation.slide_width - pic.width) / 2)
    if name:
        pic.name = name
    return pic


def style_table(tbl_shape, col_widths, header=True):
    tbl = tbl_shape.table
    tblPr = tbl._tbl.tblPr
    tblPr.set("firstRow", "1" if header else "0")
    tblPr.set("bandRow", "0")
    for i, w in enumerate(col_widths):
        tbl.columns[i].width = Inches(w)
    return tbl


def set_cell(cell, text, size=20, bold=False, color=DARK, fill=None, align=PP_ALIGN.LEFT):
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill if fill is not None else WHITE
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = cell.margin_right = Inches(0.15)
    cell.margin_top = cell.margin_bottom = Inches(0.06)
    tf = cell.text_frame
    tf.word_wrap = True
    fill_paragraphs(tf, [para(text, size=size, bold=bold, color=color, align=align, after=0)])


def table(slide, x, y, col_widths, rows, row_h=0.7, header_h=0.6, size=20, bold_first_col=False,
          align_cols=None, name="Bảng"):
    n_rows, n_cols = len(rows), len(col_widths)
    gf = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(sum(col_widths)),
                                Inches(header_h + row_h * (n_rows - 1)))
    gf.name = name
    tbl = style_table(gf, col_widths)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(header_h if r == 0 else row_h)
        for c, text in enumerate(row):
            al = (align_cols or {}).get(c, PP_ALIGN.LEFT)
            if r == 0:
                set_cell(tbl.cell(r, c), text, size=size, bold=True, color=WHITE, fill=RED, align=al)
            else:
                set_cell(tbl.cell(r, c), text, size=size, bold=(bold_first_col and c == 0),
                         fill=CARD if r % 2 == 0 else WHITE, align=al)
    return gf


def add_slide_number(slide):
    ids = [int(e.get("id")) for e in slide.shapes._spTree.iter() if e.tag == qn("p:cNvPr")]
    xml = (
        '<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        f'<p:nvSpPr><p:cNvPr id="{max(ids) + 1}" name="Slide Number Placeholder"/>'
        '<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
        '<p:nvPr><p:ph type="sldNum" sz="quarter" idx="12"/></p:nvPr></p:nvSpPr><p:spPr/>'
        '<p:txBody><a:bodyPr/><a:lstStyle/><a:p>'
        '<a:fld id="{9EA0BE3B-158A-4EDF-80DC-E394A0D1600F}" type="slidenum">'
        '<a:rPr lang="en-US"/><a:t>‹#›</a:t></a:fld><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>'
    )
    slide.shapes._spTree.append(etree.fromstring(xml))


def drop_placeholder(slide, idx):
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx == idx:
            ph._element.getparent().remove(ph._element)


def content_slide(prs, title):
    s = prs.slides.add_slide(prs.slide_layouts[LAYOUT_CONTENT])
    s.shapes.title.text = title
    drop_placeholder(s, 13)
    add_slide_number(s)
    return s


def divider_slide(prs, name):
    s = prs.slides.add_slide(prs.slide_layouts[LAYOUT_DIVIDER])
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(1.5), Inches(2.55), Inches(10.33), Inches(2.4)
    t.text = name
    return s


def find_logo(prs) -> bytes:
    """Logo HUST: ưu tiên hình tên "Logo" (bản slide đã dựng), nếu không thì lấy ở slide 3 của template gốc."""
    for sl in prs.slides:
        for sh in sl.shapes:
            if sh.name == "Logo" and sh.shape_type == 13:
                return sh.image.blob
    return next(sh for sh in prs.slides[2].shapes if sh.shape_type == 13).image.blob


def column_chart(slide, x, y, w, h, categories, series, colors, stacked=False, fmt="0.0", font=14,
                 name="Biểu đồ"):
    """Biểu đồ cột gốc của PowerPoint (chỉnh sửa được, chữ lớn)."""
    cd = CategoryChartData()
    cd.categories = categories
    for label, values in series:
        cd.add_series(label, values)
    kind = XL_CHART_TYPE.COLUMN_STACKED if stacked else XL_CHART_TYPE.COLUMN_CLUSTERED
    gf = slide.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    gf.name = name
    ch = gf.chart
    ch.font.name, ch.font.size = FONT, Pt(font)
    ch.has_title = False
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(font)
    va = ch.value_axis
    va.minimum_scale, va.maximum_scale, va.major_unit = 0, 100, 20
    va.tick_labels.font.size = Pt(font)
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE1, 0xE3, 0xE6)
    va.format.line.fill.background()
    ch.category_axis.tick_labels.font.size = Pt(font)
    plot = ch.plots[0]
    plot.gap_width = 70 if stacked else 60
    if not stacked:
        plot.overlap = -5
    for ser, color in zip(plot.series, colors):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = color
        dl = ser.data_labels
        dl.show_value = True
        dl.number_format = fmt
        dl.number_format_is_linked = False
        dl.font.size = Pt(font - 1)
        dl.font.bold = True
        if stacked:
            dl.position = XL_LABEL_POSITION.CENTER
            dl.font.color.rgb = WHITE
        else:
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
            dl.font.color.rgb = DARK
    return gf


# ---------------------------------------------------------------- notes
def read_notes(md_path: Path) -> dict[int, str]:
    text = md_path.read_text(encoding="utf-8")
    notes: dict[int, str] = {}
    for m in re.finditer(r"^## Slide (\d+)\.[^\n]*\n(.*?)(?=^---$)", text, flags=re.S | re.M):
        n, body = int(m.group(1)), m.group(2)
        k = body.find("**Ghi chú**")
        if k < 0:
            continue
        raw = body[k:]
        head, _, rest = raw.partition("\n")
        mins = re.search(r"\(([^)]*phút)\)", head)
        lines = [f"Thời lượng: {mins.group(1)}" if mins else ""]
        for ln in rest.splitlines():
            if re.match(r"^\|[\s:|-]+\|$", ln.strip()):
                continue
            ln = re.sub(r"^\| (.*) \|$", lambda mm: mm.group(1).replace(" | ", " | "), ln)
            ln = re.sub(r"^(\s*)- ", lambda mm: mm.group(1) + "• ", ln)
            ln = ln.replace("**", "").replace("`", "")
            ln = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", ln)
            lines.append(ln.rstrip())
        notes[n] = "\n".join(x for x in lines).strip()
    return notes


# ---------------------------------------------------------------- slides
def build(template: Path, out: Path):
    prs = Presentation(str(template))
    logo = find_logo(prs)
    sld = prs.slides._sldIdLst
    for sid in list(sld):
        prs.part.drop_rel(sid.rId)
        sld.remove(sid)
    notes = read_notes(HERE / "slide_outline.md")
    slides: dict[int, object] = {}

    def reg(n, s):
        slides[n] = s
        return s

    # 1. Tên đề tài
    s = reg(1, prs.slides.add_slide(prs.slide_layouts[LAYOUT_TITLE_PAGE]))
    pic = s.shapes.add_picture(io.BytesIO(logo), Emu(386634), Emu(331380),
                               width=Emu(3174367))
    pic.name = "Logo"
    textbox(s, 0.42, 1.7, 10.2, 1.0, [para("Sinh Unit test tự động", size=48, bold=True, color=RED, after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Tiêu đề")
    textbox(s, 0.42, 2.8, 10.2, 0.5, [para("Nhóm 2", size=26, bold=True, color=DARK, after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Nhóm")
    textbox(s, 0.42, 3.3, 10.2, 0.5, [para([("Giảng viên hướng dẫn: ", {}),
            ("TS. Nguyễn Thanh Hùng", {"bold": True})], size=20, after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Giảng viên hướng dẫn")
    members = [("Bùi Toàn Thắng", "20251192M"), ("Nguyễn Nhật Minh", "20252093M"),
               ("Nguyễn Thị Ngọc Huyền", "20251330M"), ("Lê Văn Quân", "20252099M"),
               ("Nguyễn Đình Hiếu", "20261223M")]
    textbox(s, 0.42, 4.1, 4.6, 2.5, [para(n, size=20, after=8) for n, _ in members], name="Họ và tên")
    textbox(s, 4.0, 4.1, 2.4, 2.5, [para(m, size=20, color=GREY, after=8) for _, m in members], name="MSHV")

    # 2. Phân công
    s = reg(2, content_slide(prs, "Phân công công việc"))
    table(s, L, 1.5, [4.3, 1.9, 5.93], [
        ["Họ và tên", "MSHV", "Công việc"],
        ["Bùi Toàn Thắng", "20251192M", "Pipeline LLM, tích hợp hệ thống"],
        ["Nguyễn Nhật Minh", "20252093M", "Hệ thống đánh giá (coverage, mutation)"],
        ["Nguyễn Thị Ngọc Huyền", "20251330M", "Baseline Pynguin, benchmark"],
        ["Lê Văn Quân", "20252099M", "Phân tích lỗi, vòng sửa lỗi"],
        ["Nguyễn Đình Hiếu", "20261223M", "Thí nghiệm cài bug, thống kê"]],
        row_h=0.8, header_h=0.65, size=20, bold_first_col=True, name="Bảng phân công")

    # 3. Bố cục
    s = reg(3, content_slide(prs, "Bố cục bài trình bày"))
    items = ["Đặt vấn đề", "Khảo sát phương pháp", "Cài đặt, thử nghiệm và kết quả", "Kết luận"]
    for i, t in enumerate(items):
        y = 1.6 + i * 1.2
        shape(s, MSO_SHAPE.OVAL, 2.3, y, 0.8, 0.8, RED,
              [para(str(i + 1), size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER, after=0)],
              margin=0.02, name=f"Số {i + 1}")
        textbox(s, 3.4, y, 8.0, 0.8, [para(t, size=30, bold=(i == 0 and False), color=DARK, after=0)],
                anchor=MSO_ANCHOR.MIDDLE, name=f"Mục {i + 1}")

    # 4. Chuyển phần
    reg(4, divider_slide(prs, "Đặt vấn đề"))

    # 5. Vấn đề khi dự án không có unit test
    s = reg(5, content_slide(prs, "Vấn đề khi dự án không có unit test"))
    picture(s, FIG / "project_without_tests.png", 12.1, 1.6, x=L, name="Dự án không có unit test")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 5.65, W, 0.95, RED, [
        para("Sửa một chỗ, hỏng chỗ khác, không ai biết cho đến khi người dùng gặp lỗi", size=24, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER, after=0)], margin=0.3, name="Vấn đề")

    # 6. Unit test là gì
    s = reg(6, content_slide(prs, "Unit test là gì"))
    picture(s, FIG / "unit_test_definition.png", 12.1, 1.45, x=L, name="Unit test là gì")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 5.5, W, 1.05, RED, [
        para("Đoạn code nhỏ kiểm tra từng hàm riêng lẻ, chạy lại sau mỗi lần sửa code", size=24, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER, after=0)], margin=0.3, name="Định nghĩa")

    # 7. Tại sao viết unit test bằng tay khó khăn
    s = reg(7, content_slide(prs, "Tại sao viết unit test bằng tay khó khăn"))
    hard = [("manual_branches.png", "Module lớn có hàng trăm nhánh, mỗi nhánh cần test"),
            ("manual_cases.png", "Phải nghĩ ra nhiều trường hợp: biên, rỗng, ngoại lệ"),
            ("manual_maintenance.png", "Code đổi thì test phải sửa theo, nên dễ bị bỏ qua")]
    for i, (img, cap) in enumerate(hard):
        x = L + i * 4.1
        card(s, x, 1.4, 3.93, 3.55, None, name=f"Khó khăn viết tay {i + 1}")
        pic = s.shapes.add_picture(str(FIG / img), Inches(x + 0.115), Inches(1.5), width=Inches(3.7))
        pic.name = f"Hình viết tay {i + 1}"
        textbox(s, x + 0.15, 3.75, 3.63, 1.15, [para(cap, size=20, align=PP_ALIGN.CENTER, after=0)],
                anchor=MSO_ANCHOR.MIDDLE, name=f"Mô tả viết tay {i + 1}")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 5.2, W, 1.35, RED, [
        para([("Giải pháp:  ", {"color": GOLD}), ("sinh unit test tự động", {})], size=30, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER, after=4),
        para("Cho mã nguồn, ra bộ test chạy được", size=22, color=WHITE, align=PP_ALIGN.CENTER, after=0)],
        margin=0.3, name="Giải pháp")

    # 8. Khó khăn và mục tiêu
    s = reg(8, content_slide(prs, "Khó khăn của sinh test tự động và mục tiêu"))
    diffs = [("difficulty_coverage_bug.png", "Coverage cao nhưng không bắt được lỗi"),
             ("difficulty_readability.png", "Test khó đọc, khó bảo trì"),
             ("difficulty_slow_unstable.png", "Chậm và không ổn định")]
    for i, (img, cap) in enumerate(diffs):
        x = L + i * 4.1
        card(s, x, 1.4, 3.93, 3.0, None, name=f"Khó khăn {i + 1}")
        pic = s.shapes.add_picture(str(FIG / img), Inches(x + 0.115), Inches(1.45), width=Inches(3.7))
        pic.name = f"Hình khó khăn {i + 1}"
        pic.height = Inches(2.2)
        textbox(s, x + 0.15, 3.65, 3.63, 0.7, [para(cap, size=20, align=PP_ALIGN.CENTER, after=0)],
                anchor=MSO_ANCHOR.MIDDLE, name=f"Mô tả khó khăn {i + 1}")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 4.7, W, 1.85, RED, [
        para("Mục tiêu", size=22, bold=True, color=GOLD, after=6),
        para("Đánh giá LLM có giải quyết được các khó khăn này không, "
             "và LLM gặp khó khăn gì khi dùng trong thực tế", size=24, color=WHITE, after=0)],
        margin=0.3, name="Mục tiêu")

    # 9. Chuyển phần
    reg(9, divider_slide(prs, "Khảo sát phương pháp"))

    # 10. Các hướng sinh unit test tự động
    s = reg(10, content_slide(prs, "Các hướng sinh unit test tự động"))
    table(s, L, 1.45, [2.6, 4.2, 5.33], [
        ["Hướng", "Ví dụ", "Ý tưởng"],
        ["Ngẫu nhiên", "Randoop (Java)", "Sinh ngẫu nhiên chuỗi lời gọi, giữ chuỗi chạy được"],
        ["Tìm kiếm tiến hóa", "EvoSuite (Java), Pynguin (Python)", "Tối ưu để phủ càng nhiều nhánh càng tốt"],
        ["LLM", "CodaMosa, ChatUniTest, CoverUp", "Mô hình đọc mã nguồn rồi viết test, lặp theo phản hồi"]],
        row_h=1.0, header_h=0.65, size=20, bold_first_col=True, name="Bảng các hướng")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 5.2, W, 1.35, RED, [
        para("Nhóm chọn so sánh", size=22, bold=True, color=GOLD, after=4),
        para("Pynguin (tìm kiếm, cho Python) và LLM Claude Haiku 5.5", size=26, bold=True, color=WHITE, after=0)],
        margin=0.3, name="Lựa chọn của nhóm")

    # 11. Pynguin
    s = reg(11, content_slide(prs, "Pynguin: sinh test bằng tìm kiếm tiến hóa"))
    picture(s, FIG / "method_pynguin.png", 12.1, 1.3, x=L, name="Thuật toán Pynguin")
    for i, (lab, txt) in enumerate([("Ưu  ", "Miễn phí, chạy trên máy, coverage cao"),
                                    ("Nhược  ", "Test khó đọc, bắt lỗi yếu")]):
        card(s, L + i * 6.17, 5.55, 5.96, 1.0, [para([(lab, {"bold": True, "color": RED}), (txt, {})],
                                                    size=20, after=0)], anchor=MSO_ANCHOR.MIDDLE, name=lab.strip())

    # 12. LLM
    s = reg(12, content_slide(prs, "LLM: đọc hiểu mã nguồn để viết test"))
    picture(s, FIG / "method_llm.png", 12.1, 1.6, x=L, name="Cách LLM sinh test")
    for i, (lab, txt) in enumerate([("Ưu  ", "Hiểu ý nghĩa hàm, test dễ đọc"),
                                    ("Nhược  ", "Test có thể lỗi, tốn chi phí API")]):
        card(s, L + i * 6.17, 5.55, 5.96, 1.0, [para([(lab, {"bold": True, "color": RED}), (txt, {})],
                                                    size=20, after=0)], anchor=MSO_ANCHOR.MIDDLE, name=lab.strip())

    # 13. Dữ liệu và chỉ số
    s = reg(13, content_slide(prs, "Dữ liệu và chỉ số đánh giá"))
    card(s, L, 1.4, 5.5, 5.1, [
        para("Dữ liệu", size=28, bold=True, color=RED, after=10),
        para("8 module của 4 thư viện Python mã nguồn mở", size=22, after=18),
        para("python-string-utils", size=22, font="Consolas", after=8),
        para("flutils", size=22, font="Consolas", after=8),
        para("toolz", size=22, font="Consolas", after=8),
        para("boltons", size=22, font="Consolas", after=0)], name="Dữ liệu")
    card(s, 6.3, 1.4, 6.43, 5.1, None, name="Chỉ số")
    textbox(s, 6.55, 1.5, 5.9, 0.6, [para("Chỉ số", size=28, bold=True, color=RED, after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Tiêu đề chỉ số")
    for i, (img, lab, frm) in enumerate([
            ("metric_line.png", "Line coverage", "dòng được chạy / tổng số dòng"),
            ("metric_branch.png", "Branch coverage", "nhánh được chạy / tổng số nhánh"),
            ("metric_mutation.png", "Mutation score", "mutant bị phát hiện / tổng số mutant")]):
        y = 2.2 + i * 1.4
        pic = s.shapes.add_picture(str(FIG / img), Inches(6.5), Inches(y), width=Inches(2.4))
        pic.name = f"Hình {lab}"
        textbox(s, 9.05, y, 3.6, 1.25, [para(lab, size=24, bold=True, after=2),
                                         para(frm, size=16, color=GREY, after=0)],
                anchor=MSO_ANCHOR.MIDDLE, name=lab)

    # 14. Baseline Pynguin
    s = reg(14, content_slide(prs, "Baseline Pynguin: coverage cao, kiểm tra yếu"))
    stats = [("94,6%", "Line", False), ("89,1%", "Branch", False), ("56,9%", "Mutation", True)]
    for i, (v, lab, hi) in enumerate(stats):
        y = 1.5 + i * 1.62
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, y, 4.2, 1.42, RED if hi else CARD, [
            para(v, size=44, bold=True, color=WHITE if hi else RED, after=0),
            para(lab, size=20, color=WHITE if hi else GREY, after=0)],
            margin=0.3, name=f"Chỉ số {lab}")
    code_block(s, 5.1, 1.5, 7.63, 3.3, [
        "def test_1():",
        '    var_0 = "\\\\uK]!p^"',
        '    var_1 = strutils_.underscore_to_camel(text="s")',
        '    assert var_1 == "s"'], size=18, name="Test Pynguin")
    textbox(s, 5.1, 5.1, 7.63, 1.0, [
        para([("Tên test ", {}), ("test_N", {"font": "Consolas", "bold": True, "color": RED}),
              (", biến ", {}), ("var_N", {"font": "Consolas", "bold": True, "color": RED})],
             size=24, after=0)], name="Chú thích")

    # 15. Chuyển phần
    reg(15, divider_slide(prs, "Cài đặt, thử nghiệm và kết quả"))

    # 16. Pipeline
    s = reg(16, content_slide(prs, "Pipeline LLM"))
    picture(s, FIG / "pipeline.png", 12.0, 1.55, name="Pipeline 4 giai đoạn")
    textbox(s, L, 5.5, W, 0.8, [
        para("Claude Haiku 5.5 · effort medium · 3 lần lặp", size=28, bold=True, color=RED,
             align=PP_ALIGN.CENTER, after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Cấu hình")

    # 17. Test LLM có lỗi
    s = reg(17, content_slide(prs, "Khó khăn mới: test do LLM sinh có lỗi"))
    card(s, L, 1.5, 4.6, 3.4, [
        para("2 / 24", size=66, bold=True, color=RED, after=0),
        para("file test bị mất hoàn toàn vì lỗi cú pháp (8,3%)", size=22, after=8),
        para("Còn lại chỉ 21 / 4575 test fail ngay (0,5%)", size=18, color=GREY, after=0)],
        anchor=MSO_ANCHOR.MIDDLE, name="Tỉ lệ fail")
    textbox(s, 5.5, 1.5, 7.23, 0.6, [para("2 lỗi cú pháp, mất cả file", size=26, bold=True, color=RED, after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Nhãn lỗi")
    code_block(s, 5.5, 2.2, 7.23, 1.2, [
        "def test_accumulate_passes_(accumulated,",
        "        element)_order():"], size=18, name="Lỗi cú pháp 1")
    textbox(s, 5.5, 3.4, 7.23, 0.4, [para("Lỗi 1: tên hàm bị chèn tham số vào giữa", size=16, color=GREY, after=0)],
            name="Chú thích lỗi 1")
    code_block(s, 5.5, 3.85, 7.23, 0.65, ["</br>"], size=18, name="Lỗi cú pháp 2")
    textbox(s, 5.5, 4.5, 7.23, 0.4, [para("Lỗi 2: model chèn thẻ HTML thừa vào file test", size=16, color=GREY, after=0)],
            name="Chú thích lỗi 2")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 5.25, W, 1.0, RED, [
        para("→  Chạy test, đưa lỗi lại cho model sửa", size=28, bold=True, color=WHITE, after=0)],
        margin=0.3, name="Cách xử lý")

    # 18. Kết quả tổng hợp
    s = reg(18, content_slide(prs, "Kết quả tổng hợp"))
    column_chart(s, L, 1.3, W, 4.9,
                 ["Pynguin", "LLM zero-shot", "LLM + sửa lỗi", "LLM + coverage", "LLM đầy đủ*"],
                 [("Line coverage (%)", (94.6, 91.3, 99.7, 100.0, 100.0)),
                  ("Branch coverage (%)", (89.1, 90.4, 98.7, 100.0, 100.0)),
                  ("Mutation score (%)", (56.9, 82.2, 90.3, 90.8, 94.2))],
                 (RED, GOLD, GREY), name="Biểu đồ kết quả tổng hợp")
    textbox(s, L, 6.2, W, 0.45, [para("* Giai đoạn này model đã xem các mutant dùng để chấm điểm, "
                                       "không dùng để so sánh với Pynguin", size=16, color=GREY, after=0)],
            name="Chú thích biểu đồ")

    # 19. Từng vòng phản hồi
    s = reg(19, content_slide(prs, "Mỗi vòng phản hồi đóng góp gì"))
    cells = [
        ("Sửa lỗi", "Cứu 2 file hỏng, không tăng chất lượng trung bình", False),
        ("Coverage", "Line, branch lên 100%", False),
        ("Đầy đủ", "94,2%, không dùng để so với Pynguin", False),
        ("So sánh công bằng", "90,8% so với 56,9% (Wilcoxon, 8 module, p = 0,0078)", True)]
    for i, (h, t, hi) in enumerate(cells):
        y = 1.4 + i * 1.3
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, y, 5.4, 1.2, RED if hi else CARD, [
            para(h, size=20, bold=True, color=GOLD if hi else RED, after=2),
            para(t, size=17, color=WHITE if hi else DARK, after=0)],
            margin=0.2, name=h)
    cd = CategoryChartData()
    cd.categories = ["zero-shot", "+ sửa lỗi", "+ coverage", "đầy đủ"]
    cd.add_series("24 lượt (gồm 2 file hỏng)", (82.2, 90.3, 90.8, 94.2))
    cd.add_series("22 lượt (bỏ 2 file hỏng)", (89.6, 89.8, 90.4, 93.8))
    cd.add_series("Pynguin", (56.9, 56.9, 56.9, 56.9))
    gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(6.25), Inches(1.4), Inches(6.5), Inches(5.1), cd)
    gf.name = "Mutation score theo giai đoạn"
    ch = gf.chart
    ch.has_title = True
    ch.chart_title.text_frame.text = "Mutation score (%)"
    tr = ch.chart_title.text_frame.paragraphs[0].runs[0]
    tr.font.size, tr.font.bold, tr.font.name, tr.font.color.rgb = Pt(16), True, FONT, DARK
    ch.font.name, ch.font.size = FONT, Pt(14)
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(14)
    va = ch.value_axis
    va.minimum_scale, va.maximum_scale, va.major_unit = 50, 100, 10
    va.tick_labels.font.size = Pt(14)
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE1, 0xE3, 0xE6)
    va.format.line.fill.background()
    ch.category_axis.tick_labels.font.size = Pt(14)
    for ser, color, pos, dash in zip(ch.plots[0].series, (RED, GOLD, GREY),
                                     (XL_LABEL_POSITION.ABOVE, XL_LABEL_POSITION.BELOW, None),
                                     (None, None, MSO_LINE.DASH)):
        ser.smooth = False
        ser.format.line.color.rgb = color
        ser.format.line.width = Pt(3)
        if dash:
            ser.format.line.dash_style = dash
        ser.marker.style = XL_MARKER_STYLE.CIRCLE
        ser.marker.size = 9
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = color
        ser.marker.format.line.color.rgb = color
        if pos:
            dl = ser.data_labels
            dl.show_value = True
            dl.position = pos
            dl.number_format = "0.0"
            dl.number_format_is_linked = False
            dl.font.size = Pt(13)
            dl.font.color.rgb = color

    # 20. Chi phí, thời gian, độ ổn định
    s = reg(20, content_slide(prs, "Chi phí, thời gian, độ ổn định"))
    table(s, L, 1.6, [5.2, 3.4, 3.53], [
        ["Chỉ số", "Pynguin", "LLM (+ coverage)"],
        ["Thời gian / module *", "370 s", "163 s"],
        ["Số test / module", "45", "221"],
        ["Độ lệch chuẩn mutation (3 lần)", "7,3", "1,1"],
        ["Chi phí / module **", "0", "0,026 USD"]],
        row_h=0.8, header_h=0.7, size=22, bold_first_col=True,
        align_cols={1: PP_ALIGN.CENTER, 2: PP_ALIGN.CENTER}, name="Bảng chi phí")
    textbox(s, L, 5.55, W, 1.15, [
        para("* Đo trên cùng một máy có tải song song, chỉ để tham khảo.", size=16, color=GREY, after=3),
        para("** Giá niêm yết quy đổi; thực tế chạy bằng gói thuê bao.", size=16, color=GREY, after=3),
        para("LLM zero-shot kém ổn định hơn: độ lệch chuẩn mutation 8,3 điểm.", size=16, color=GREY, after=0)],
        name="Chú thích bảng")

    # 21. Oracle
    s = reg(21, content_slide(prs, "Khó khăn lớn nhất: oracle"))
    column_chart(s, L, 1.3, 8.4, 4.75,
                 ["Pynguin (n = 20)", "LLM tin vào code (n = 60)", "LLM tin vào tài liệu (n = 60)"],
                 [("Phát hiện bug (%)", (0.0, 6.7, 91.7)),
                  ("Hợp thức hóa bug (%)", (70.0, 88.3, 0.0)),
                  ("Không chạm tới (%)", (30.0, 5.0, 8.3))],
                 (RGBColor(0x1E, 0x8E, 0x3E), RED, GREY), stacked=True, fmt="0.0;;;",
                 name="Số phận của bug")
    textbox(s, L, 6.1, 8.4, 0.55, [para("Pynguin phát hiện 0% là do thiết kế: assert lấy từ chính kết quả chạy code",
                                        size=16, color=GREY, after=0)], name="Chú thích biểu đồ")
    card(s, 9.2, 1.4, 3.53, 5.1, None, name="Hợp thức hóa")
    pic = s.shapes.add_picture(str(FIG / "oracle_validates_bug.png"), Inches(9.28), Inches(1.5), width=Inches(3.4))
    pic.name = "Test khóa chặt bug"
    textbox(s, 9.35, 4.75, 3.33, 1.6, [
        para("20 bug một dòng cài vào 5 module", size=22, bold=True, color=RED, align=PP_ALIGN.CENTER, after=0)],
        anchor=MSO_ANCHOR.MIDDLE, name="Số bug")

    # 22. Ví dụ hợp thức hóa
    s = reg(22, content_slide(prs, "Ví dụ: test hợp thức hóa bug"))
    textbox(s, L, 1.3, W, 0.6, [para([
        ("is_full_string", {"font": "Consolas", "bold": True, "color": RED}),
        (" bị đổi ", {}), ("and", {"font": "Consolas", "bold": True}),
        (" thành ", {}), ("or", {"font": "Consolas", "bold": True})], size=26, after=0)],
        anchor=MSO_ANCHOR.MIDDLE, name="Mô tả bug")
    textbox(s, L, 2.0, W, 0.45, [para("Tin vào code", size=22, bold=True, color=RED, after=0)], name="Nhãn 1")
    code_block(s, L, 2.45, W, 1.2, [
        "def test_is_full_string_true_for_empty_string_due_to_short_circuit():",
        "    assert is_full_string('') is True"], size=18, name="Test tin vào code")
    textbox(s, L, 3.85, W, 0.45, [para("Tin vào tài liệu", size=22, bold=True, color=RED, after=0)], name="Nhãn 2")
    code_block(s, L, 4.3, W, 1.75, [
        '@pytest.mark.parametrize("value", ["", " ", "\\t\\n", None, 123])',
        "def test_is_full_string_false_for_empty_blank_or_non_string(value):",
        "    assert is_full_string(value) is False"], size=18, name="Test tin vào tài liệu")

    # 23. Hành trình
    s = reg(23, content_slide(prs, "Hành trình: khó khăn → insight"))
    picture(s, FIG / "story.png", 11.0, 1.4, name="Khó khăn, cách xử lý, kết quả")

    # 24. Tự động hóa và tốc độ
    s = reg(24, content_slide(prs, "Tự động hóa và tốc độ"))
    table(s, L, 1.35, [5.4, 3.3, 3.43], [
        ["Đo tuần tự, 8 module", "Pynguin", "AI + coverage"],
        ["Thời gian / module", "362 s", "171 s"],
        ["Mutation score", "57,0%", "90,9%"],
        ["Số test / module", "45", "201"],
        ["Đạt line ≥ 90% và mutation ≥ 80%", "1 / 8 module", "7 / 8 module"]],
        row_h=0.62, header_h=0.62, size=20, bold_first_col=True,
        align_cols={1: PP_ALIGN.CENTER, 2: PP_ALIGN.CENTER}, name="Bảng tốc độ")
    textbox(s, L, 4.65, W, 2.0, [
        para("Thời gian sinh giảm 53% (khoảng tin cậy 95%: 36–63%)", size=22, bold=True, color=RED, after=6),
        para("99,6% test vượt cổng ngay lần đầu; lỗi ban đầu từ 37 về 0 sau tự sửa", size=20, after=6),
        para("46% test chưa được xác nhận tự động, cần người ký duyệt", size=20, after=6),
        para("Viết tay 201 test: 7–34 giờ (ước lượng theo giả định 2–10 phút/test, không phải số đo)",
             size=16, color=GREY, after=0)], name="Kết luận tốc độ")

    # 25. Độ chính xác
    s = reg(25, content_slide(prs, "Độ chính xác: tùy cách ra lệnh"))
    picture(s, FIG_V3 / "bug_theo_cach_ra_lenh.png", 9.4, 1.3, x=L, name="Bug theo cách ra lệnh")
    card(s, 10.2, 1.4, 2.6, 4.5, [
        para("92%", size=44, bold=True, color=RED, after=0),
        para("khi tin tài liệu", size=18, after=10),
        para("5%", size=44, bold=True, color=RED, after=0),
        para("khi tin code", size=18, after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Hai con số")
    textbox(s, L, 6.1, W, 0.5, [para("68 bug một dòng, 8 module; kiểu TDD chỉ thấy tài liệu: 72%", size=16, color=GREY, after=0)],
            name="Chú thích")

    # 26. Nếu tài liệu sai
    s = reg(26, content_slide(prs, "Nếu tài liệu sai thì sao?"))
    column_chart(s, L, 1.3, 7.4, 4.7, ["Sai 0% hàm", "Sai 25% hàm", "Sai 50% hàm"],
                 [("Phát hiện bug (%)", (72.1, 57.4, 41.2))], (RED,), name="Độ nhạy với tài liệu sai").chart.has_legend = False
    card(s, 8.9, 1.4, 3.83, 4.6, [
        para("Mỗi 25% hàm sai tài liệu, phát hiện giảm khoảng 15 điểm", size=20, bold=True, color=RED, after=10),
        para("Không bug nào bị hợp thức hóa (0%)", size=18, after=8),
        para("Báo động giả vẫn khoảng 1%", size=18, after=8),
        para("92% là cận trên khi tài liệu đúng và đủ", size=18, after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Nhận xét")

    # 27. Kiểm soát AI
    s = reg(27, content_slide(prs, "Kiểm soát AI có trách nhiệm"))
    table(s, L, 1.35, [2.3, 4.9], [
        ["Lớp", "Việc làm"],
        ["Dữ liệu vào", "Quét bí mật trước khi gửi"],
        ["Hộp cát", "Chạy test trong tiến trình giới hạn"],
        ["Phân tích tĩnh", "Chặn lệnh hệ thống, mạng, xóa file"],
        ["Cổng chất lượng", "Test chập chờn, không kiểm tra, trùng"],
        ["Rà soát tự động", "Model chỉ đọc tài liệu; phần ngờ vực bị cách ly"],
        ["Truy vết", "Ghi model, prompt, ngày vào file test"]],
        row_h=0.62, header_h=0.6, size=18, bold_first_col=True, name="Bảng kiểm soát")
    card(s, 8.1, 1.4, 4.63, 4.7, [
        para("32 / 32", size=40, bold=True, color=RED, after=0),
        para("test xấu bị chặn", size=18, after=8),
        para("0 / 2", size=40, bold=True, color=RED, after=0),
        para("test tốt bị chặn nhầm", size=18, after=8),
        para("0", size=40, bold=True, color=RED, after=0),
        para("thao tác nguy hiểm do AI sinh", size=18, after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Số liệu kiểm soát")

    # 28. Ưu và nhược
    s = reg(28, content_slide(prs, "Ưu và nhược của LLM sinh unit test"))
    table(s, L, 1.5, [6.0, 6.13], [
        ["Ưu", "Nhược"],
        ["Mutation score cao (90,9% so với 57,0%)", "Test có thể lỗi, mất cả file"],
        ["Test dễ đọc", "Test hợp thức hóa bug"],
        ["Ổn định hơn sau vòng sửa lỗi", "Nhiều test cần duyệt"],
        ["Nhanh hơn 53% (đo tuần tự)", "Mã gửi ra ngoài, test chạy không sandbox"]],
        row_h=1.0, header_h=0.7, size=22, name="Bảng ưu nhược")

    # 29. Kết luận
    s = reg(29, content_slide(prs, "Kết luận"))
    cols = [
        ("Đóng góp", ["Giảm 53% thời gian; mutation 90,9% so với 57,0%",
                      "Bắt 92% bug khi tin tài liệu, 5% khi tin code",
                      "Khung kiểm soát chặn 32/32 test xấu"], True),
        ("Hạn chế", ["8 module, 1 model, 68 bug nhân tạo", "Model có thể đã thấy 4 thư viện",
                     "Tài liệu sai 50%: còn bắt 41%"], False),
        ("Hướng phát triển", ["Thêm dự án và bug thật", "Người duyệt 46% test chưa xác nhận tự động; sandbox container"], False)]
    for i, (h, bl, hi) in enumerate(cols):
        x = L + i * 4.1
        paras = [para(h, size=26, bold=True, color=GOLD if hi else RED, after=12)]
        paras += [para(b, size=18, color=WHITE if hi else DARK, bullet=True, after=8) for b in bl]
        card(s, x, 1.5, 3.93, 4.3, paras, fill=RED if hi else CARD, name=h)

    # 30. Hỏi đáp
    s = reg(30, prs.slides.add_slide(prs.slide_layouts[LAYOUT_END]))
    textbox(s, 6.13, 2.45, 6.7, 2.6, [para("Cảm ơn thầy cô đã lắng nghe", size=48, bold=True, color=RED, after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Cảm ơn")
    add_slide_number(s)

    for n, text in notes.items():
        if n in slides and text:
            slides[n].notes_slide.notes_text_frame.text = text

    prs.save(str(out))
    print("Saved", out, "-", len(prs.slides), "slides")


if __name__ == "__main__":
    tpl = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_TEMPLATE
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    build(tpl, dst)
