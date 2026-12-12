"""Builds EbikeCare_Presentation.pptx (python-pptx).

Dark night look like the web app. Every slide uses the Morph transition, and shapes
whose names start with "!!" are matched across slides, so the glowing orbs, the title
and the code card glide from one slide to the next.

Run:  python docs/presentation/build_deck.py
"""
import math
import os
import re
import textwrap

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WEB = os.path.abspath(os.path.join(REPO, "..", "e-bikerwanda"))
OUT = os.path.join(HERE, "GroupC_29273_Axel_EbikeCare_presentation.pptx")

# palette (same family as the web app)
BG = "0E0D15"
INK, INK2, INK3 = "F3F1FB", "BDB8D6", "8C87A8"
VIOLET, VIOLET_D = "B3A8F5", "7C6CF0"
GOOD, WATCH, BAD, TEAL = "5BD58A", "F0B44C", "F06459", "6FD3C7"

HEAD, BODY, MONO = "Segoe UI Semibold", "Segoe UI", "Cascadia Mono"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


# ---------- low level helpers ----------
def rgb(h):
    return RGBColor.from_string(h)


def strip_style(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def set_fill_xml(shape, xml):
    spPr = shape._element.spPr
    for tag in ("a:solidFill", "a:noFill", "a:gradFill", "a:ln"):
        for el in spPr.findall(qn(tag)):
            spPr.remove(el)
    frag = etree.fromstring(f'<root xmlns:a="{A_NS}">{xml}</root>')
    geom = spPr.find(qn("a:prstGeom"))
    idx = list(spPr).index(geom) + 1
    for i, el in enumerate(frag):
        spPr.insert(idx + i, el)


def solid(color, alpha=100):
    a = f'<a:alpha val="{int(alpha * 1000)}"/>' if alpha < 100 else ""
    return f'<a:solidFill><a:srgbClr val="{color}">{a}</a:srgbClr></a:solidFill>'


def line(color=None, alpha=100, w=0.75):
    if color is None:
        return "<a:ln><a:noFill/></a:ln>"
    a = f'<a:alpha val="{int(alpha * 1000)}"/>' if alpha < 100 else ""
    return f'<a:ln w="{int(Pt(w))}"><a:solidFill><a:srgbClr val="{color}">{a}</a:srgbClr></a:solidFill></a:ln>'


def radius(shape, r):
    """corner radius as a fraction of the short side (0..0.5)"""
    shape.adjustments[0] = r


def box(slide, x, y, w, h, fill=None, falpha=100, stroke=None, salpha=100, sw=0.75,
        shape=MSO_SHAPE.ROUNDED_RECTANGLE, r=0.08, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    strip_style(s)
    set_fill_xml(s, (solid(fill, falpha) if fill else "<a:noFill/>") + line(stroke, salpha, sw))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        radius(s, r)
    if name:
        s.name = name
    return s


def glass(slide, x, y, w, h, name=None, r=0.06, alpha=6):
    return box(slide, x, y, w, h, fill="FFFFFF", falpha=alpha, stroke="FFFFFF", salpha=14, r=r, name=name)


def text(slide, x, y, w, h, content, size=16, color=INK, font=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, name=None, spacing=None, italic=False):
    """content: str, or list of paragraphs; a paragraph is a str or a list of (text, {opts}) runs"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    fill_text(tb, content, size, color, font, bold, align, anchor, spacing, italic)
    return tb


def fill_text(shape, content, size=16, color=INK, font=BODY, bold=False, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, spacing=None, italic=False, margin=0):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(margin))
    paras = content if isinstance(content, list) else [content]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.line_spacing = spacing
        runs = para if isinstance(para, list) else [(para, {})]
        for t, o in runs:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            f.color.rgb = rgb(o.get("color", color))
        if isinstance(para, list) and para and "after" in para[0][1]:
            p.space_after = Pt(para[0][1]["after"])
    return tf


def picture(slide, path, x, y, w=None, h=None, r=0.03, name=None, border=True):
    iw, ih = Image.open(path).size
    if w and not h:
        h = w * ih / iw
    elif h and not w:
        w = h * iw / ih
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    pic.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
    geom = pic._element.spPr.find(qn("a:prstGeom"))
    av = geom.find(qn("a:avLst"))
    if av is None:
        av = etree.SubElement(geom, qn("a:avLst"))
    gd = etree.SubElement(av, qn("a:gd"))
    gd.set("name", "adj")
    gd.set("fmla", f"val {int(r * 100000)}")
    if border:
        pic.line.color.rgb = rgb("FFFFFF")
        pic.line.width = Pt(0.75)
        ln = pic._element.spPr.find(qn("a:ln"))
        clr = ln.find(qn("a:solidFill")).find(qn("a:srgbClr"))
        etree.SubElement(clr, qn("a:alpha")).set("val", "18000")
    if name:
        pic.name = name
    return pic, w, h


def arrow(slide, x1, y1, x2, y2, color=INK3, w=1.25, head=True, dash=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    if dash:
        etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
    if head:
        etree.SubElement(ln, qn("a:tailEnd")).set("type", "triangle")
    return c


# ---------- syntax colored code ----------
KW = set("""create or replace table package body function procedure return returns is as begin end if then else elsif
loop for in while exit when others exception raise declare cursor select into from where and or not null default
insert update delete values set commit rollback savepoint to trigger before after each row on of order by group join
left inner view with read only index tablespace datafile tempfile size autoextend next maxsize temporary user quota
unlimited constraint primary key foreign references unique check between generated always identity cascade
case sum count avg round min greatest abs load data infile truncate fields terminated trailing nullcols char
upper""".split())
TYPES = set("number varchar2 date %type %rowtype".split())
BUILTIN = set("raise_application_error dbms_output put_line no_data_found sql%rowcount trim".split())
TOKEN = re.compile(r"(--.*$)|('[^']*')|(\b\d+(?:\.\d+)?[MG]?\b)|(:?[A-Za-z_][\w$#%.]*)|(\s+)|(.)")


def code_runs(line, size):
    runs = []
    for m in TOKEN.finditer(line):
        com, s, n, w, sp, other = m.groups()
        t = m.group(0)
        col, it = INK2, False
        if com:
            col, it = "7D7896", True
        elif s:
            col = GOOD
        elif n:
            col = WATCH
        elif w:
            lw = w.lower()
            base = lw.split(".")[-1]
            if lw in KW:
                col = VIOLET
            elif lw in TYPES or lw.endswith("%type") or lw.endswith("%rowtype"):
                col = TEAL
            elif base in BUILTIN or lw in BUILTIN or lw.startswith("dbms_output"):
                col = "7CC4F5"
            elif lw.startswith(":new") or lw.startswith(":old"):
                col = WATCH
            elif lw.startswith("ebike_pkg") or lw.startswith("trg_") or lw.startswith("vw_") or lw.startswith("idx_"):
                col = "F5A3C7"
            else:
                col = INK
        runs.append((t, {"color": col, "italic": it, "font": MONO, "size": size}))
    return runs or [(" ", {"font": MONO, "size": size})]


def shorten(l):
    return (l.replace("C:\\APP\\MACAX\\PRODUCT\\21C\\ORADATA\\XE\\AX_PDB_29273\\", "...\\")
             .replace("C:\\Users\\macax\\Documents\\GitHub\\axel_29273_ebikeCare\\", "...\\"))


def code(slide, x, y, w, h, src, size=12, marks=(), label=None, name="!!code"):
    """src: code text; marks: 0-based line numbers to highlight"""
    card = glass(slide, x, y, w, h, name=name, r=0.04, alpha=5)
    raw = [shorten(l) for l in textwrap.dedent(src).strip("\n").split("\n")]
    pad, head = 0.24, (0.28 if label else 0)
    # wrap long lines ourselves (so highlights stay on the right rows), shrink only if the height needs it
    while True:
        cols = int((w - 2 * pad - 0.15) * 72 / (0.6 * size))
        lines, owner = [], []
        for n, l in enumerate(raw):
            indent = len(l) - len(l.lstrip()) + 4
            while len(l) > cols:
                cut = l.rfind(" ", indent, cols)
                cut = cut if cut > indent else cols
                lines.append(l[:cut]); owner.append(n)
                l = " " * indent + l[cut:].lstrip()
            lines.append(l); owner.append(n)
        if len(lines) * size * 1.32 / 72 <= h - 2 * pad - head or size <= 9.5:
            break
        size -= 0.5
    lh = size * 1.32
    fill_text(card, [code_runs(l, size) for l in lines], size=size, font=MONO, spacing=Pt(lh), margin=pad)
    card.text_frame.word_wrap = False
    card.text_frame.margin_top = Inches(pad + head)
    for i, n in enumerate(owner):
        if n in marks:
            top = y + pad + head + i * lh / 72 + 0.015
            box(slide, x + 0.1, top, w - 0.2, lh / 72, fill=VIOLET_D, falpha=22, r=0.15)
    if label:
        text(slide, x + pad, y + 0.16, w - 2 * pad, 0.3, label, size=10.5, color=INK3, font=MONO)
    return card


# ---------- slide scaffolding ----------
ORB_PATH = [  # (x, y, d) per orb, per slide index; morph glides between them
    lambda i: (-2.2 + 1.3 * math.sin(i * 0.9), -2.6 + 0.9 * math.cos(i * 0.7), 7.2),
    lambda i: (8.6 + 1.6 * math.cos(i * 0.8), 3.4 + 1.1 * math.sin(i * 1.1), 6.4),
    lambda i: (4.4 + 3.2 * math.sin(i * 0.55), 5.6 + 0.6 * math.cos(i), 4.6),
]
ORB_COLORS = [(VIOLET_D, 42), ("3FBF7F", 20), ("8E6CF0", 24)]
slide_no = 0


def orb(slide, x, y, d, color, alpha, name):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    strip_style(s)
    set_fill_xml(s, f'<a:gradFill rotWithShape="1"><a:gsLst>'
                    f'<a:gs pos="0"><a:srgbClr val="{color}"><a:alpha val="{alpha * 1000}"/></a:srgbClr></a:gs>'
                    f'<a:gs pos="55000"><a:srgbClr val="{color}"><a:alpha val="{alpha * 350}"/></a:srgbClr></a:gs>'
                    f'<a:gs pos="100000"><a:srgbClr val="{color}"><a:alpha val="0"/></a:srgbClr></a:gs>'
                    f'</a:gsLst><a:path path="circle"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path>'
                    f'</a:gradFill>' + line())
    s.name = name


def morph(slide, ms=1300):
    xml = (
        '<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
        '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
        f'<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        f'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" spd="slow" p14:dur="{ms}">'
        '<p159:morph option="byObject"/></p:transition></mc:Choice>'
        '<mc:Fallback><p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow">'
        '<p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')
    el = etree.fromstring(xml)
    root = slide._element
    clr = root.find(qn("p:clrMapOvr"))
    idx = list(root).index(clr) + 1 if clr is not None else 1
    root.insert(idx, el)


def new_slide(title=None, sub=None, notes=None):
    global slide_no
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(BG)
    for k, (f, (c, a)) in enumerate(zip(ORB_PATH, ORB_COLORS)):
        x, y, d = f(slide_no)
        orb(s, x, y, d, c, a, f"!!orb{k}")
    if title:
        text(s, 0.75, 0.55, 11.8, 0.8, title, size=34, font=HEAD, name="!!title")
    if sub:
        text(s, 0.75, 1.32, 11.8, 0.5, sub, size=16, color=INK3)
    # page number, quiet
    text(s, 12.1, 6.95, 0.6, 0.3, f"{slide_no + 1:02d}", size=10, color="5E5A78", font=MONO, align=PP_ALIGN.RIGHT)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    morph(s)
    slide_no += 1
    return s


def pill(slide, x, y, w, label, color, size=11, h=0.34, name=None):
    b = box(slide, x, y, w, h, fill=color, falpha=16, stroke=color, salpha=45, r=0.5, name=name)
    fill_text(b, label, size=size, color=color, font=MONO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return b


def dot_icon(slide, x, y, color, glyph, d=0.5):
    c = box(slide, x, y, d, d, fill=color, falpha=18, stroke=color, salpha=55, shape=MSO_SHAPE.OVAL)
    fill_text(c, glyph, size=15, color=color, font=HEAD, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return c


def src(path, a, b=None):
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        lines = f.read().split("\n")
    return "\n".join(lines[a - 1:(b or len(lines))])


WS = lambda n: os.path.join(WEB, "screenshots", n)
PS = lambda n: os.path.join(REPO, "screenshots", n)

# =====================================================================
# 1. title

def bullets(s, items, x, y, w, gap=0.8, size=17):
    for i, t in enumerate(items):
        box(s, x, y + i * gap + 0.12, 0.11, 0.11, fill=VIOLET, shape=MSO_SHAPE.OVAL)
        text(s, x + 0.35, y + i * gap, w, gap, t, size=size, color=INK2)


def fit(s, path, x, y, w, h):
    iw, ih = Image.open(path).size
    k = min(w / iw, h / ih)
    picture(s, path, x + (w - iw * k) / 2, y, w=iw * k, h=ih * k)


D = lambda *n: os.path.join(REPO, "docs", *n)

# 1 title
s = new_slide()
text(s, 0.8, 1.5, 11, 1.2, "EbikeCare", size=66, font=HEAD, name="!!title")
text(s, 0.8, 2.85, 11, 0.6, "E-bike fleet maintenance and battery health tracker", size=22, color=INK2)
text(s, 0.8, 4.2, 11, 2.2, ["Axel Shema  |  ID 29273  |  Group C (Wednesday)",
     "INSY 8311 Database Development with PL/SQL", "Instructor: Eric Maniraguha",
     "github.com/Axello47/axel_29273_ebikeCare"], size=17, color=INK3)

# 2 problem
s = new_slide("The problem")
bullets(s, ["Kigali moto-taxi cooperatives are moving to electric bikes",
            "Service history and battery swaps are kept on paper or in chat groups",
            "An overdue service or worn battery is noticed only when the bike breaks down",
            "The rider loses that day's income"], 0.9, 2.0, 11, gap=1.0, size=20)

# 3 solution
s = new_slide("The solution", "An Oracle database that records the fleet and enforces the rules itself")
bullets(s, ["Keep bikes, riders, batteries, trips and jobs in a 3NF schema",
            "Score battery health with a PL/SQL function",
            "List bikes overdue for service with a cursor",
            "Block unsafe or forbidden changes with triggers",
            "Audit every change and every denied attempt"], 0.9, 2.1, 11, gap=0.85, size=20)

# 4 data and design
s = new_slide("Data and database design", "Hugging Face, CC0, 4,500 battery records; tables in 3NF")
fit(s, D("design", "erd.png"), 0.75, 1.95, 11.8, 4.9)

# 5 business process
s = new_slide("Business process", "Service check and battery swap: rider, mechanic, manager, system")
fit(s, D("business_process", "business_process_diagram.png"), 0.75, 1.95, 11.8, 4.9)

# 6 PL/SQL
s = new_slide("PL/SQL approach", "Package ebike_pkg, plus window-function analyses")
code(s, 0.75, 2.0, 7.0, 3.0, src("plsql/packages/ebike_pkg.sql", 3, 10), size=11.5, label="ebike_pkg")
bullets(s, ["battery_health_score: how worn is it", "next_service_due: km left",
            "log_service: all or nothing", "assign_battery, record_trip",
            "list_overdue: cursor over the fleet"], 8.1, 2.1, 4.3, gap=0.75, size=15)

# 7 security
s = new_slide("Triggers, security and auditing", "Changes allowed on weekends only; never on holidays")
code(s, 0.75, 2.0, 7.0, 4.4, src("plsql/functions/02_day_rules.sql", 34, 41), size=11, label="log_attempt")
bullets(s, ["Simple triggers: trips and jobs", "Compound trigger: bikes, with row count",
            "Denied attempts stay in audit_log", "ebike_viewer can only read bikes",
            "Bind variables stop SQL injection"], 8.1, 2.1, 4.3, gap=0.85, size=15)

# 8 innovation
s = new_slide("Innovation: live web app", "Flask app on the PDB; the rules stay in PL/SQL")
fit(s, WS("01_map.png"), 0.75, 1.95, 7.6, 4.8)
fit(s, WS("07_activity.png"), 8.6, 1.95, 4.0, 2.4)
fit(s, WS("04_analytics.png"), 8.6, 4.5, 4.0, 2.3)

# 9 pipeline
s = new_slide("Results and data pipeline")
pipe = D("pipeline", "data_pipeline.png")
if os.path.exists(pipe):
    fit(s, pipe, 0.75, 1.6, 11.8, 5.3)
else:
    text(s, 0.75, 3.4, 11.8, 0.6, "[ your data pipeline diagram goes here ]", size=22, color=BAD, align=PP_ALIGN.CENTER)

# 10 conclusion
s = new_slide("Challenges and future work")
bullets(s, ["Dataset is generic EV data, so it was scaled; riders and trips are made up",
            "Multi-row trip inserts hit ORA-04091 (mutating table)",
            "Denied actions needed an autonomous transaction to stay logged",
            "Next: fix the overlap trigger, one-query overdue report",
            "Next: nightly DBMS_SCHEDULER report, low-privilege app user"], 0.9, 1.9, 11.3, gap=0.95, size=19)

assert len(prs.slides) == 10
prs.save(OUT)
print(OUT)
