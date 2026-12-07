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


def approach_body(slide, example, img, pros, cons, pic_h):
    """Slide mô tả một hướng: công cụ ví dụ, hình minh họa, ưu và nhược."""
    textbox(slide, L, 1.22, W, 0.4, [para(example, size=16, color=GREY, after=0)], name="Công cụ ví dụ")
    pic = slide.shapes.add_picture(str(FIG / img), Inches(L), Inches(1.62), width=Inches(12.1))
    pic.height = Inches(pic_h)
    pic.name = "Hình minh họa"
    for i, (lab, items) in enumerate([("Ưu", pros), ("Nhược", cons)]):
        paras = [para(lab, size=18, bold=True, color=RED, after=2)]
        paras += [para(t, size=16, bullet=True, after=2) for t in items]
        card(slide, L + i * 6.17, 5.46, 5.96, 1.2, paras, margin=0.18, name=lab)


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
    for m in re.finditer(r"^## Slide (\d+)\.[^\n]*\n(.*?)(?=^---$|\Z)", text, flags=re.S | re.M):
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
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 1.35, W, 1.05, RED, [
        para("Đoạn code nhỏ kiểm tra từng hàm riêng lẻ, chạy lại sau mỗi lần sửa code", size=24, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER, after=0)], margin=0.3, name="Định nghĩa")
    picture(s, FIG / "unit_test_definition.png", 12.1, 2.65, x=L, name="Ví dụ unit test")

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
    overview = [("overview_random.png", "Ngẫu nhiên", "Randoop (Java)"),
                ("overview_search.png", "Evolutionary search", "EvoSuite (Java), Pynguin (Python)"),
                ("overview_llm.png", "LLM", "CodaMosa, ChatUniTest, CoverUp")]
    for i, (img, name, ex) in enumerate(overview):
        x = L + i * 4.1
        card(s, x, 1.4, 3.93, 3.55, None, name=name)
        pic = s.shapes.add_picture(str(FIG / img), Inches(x + 0.115), Inches(1.45), width=Inches(3.7))
        pic.name = f"Hình {name}"
        textbox(s, x + 0.15, 3.7, 3.63, 0.5, [para(name, size=24, bold=True, color=RED, align=PP_ALIGN.CENTER,
                                                    after=0)], anchor=MSO_ANCHOR.MIDDLE, name=f"Tên {name}")
        textbox(s, x + 0.15, 4.2, 3.63, 0.65, [para(ex, size=17, color=GREY, align=PP_ALIGN.CENTER, after=0)],
                name=f"Ví dụ {name}")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 5.2, W, 1.35, RED, [
        para("Nhóm chọn so sánh", size=22, bold=True, color=GOLD, after=4),
        para("Pynguin (tìm kiếm, cho Python) và LLM Claude Haiku 5.5", size=26, bold=True, color=WHITE, after=0)],
        margin=0.3, name="Lựa chọn của nhóm")

    # 11. Ngẫu nhiên
    s = reg(11, content_slide(prs, "Ngẫu nhiên: ghép chuỗi lời gọi, giữ chuỗi chạy được"))
    approach_body(s, "Ví dụ: Randoop (Java)", "method_random.png",
                  ["Đơn giản, nhanh", "Không cần hiểu mã nguồn"],
                  ["Không biết nhánh chưa phủ", "Bug bị coi là đúng"], 3.6)

    # 12. Evolutionary search
    s = reg(12, content_slide(prs, "Evolutionary search: tối ưu để phủ nhánh"))
    approach_body(s, "Ví dụ: EvoSuite (Java), Pynguin (Python)", "method_pynguin.png",
                  ["Nhắm tới nhánh chưa phủ", "Miễn phí, chạy trên máy"],
                  ["Kiểm tra yếu: assert từ kết quả chạy", "Test khó đọc, đổi theo seed"], 3.8)

    # 13. LLM
    s = reg(13, content_slide(prs, "LLM: đọc hiểu mã nguồn để viết test"))
    approach_body(s, "Ví dụ: CodaMosa, ChatUniTest, CoverUp", "method_llm.png",
                  ["Hiểu ý nghĩa hàm, test dễ đọc", "Chọn boundary value có chủ đích"],
                  ["Test có thể sai cú pháp, sai kỳ vọng", "Tốn chi phí API, mã gửi ra ngoài"], 3.6)

    # 14. Dữ liệu và chỉ số
    s = reg(14, content_slide(prs, "Dữ liệu và chỉ số đánh giá"))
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
            ("metric_mutation.png", "Mutation score", "mutant bị kill / tổng số mutant")]):
        y = 2.2 + i * 1.4
        pic = s.shapes.add_picture(str(FIG / img), Inches(6.5), Inches(y), width=Inches(2.4))
        pic.name = f"Hình {lab}"
        textbox(s, 9.05, y, 3.6, 1.25, [para(lab, size=24, bold=True, after=2),
                                         para(frm, size=16, color=GREY, after=0)],
                anchor=MSO_ANCHOR.MIDDLE, name=lab)

    # 15. Chuyển phần
    reg(15, divider_slide(prs, "Cài đặt, thử nghiệm và kết quả"))

    # 16. Phương pháp naive
    s = reg(16, content_slide(prs, "Phương pháp naive: đưa code cho LLM"))
    textbox(s, L, 1.12, W, 0.35, [para("Còn gọi là zero-shot", size=16, color=GREY, after=0)], name="Tên khác")
    picture(s, FIG / "method_naive.png", 12.1, 1.5, x=L, name="Phương pháp naive")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, L, 5.35, W, 1.0, RED, [
        para("Một lần gọi, không kiểm tra, dùng luôn kết quả", size=28, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER, after=0)], margin=0.3, name="Tóm tắt")

    # 17. Test LLM có lỗi
    s = reg(17, content_slide(prs, "Khó khăn mới: test do LLM sinh có lỗi"))
    textbox(s, L, 1.12, W, 0.35, [para("Kết quả của phương pháp naive (zero-shot)", size=16, color=GREY, after=0)],
            name="Nguồn kết quả")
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
        para("Không dùng thẳng đầu ra của LLM mà không chạy kiểm tra", size=26, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER, after=0)],
        margin=0.3, name="Bài học")


    # 18. Pipeline
    s = reg(18, content_slide(prs, "Pipeline LLM"))
    textbox(s, L, 1.12, W, 0.35, [para("Giai đoạn 1 là phương pháp naive; giai đoạn + Sửa lỗi chữa các lỗi vừa thấy", size=16, color=GREY,
                                       after=0)], name="Liên hệ slide trước")
    picture(s, FIG / "pipeline.png", 12.1, 1.5, x=L, name="Pipeline 4 giai đoạn")
    textbox(s, L, 5.5, W, 0.8, [
        para("Claude Haiku 5.5 · effort medium · 3 lần lặp", size=26, bold=True, color=RED,
             align=PP_ALIGN.CENTER, after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Cấu hình")


    # 19. Kết quả tổng hợp
    s = reg(19, content_slide(prs, "Kết quả tổng hợp"))
    column_chart(s, L, 1.3, W, 4.55,
                 ["Pynguin", "LLM zero-shot", "LLM + sửa lỗi", "LLM + coverage", "LLM đầy đủ"],
                 [("Line coverage (%)", (94.6, 91.3, 99.7, 100.0, 100.0)),
                  ("Branch coverage (%)", (89.1, 90.4, 98.7, 100.0, 100.0)),
                  ("Mutation score (%)", (56.9, 82.2, 90.3, 90.8, 94.2))],
                 (RED, GOLD, GREY), name="Biểu đồ kết quả tổng hợp")
    textbox(s, L, 5.9, W, 0.5, [
        para("Chạy song song trên cùng một máy", size=16, color=GREY, after=0)],
            name="Chú thích biểu đồ")

    # 20. Từng vòng phản hồi
    s = reg(20, content_slide(prs, "Mỗi vòng phản hồi đóng góp gì"))
    cells = [
        ("Sửa lỗi", "Cứu 2 file hỏng; mutation score chỉ tăng 0,2 điểm trên 22 lượt còn lại", False),
        ("Coverage", "Line, branch lên 100%", False),
        ("Đầy đủ", "Mutation score lên 94,2%", False),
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

    # 21. Tự động hóa và tốc độ
    s = reg(21, content_slide(prs, "Tự động hóa và tốc độ"))
    table(s, L, 1.35, [5.4, 3.3, 3.43], [
        ["Chạy tuần tự, 8 module", "Pynguin", "AI + coverage"],
        ["Thời gian / module", "362 s", "171 s"],
        ["Mutation score", "57,0%", "90,9%"],
        ["Số test / module", "45", "201"],
        ["Đạt line ≥ 90% và mutation ≥ 80%", "1 / 8 module", "7 / 8 module"]],
        row_h=0.62, header_h=0.62, size=20, bold_first_col=True,
        align_cols={1: PP_ALIGN.CENTER, 2: PP_ALIGN.CENTER}, name="Bảng tốc độ")
    # mỗi kết luận cùng một khuôn: Nhãn: số chính (ghi chú)
    findings = [("Tốc độ", "giảm 53% thời gian sinh", "(362 s → 171 s mỗi module)"),
                ("Tự động hóa", "99,6% test pass gate ngay lần đầu", "(87,6% nếu tính 2 file bị mất)"),
                ("Tự phục hồi", "lỗi từ 37 về 0", "(sau vòng sửa lỗi)")]
    textbox(s, L, 4.6, W, 2.1, [
        para([(f"{lab}:  ", {"bold": True, "color": RED}), (val, {"bold": True}),
              ("  " + note if note else "", {"color": GREY, "size": 18})], size=22, after=8)
        for lab, val, note in findings], name="Kết luận tốc độ")

    # 22. Ví dụ enshrine
    s = reg(22, content_slide(prs, "Oracle: test enshrine bug"))
    code_block(s, L, 1.2, W, 1.85, [
        "def is_full_string(input_string: Any) -> bool:",
        '    """',
        "    Check if a string is not empty (it must contains at least one non space character).",
        "    >>> is_full_string('') # returns false",
        "    >>> is_full_string(' ') # returns false",
        "    >>> is_full_string('hello') # returns true",
        "    ...",
        '    """'], size=12, name="Hàm gốc và docstring")
    diff_fill_red, diff_fill_green = RGBColor(0xFB, 0xD5, 0xD5), RGBColor(0xD5, 0xF0, 0xE3)
    shape(s, MSO_SHAPE.RECTANGLE, L, 3.1, W, 0.34, diff_fill_red, [
        para("-   return is_string(input_string) and input_string.strip() != ''", size=13, color=RED,
             font="Consolas", after=0)], margin=0.25, name="Code gốc")
    shape(s, MSO_SHAPE.RECTANGLE, L, 3.47, W, 0.34, diff_fill_green, [
        para("+   return is_string(input_string) or  input_string.strip() != ''", size=13,
             color=RGBColor(0x00, 0x7A, 0x5A), font="Consolas", after=0)], margin=0.25, name="Code đã cài bug")
    textbox(s, L, 3.92, 3.6, 0.45, [para("Tin vào code", size=22, bold=True, color=RED, after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Nhãn 1")
    textbox(s, 3.9, 3.92, 8.8, 0.45, [para("→ pass trên code có bug: enshrine bug", size=18, bold=True, color=RED,
                                           after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Kết quả 1")
    code_block(s, L, 4.37, W, 0.7, [
        "def test_is_full_string_true_for_empty_string_due_to_short_circuit():",
        "    assert is_full_string('') is True"], size=13, name="Test tin vào code")
    textbox(s, L, 5.12, 3.6, 0.45, [para("Tin vào tài liệu", size=22, bold=True, color=RED, after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Nhãn 2")
    textbox(s, 3.9, 5.12, 8.8, 0.45, [para("→ fail trên code có bug: phát hiện được bug", size=18, bold=True,
                                           color=RGBColor(0x00, 0x7A, 0x5A), after=0)],
            anchor=MSO_ANCHOR.MIDDLE, name="Kết quả 2")
    code_block(s, L, 5.57, W, 1.0, [
        '@pytest.mark.parametrize("value", ["", " ", "\\t\\n", None, 123])',
        "def test_is_full_string_false_for_empty_blank_or_non_string(value):",
        "    assert is_full_string(value) is False"], size=13, name="Test tin vào tài liệu")

    # 23. Độ chính xác
    s = reg(23, content_slide(prs, "Độ chính xác: tùy cách ra lệnh"))
    gf = column_chart(s, L, 1.25, 9.3, 3.85, ["Pynguin", "AI tin code", "AI tin tài liệu", "AI kiểu TDD"],
                      [("Detected", (0.0, 5.128, 91.667, 72.059)),
                       ("Enshrined", (72.727, 91.667, 1.282, 0.0)),
                       ("Missed", (27.273, 3.205, 7.051, 27.941))],
                      (RGBColor(0x00, 0x8A, 0x63), RED, GREY), stacked=True, fmt='[<4]"";0', name="Số phận của bug được cài")
    gf.chart.has_title = True
    gf.chart.chart_title.text_frame.text = "Số phận của bug được cài (% lượt)"
    tr = gf.chart.chart_title.text_frame.paragraphs[0].runs[0]
    tr.font.size, tr.font.bold, tr.font.name, tr.font.color.rgb = Pt(16), True, FONT, DARK
    card(s, 10.1, 1.35, 2.63, 3.65, [
        para("92%", size=40, bold=True, color=RED, after=0),
        para("khi tin tài liệu", size=18, after=10),
        para("5%", size=40, bold=True, color=RED, after=0),
        para("khi tin code", size=18, after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Hai con số")
    green = RGBColor(0x00, 0x8A, 0x63)
    textbox(s, L, 5.15, W, 1.5, [
        para([("Detected: ", {"bold": True, "color": green}),
              ("có test fail trên code có bug và pass trên code đã sửa", {})], size=15, after=2),
        para([("Enshrined: ", {"bold": True, "color": RED}),
              ("test pass trên code có bug và fail trên code đã sửa (khóa chặt hành vi sai)", {})], size=15, after=2),
        para([("Missed: ", {"bold": True, "color": GREY}),
              ("không test nào phân biệt được code có bug và code đã sửa", {})], size=15, after=6),
        para("Pynguin: 44 bug; AI: 68 bug, 8 module. Tin tài liệu: thấy cả code và tài liệu; "
             "kiểu TDD: chỉ thấy tài liệu", size=14, color=GREY, after=0)],
            name="Chú thích")

    # 24. Kiểm soát AI
    s = reg(24, content_slide(prs, "Kiểm soát AI có trách nhiệm"))
    table(s, L, 1.3, [2.75, 1.95, 3.5], [
        ["Rủi ro của AI", "Lớp", "Việc làm"],
        ["Lộ khóa, token khi gửi mã ra ngoài", "Dữ liệu vào", "Quét bí mật trước khi gửi"],
        ["Test AI chạy trên máy thật gây hại", "Sandbox", "Restricted process, không phải container"],
        ["Test chứa thao tác nguy hiểm", "Static analysis", "Chặn lệnh hệ thống, mạng, xóa file"],
        ["Test chất lượng thấp lọt vào bộ chính thức", "Quality gate", "Loại flaky test, test không kiểm tra, test trùng"],
        ["Assert sai, enshrine bug", "Automated review", "Model (LLM) chỉ đọc tài liệu; phần ngờ vực bị quarantine"],
        ["Không biết test nào do AI viết", "Provenance", "Ghi model, prompt, ngày vào file test"]],
        row_h=0.64, header_h=0.5, size=15, bold_first_col=False, name="Bảng kiểm soát")
    card(s, 9.0, 1.35, 3.73, 4.9, [
        para("32 / 32", size=30, bold=True, color=RED, after=0),
        para("test xấu bị chặn, sau khi vá 4 ca lọt ở lần chạy đầu", size=16, after=8),
        para("17 / 32", size=30, bold=True, color=RED, after=0),
        para("chỉ static analysis chặn được: cần nhiều lớp", size=16, after=8),
        para("0 / 2", size=30, bold=True, color=RED, after=0),
        para("test tốt bị chặn nhầm", size=16, after=8),
        para("0", size=30, bold=True, color=RED, after=0),
        para("thao tác nguy hiểm do AI sinh", size=16, after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Số liệu kiểm soát")
    textbox(s, L, 5.95, 8.2, 0.7, [para("Bộ thử 34 ca tự tạo. Mã gọi thẳng thư viện hệ thống (ctypes) lọt sandbox, "
                                        "chỉ static analysis chặn được", size=16, color=GREY, after=0)],
            name="Chú thích bộ thử")

    # 25. Ưu và nhược
    s = reg(25, content_slide(prs, "Ưu và nhược của LLM sinh unit test"))
    pros = ["Mutation score cao (90,9% so với 57,0%)", "Test dễ đọc", "Ổn định hơn sau vòng sửa lỗi",
            "Nhanh hơn 53% (đo tuần tự)"]
    cons = ["Test có thể lỗi, mất cả file", "Test enshrine bug", "Nhiều test cần duyệt",
            "Mã gửi ra ngoài, test chạy không sandbox"]
    for i, (head, items) in enumerate([("Ưu", pros), ("Nhược", cons)]):
        paras = [para(head, size=30, bold=True, color=RED, after=14)]
        paras += [para(t, size=24, bullet=True, after=14) for t in items]
        card(s, L + i * 6.17, 1.4, 5.96, 4.9, paras, margin=0.3, name=head)

    # 26. Đóng góp
    s = reg(26, content_slide(prs, "Đóng góp của đề tài"))
    contributions = [
        ("Pipeline LLM 4 giai đoạn", ": sinh ban đầu, sửa lỗi, bổ sung coverage, mutation; mỗi giai đoạn lưu bộ test riêng để đo đóng góp. ",
         "Mutation score 90,9% so với 57,0% của Pynguin"),
        ("Hệ thống đánh giá dùng chung cho LLM và Pynguin", ": cùng bước làm sạch test, cùng chỉ số coverage và mutation, có kiểm định thống kê. ",
         "8 module của 4 thư viện"),
        ("Khó khăn về test lỗi", ": sinh trực tiếp có thể làm mất cả file test vì lỗi cú pháp; vòng sửa lỗi khôi phục đủ. ",
         "2/24 file bị mất"),
        ("Khó khăn về oracle", ": cùng model và cùng code, đổi cách ra lệnh thì khả năng bắt bug thay đổi hẳn. ",
         "92% khi tin tài liệu, 5% khi tin code"),
        ("Tăng tốc", ": thời gian sinh test mỗi module giảm khi dùng pipeline. ", "Giảm 53% (362 s → 171 s)"),
        ("Khung kiểm soát AI nhiều lớp", ": chặn test nguy hiểm và test xấu bằng sandbox, static analysis, quality gate, automated review. ",
         "Chặn 32/32 test xấu")]
    textbox(s, L, 1.3, W, 5.2, [
        para([(lead, {"bold": True, "color": RED}), (detail, {}), (num, {"bold": True})], size=20, bullet=True, after=16)
        for lead, detail, num in contributions], name="Đóng góp")

    # 27. Hạn chế và hướng phát triển
    s = reg(27, content_slide(prs, "Hạn chế và hướng phát triển"))
    limits = ["Phạm vi hẹp: 8 module của 4 thư viện, một ngôn ngữ, một model",
              "Bug nhân tạo: 68 bug một dòng, ở hàm có docstring; bug thật khó hơn và code thật thường thiếu tài liệu",
              "Rò rỉ dữ liệu huấn luyện: 4 thư viện công khai, model có thể đã thấy",
              "Mutation score không loại mutant tương đương",
              "Chưa có người đánh giá độc lập; sandbox là restricted process, chưa phải container"]
    future = ["Thêm model, dự án và bug thật",
              "Người duyệt phần test chưa được xác nhận tự động",
              "Chạy test AI sinh trong container thay cho restricted process",
              "Sinh test từ đặc tả hoặc docstring để có nguồn kỳ vọng độc lập",
              "So sánh thêm với EvoSuite (Java) dùng PIT"]
    for i, (head, items) in enumerate([("Hạn chế", limits), ("Hướng phát triển", future)]):
        paras = [para(head, size=28, bold=True, color=RED, after=12)]
        paras += [para(t, size=19, bullet=True, after=10) for t in items]
        card(s, L + i * 6.17, 1.4, 5.96, 5.1, paras, margin=0.3, name=head)

    # 28. Hỏi đáp
    s = reg(28, prs.slides.add_slide(prs.slide_layouts[LAYOUT_END]))
    textbox(s, 6.13, 2.3, 6.7, 2.9, [para("Cảm ơn thầy và các bạn đã chú ý lắng nghe", size=40, bold=True,
                                          color=RED, after=0)], anchor=MSO_ANCHOR.MIDDLE, name="Cảm ơn")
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
