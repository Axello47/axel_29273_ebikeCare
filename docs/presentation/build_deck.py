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
OUT = os.path.join(HERE, "EbikeCare_Presentation.pptx")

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
s = new_slide(notes="Introduce yourself and the project in one sentence: a database that tracks maintenance "
                    "and battery health for electric moto-taxis in Kigali, with the rules written in PL/SQL.")
text(s, 0.8, 1.55, 6, 0.4, "INSY 8311 · Database Development with PL/SQL", size=14, color=VIOLET)
text(s, 0.8, 2.0, 6.2, 1.3, "EbikeCare", size=72, font=HEAD, name="!!title")
text(s, 0.8, 3.3, 5.7, 1.2, "Maintenance and battery health for Kigali's electric moto-taxis, built on Oracle PL/SQL",
     size=20, color=INK2, spacing=1.1)
text(s, 0.8, 5.55, 6, 1.0, [[("Axel Shema", {"bold": True, "color": INK, "font": HEAD}), ("  ·  ID 29273  ·  Group C (Wednesday)", {})],
                            "Instructor: Eric Maniraguha  ·  AUCA"], size=14, color=INK3, spacing=1.25)
picture(s, WS("11_focus_zoom.png"), 6.85, 1.25, w=5.9, name="!!hero")

# 2. problem
s = new_slide("Kigali's moto-taxis are going electric",
              notes="Three numbers from the research log. Then the gap: nobody tracks battery health or service "
                    "history per bike in a cheap, shared way.")
stats = [("73%", "of Kigali residents have taken an electric ride", "IGC, 2023", VIOLET),
         ("120,000", "petrol motorcycles Rwanda plans to convert to electric", "allAfrica, 2025", GOOD),
         ("50–55%", "lower running cost than a fuel vehicle", "The New Times, 2026", WATCH)]
for i, (big, label, cite, col) in enumerate(stats):
    x = 0.75 + i * 4.05
    glass(s, x, 2.0, 3.75, 2.55)
    text(s, x + 0.35, 2.25, 3.2, 1.0, big, size=48, font=HEAD, color=col)
    text(s, x + 0.35, 3.25, 3.1, 0.8, label, size=15, color=INK2, spacing=1.1)
    text(s, x + 0.35, 4.05, 3.1, 0.3, cite, size=11, color=INK3)
glass(s, 0.75, 4.95, 11.85, 1.55, alpha=4)
text(s, 1.1, 5.2, 11.2, 1.1,
     [[("The gap: ", {"bold": True, "color": INK, "font": HEAD}),
       ("service history still lives on paper and in chat groups, and batteries move between bikes. "
        "A worn battery or a missed service is found out when the bike stops and the rider loses the day's income.", {})]],
     size=17, color=INK2, spacing=1.15)

# 3. what it does
s = new_slide("What EbikeCare does", "One Oracle database that records the fleet and enforces the rules itself",
              notes="These are the five specific objectives from the proposal. Each one maps to a PL/SQL feature shown later.")
items = [("1", "Record", "bikes, riders, batteries, trips and services in 10 tables (3NF)", VIOLET),
         ("2", "Score", "battery health from charge cycles, with a function", TEAL),
         ("3", "Flag", "bikes past their service interval, with a cursor", WATCH),
         ("4", "Block", "critical batteries and double bookings, with triggers", BAD),
         ("5", "Audit", "every change to a bike, written by a trigger", GOOD)]
for i, (n, head, body, col) in enumerate(items):
    y = 2.15 + i * 0.92
    dot_icon(s, 0.85, y, col, n)
    text(s, 1.6, y - 0.02, 2.0, 0.5, head, size=21, font=HEAD, color=INK)
    text(s, 3.3, y + 0.04, 4.6, 0.6, body, size=15, color=INK2)
picture(s, WS("02_bike_panel.png"), 8.3, 2.05, w=4.35, name="!!hero")

# 4. data
s = new_slide("Real data, loaded the way we learned it", "4,500 real battery records, from file to tables",
              notes="SQL*Loader puts the CSV into a staging table as text. Cleaning trims, upper-cases and converts "
                    "types and checks for duplicates and blanks (all zero). Then the tables are filled, parents first.")
nodes = [("CSV file", "Hugging Face, CC0\n4,500 rows", INK2),
         ("SQL*Loader", "05_staging.ctl\ninto stg_ev", VIOLET),
         ("Staging", "stg_ev\n4,500 rows as text", TEAL),
         ("Cleaning", "trim, upper, to_number\n0 duplicates, 0 blanks", WATCH),
         ("Tables", "parents first\nidentity restarted", GOOD)]
for i, (head, body, col) in enumerate(nodes):
    x = 0.75 + i * 2.42
    glass(s, x, 2.05, 2.05, 1.55)
    text(s, x + 0.22, 2.22, 1.7, 0.45, head, size=17, font=HEAD, color=col)
    text(s, x + 0.22, 2.7, 1.75, 0.8, body, size=12.5, color=INK2, spacing=1.1)
    if i < len(nodes) - 1:
        arrow(s, x + 2.1, 2.83, x + 2.38, 2.83, color=INK3)
code(s, 0.75, 4.05, 5.6, 2.45, src("database/dml/05_staging.ctl", 1, 11) + "\n  ...", size=11.5,
     marks=(0, 2, 3), label="database/dml/05_staging.ctl")
glass(s, 6.65, 4.05, 5.95, 2.45)
counts = [("300", "batteries"), ("250", "bikes"), ("100", "riders"), ("300", "trips"), ("62", "services"), ("83", "inspections")]
for i, (n, l) in enumerate(counts):
    cx, cy = 6.95 + (i % 3) * 1.9, 4.3 + (i // 3) * 1.05
    text(s, cx, cy, 1.8, 0.55, n, size=30, font=HEAD, color=INK)
    text(s, cx, cy + 0.55, 1.8, 0.35, l, size=12.5, color=INK3)

# 5. map of class topics
s = new_slide("What we used from class", "Every topic below is in the project and shown on the next slides",
              notes="This is the map for the rest of the talk. Each card names the file where it lives.")
topics = [("Tablespaces", "03_tablespaces.sql", INK2), ("Tables + constraints", "01_create_tables.sql", VIOLET),
          ("Identity columns", "01_create_tables.sql", VIOLET), ("Indexes", "03_indexes.sql", TEAL),
          ("Views", "04_views.sql", TEAL), ("SQL*Loader", "05_staging.ctl", INK2),
          ("Functions", "04_ebike_pkg.sql", GOOD), ("Procedures", "04_ebike_pkg.sql", GOOD),
          ("Transactions", "savepoint, commit", WATCH), ("Cursor", "list_overdue", WATCH),
          ("Exceptions", "-20001 … -20005", BAD), ("Triggers", "03_triggers.sql", BAD)]
for i, (head, body, col) in enumerate(topics):
    x, y = 0.75 + (i % 4) * 2.98, 2.1 + (i // 4) * 1.45
    glass(s, x, y, 2.75, 1.2)
    box(s, x + 0.25, y + 0.3, 0.14, 0.14, fill=col, shape=MSO_SHAPE.OVAL)
    text(s, x + 0.52, y + 0.18, 2.1, 0.4, head, size=16, font=HEAD, color=INK)
    text(s, x + 0.52, y + 0.6, 2.15, 0.4, body, size=11, color=INK3, font=MONO)
text(s, 0.75, 6.55, 11.8, 0.4, "All of it grouped in one package: ebike_pkg", size=14, color=VIOLET)

# 6. tablespaces
s = new_slide("Storage first: tablespaces and the user",
              notes="Run as SYS inside the PDB. Data and indexes are kept apart, and the user gets them as defaults.")
code(s, 0.75, 1.65, 7.4, 4.85, src("database/setup/03_tablespaces.sql", 4, 18), size=11.5,
     marks=(0, 4, 8, 12), label="database/setup/03_tablespaces.sql")
for i, (name, size_, maxs, col) in enumerate([("ebikecare_data", "100 MB", "grows to 1 GB", VIOLET),
                                               ("ebikecare_idx", "50 MB", "grows to 500 MB", TEAL),
                                               ("ebikecare_temp", "50 MB", "temporary, grows to 500 MB", WATCH)]):
    y = 1.65 + i * 1.65
    glass(s, 8.5, y, 4.1, 1.45)
    text(s, 8.8, y + 0.2, 3.6, 0.4, name, size=13, color=col, font=MONO)
    text(s, 8.8, y + 0.55, 3.6, 0.6, size_, size=28, font=HEAD)
    text(s, 10.6, y + 0.72, 1.9, 0.4, maxs, size=11.5, color=INK3)

# 7. schema
s = new_slide("10 tables, normalized to 3NF", "Every key and rule has a name: pk_, fk_, uq_, ck_",
              notes="BIKE is in the middle. Deleting a bike cascades to its trips, services and inspections. "
                    "Deleting a battery or a cooperative sets the link to null on bike and rider. "
                    "AUDIT_LOG has no foreign key; the trigger writes to it.")
T = {"COOPERATIVE": (0.8, 2.2), "RIDER": (0.8, 4.4), "BATTERY": (4.2, 2.0), "BIKE": (4.2, 3.75),
     "TRIP_LOG": (2.4, 5.6), "INSPECTION": (5.1, 5.6), "MAINTENANCE_JOB": (7.8, 3.75),
     "SERVICE_TYPE": (7.8, 2.0), "PART_USED": (7.8, 5.6), "AUDIT_LOG": (10.6, 2.0)}
TW, TH = 2.35, 0.62
for n, (x, y) in T.items():
    col = VIOLET if n == "BIKE" else INK2
    b = glass(s, x, y, TW, TH, alpha=10 if n == "BIKE" else 6, r=0.2)
    if n == "AUDIT_LOG":
        set_fill_xml(b, solid("FFFFFF", 4) + '<a:ln w="9525"><a:solidFill><a:srgbClr val="FFFFFF"><a:alpha val="30000"/>'
                        '</a:srgbClr></a:solidFill><a:prstDash val="dash"/></a:ln>')
    fill_text(b, n, size=12.5, color=col, font=MONO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def mid(n, side):
    x, y = T[n]
    return {"t": (x + TW / 2, y), "b": (x + TW / 2, y + TH), "l": (x, y + TH / 2), "r": (x + TW, y + TH / 2)}[side]


links = [("RIDER", "t", "COOPERATIVE", "b", WATCH), ("BIKE", "l", "COOPERATIVE", "r", INK3),
         ("BIKE", "t", "BATTERY", "b", WATCH), ("TRIP_LOG", "t", "BIKE", "b", BAD), ("TRIP_LOG", "l", "RIDER", "b", INK3),
         ("INSPECTION", "t", "BIKE", "b", BAD), ("MAINTENANCE_JOB", "l", "BIKE", "r", BAD),
         ("MAINTENANCE_JOB", "t", "SERVICE_TYPE", "b", INK3), ("PART_USED", "t", "MAINTENANCE_JOB", "b", BAD)]
for a, sa, b_, sb, col in links:
    (x1, y1), (x2, y2) = mid(a, sa), mid(b_, sb)
    arrow(s, x1, y1, x2, y2, color=col, w=1.5)
for i, (lab, col, desc) in enumerate([("on delete cascade", BAD, "child rows go with the bike or job"),
                                      ("on delete set null", WATCH, "bike keeps running without the battery"),
                                      ("no action", INK3, "a coop with bikes cannot be deleted")]):
    y = 3.75 + i * 0.75
    arrow(s, 10.6, y + 0.17, 11.1, y + 0.17, color=col, w=2)
    text(s, 11.2, y, 1.9, 0.3, lab, size=11, color=col, font=MONO)
    text(s, 11.2, y + 0.27, 1.9, 0.4, desc, size=10.5, color=INK3)

# 8. constraints
s = new_slide("Rules the table enforces by itself",
              notes="BATTERY shows every constraint type we covered. The proof script tried to break each one "
                    "and Oracle refused, then everything was rolled back.")
code(s, 0.75, 1.65, 7.4, 4.85, src("database/ddl/01_create_tables.sql", 23, 39), size=11.5,
     marks=(1, 4, 5, 9, 10, 11, 12, 13, 14, 15), label="database/ddl/01_create_tables.sql  (battery)")
for i, (kind, ex, col) in enumerate([("PRIMARY KEY", "pk_battery", VIOLET), ("UNIQUE", "uq_battery_serial_no", VIOLET),
                                      ("CHECK", "health_pct between 0 and 100", WATCH),
                                      ("NOT NULL + DEFAULT", "cycles default 0 not null", TEAL),
                                      ("IDENTITY", "generated always as identity", GOOD)]):
    y = 1.65 + i * 0.8
    pill(s, 8.5, y, 2.3, kind, col, size=10.5)
    text(s, 8.5, y + 0.38, 4.1, 0.35, ex, size=11, color=INK3, font=MONO)
glass(s, 8.45, 5.75, 4.15, 0.75, alpha=4)
text(s, 8.7, 5.87, 3.8, 0.55, "Proof script broke each rule on purpose: every insert was refused, then rolled back.",
     size=11.5, color=INK2, spacing=1.1)

# 9. indexes + views
s = new_slide("Indexes and views",
              notes="The mileage index changed the plan from a full table scan to an index range scan (screenshot 11). "
                    "The read-only view refuses updates with ORA-42399.")
code(s, 0.75, 1.65, 5.75, 2.15, src("database/ddl/03_indexes.sql", 5, 9), size=11.5, marks=(1, 4),
     label="database/ddl/03_indexes.sql", name="!!code")
code(s, 6.8, 1.65, 5.8, 4.85, src("database/ddl/04_views.sql", 12, 27), size=11.5, marks=(1, 12, 15),
     label="database/ddl/04_views.sql", name="!!code2")
glass(s, 0.75, 4.1, 5.75, 2.4)
text(s, 1.05, 4.3, 5.2, 0.35, "select … where mileage_km > 200000", size=12, color=INK3, font=MONO)
pill(s, 1.05, 4.85, 2.4, "TABLE ACCESS FULL", BAD, size=10.5)
arrow(s, 3.55, 5.02, 4.0, 5.02, color=INK3)
pill(s, 4.1, 4.85, 2.15, "INDEX RANGE SCAN", GOOD, size=10.5)
text(s, 1.05, 5.45, 5.2, 0.9, "Same query before and after idx_bike_mileage_km. Indexes live in their own tablespace.",
     size=13, color=INK2, spacing=1.1)

# 10. functions
s = new_slide("Functions: a number back for every bike",
              notes="battery_health_score turns cycles into a wear score. next_service_due returns the km left "
                    "before a service, negative when overdue. The web app calls both in its SQL for all 250 bikes.")
code(s, 0.75, 1.65, 7.6, 4.85, src("database/plsql/04_ebike_pkg.sql", 15, 37), size=11.5,
     marks=(1, 5, 7, 8, 12, 18), label="database/plsql/04_ebike_pkg.sql")
glass(s, 8.65, 1.65, 3.95, 4.85)
text(s, 8.95, 1.9, 3.4, 0.4, "Used by", size=13, color=INK3)
text(s, 8.95, 2.25, 3.45, 2.2, [[("select ", {"color": VIOLET}), ("plate_no,", {})],
                                [("  ebike_pkg", {"color": "F5A3C7"}), (".next_service_due(", {}), ("bike_id", {}), (")", {})],
                                [("from ", {"color": VIOLET}), ("bike;", {})]], size=11.5, font=MONO, color=INK2, spacing=1.3)
text(s, 8.95, 3.5, 3.4, 2.8, [[("%TYPE / %ROWTYPE", {"color": TEAL, "font": MONO, "size": 12})],
                              [("variables follow the column types, so a change to the table does not break the code", {"after": 10})],
                              [("NO_DATA_FOUND", {"color": BAD, "font": MONO, "size": 12})],
                              "becomes a clear message: Unknown bike ID"], size=13, color=INK2, spacing=1.15)

# 11. procedure + transaction
s = new_slide("A procedure that is all or nothing",
              notes="log_service sets a savepoint, checks the odometer, inserts the job and updates the bike, then commits. "
                    "Any error rolls back to the savepoint, so a service is never half saved.")
code(s, 0.75, 1.65, 7.6, 4.85, src("database/plsql/04_ebike_pkg.sql", 39, 59), size=11.5,
     marks=(3, 5, 6, 8, 10, 12, 15, 18), label="ebike_pkg.log_service")
steps = [("savepoint", "before_service", VIOLET), ("check", "new km ≥ current km", WATCH), ("insert", "maintenance_job", TEAL),
         ("update", "bike mileage", TEAL), ("commit", "all saved", GOOD)]
for i, (a, b, col) in enumerate(steps):
    y = 1.7 + i * 0.84
    pill(s, 8.7, y, 1.45, a, col, size=11)
    text(s, 10.3, y + 0.03, 2.3, 0.35, b, size=12.5, color=INK2)
    if i < len(steps) - 1:
        arrow(s, 9.42, y + 0.36, 9.42, y + 0.82, color=INK3, w=1)
glass(s, 8.65, 5.95, 3.95, 0.55, alpha=4)
text(s, 8.85, 6.04, 3.6, 0.4, [[("error → ", {"color": BAD}), ("rollback to before_service", {"font": MONO, "size": 11.5})]],
     size=12.5, color=INK2)

# 12. cursor
s = new_slide("A cursor that finds the overdue bikes",
              notes="An explicit cursor over active bikes, a FOR loop, and the function from before. "
                    "The output on the right is real: this is what it printed on our data.")
code(s, 0.75, 1.65, 6.9, 4.85, src("database/plsql/04_ebike_pkg.sql", 87, 103), size=11.5,
     marks=(2, 6, 7, 11), label="ebike_pkg.list_overdue")
out = ["SQL> exec ebike_pkg.list_overdue(12)", "RW008E overdue by 96 km", "RW009E overdue by 233 km",
       "RW010E overdue by 370 km", "RW019E overdue by 103 km", "RW020E overdue by 240 km", "RW021E overdue by 377 km",
       "RW030E overdue by 110 km", "  …", "total overdue bikes: 81"]
con = box(s, 7.95, 1.65, 4.65, 4.85, fill="07060C", falpha=85, stroke="FFFFFF", salpha=12, r=0.04, name="!!console")
fill_text(con, [[(l, {"color": WATCH if l.startswith("total") else (INK3 if l.startswith("SQL") else INK2)})] for l in out],
          size=12, font=MONO, spacing=Pt(19), margin=0.3)

# 13. exceptions
s = new_slide("Exceptions with a name and a number",
              notes="Five application errors. The trigger ones stop bad data at the door; the package ones turn "
                    "Oracle's generic errors into messages a mechanic can read. WHEN OTHERS rolls back and re-raises.")
rows = [("-20001", "Battery health is critical, cannot assign it", "trg_bike_battery_check", BAD),
        ("-20002", "Unknown bike ID", "next_service_due · log_service · assign_battery", WATCH),
        ("-20003", "Invalid mileage, lower than current mileage", "log_service", WATCH),
        ("-20004", "Bike is already booked for this time", "trg_trip_no_overlap", BAD),
        ("-20005", "Unknown battery ID", "battery_health_score", WATCH)]
for i, (c, msg, where, col) in enumerate(rows):
    y = 1.75 + i * 0.86
    glass(s, 0.75, y, 11.85, 0.72, alpha=5)
    pill(s, 1.0, y + 0.19, 1.15, c, col, size=12)
    text(s, 2.45, y + 0.2, 5.4, 0.4, msg, size=15, color=INK)
    text(s, 7.95, y + 0.23, 4.5, 0.4, where, size=11.5, color=INK3, font=MONO)
text(s, 0.75, 6.2, 11.8, 0.4, [[("when others then rollback; raise;", {"font": MONO, "color": VIOLET, "size": 13}),
                                ("   anything unexpected is undone and passed up, never hidden", {})]], size=13, color=INK3)

# 14. triggers
s = new_slide("Three triggers guard the data",
              notes="Show the code of the battery check. In the web app, swapping in DEPOT-WORN-01 (14.5%) gets ORA-20001 "
                    "straight from this trigger.")
code(s, 0.75, 1.65, 6.9, 3.55, src("database/plsql/03_triggers.sql", 4, 16), size=11.5, marks=(1, 2, 7, 8, 9),
     label="trg_bike_battery_check")
cards = [("trg_bike_battery_check", "BEFORE INSERT OR UPDATE OF battery_id ON bike", "refuses a battery under 20% health", BAD),
         ("trg_trip_no_overlap", "BEFORE INSERT ON trip_log", "refuses a trip that overlaps another", BAD),
         ("trg_bike_audit", "AFTER UPDATE ON bike", "writes old and new values to audit_log", GOOD)]
for i, (n, when, what, col) in enumerate(cards):
    y = 1.65 + i * 1.1
    glass(s, 7.95, y, 4.65, 0.95)
    text(s, 8.2, y + 0.12, 4.2, 0.3, n, size=12.5, color=col, font=MONO)
    text(s, 8.2, y + 0.4, 4.3, 0.3, when, size=9.5, color=INK3, font=MONO)
    text(s, 8.2, y + 0.62, 4.3, 0.3, what, size=12, color=INK2)
pic, _, _ = picture(s, WS("03_trigger_blocks_battery.png"), 0.75, 5.4, w=2.45, r=0.03)
text(s, 3.5, 5.55, 7.6, 1.2, [[("In the app: ", {"bold": True, "color": INK, "font": HEAD}),
                              ("swapping in battery DEPOT-WORN-01 (14.5%) is stopped by the trigger, and the user sees ORA-20001.", {})]],
     size=15, color=INK2, spacing=1.15)

# 15. package
s = new_slide("ebike_pkg puts it all in one place",
              notes="The spec is the public part: two functions and four procedures. The app only talks to this package.")
code(s, 0.75, 1.65, 7.0, 3.0, src("database/plsql/04_ebike_pkg.sql", 3, 10), size=11.5, marks=(1, 2, 3, 4, 5, 6),
     label="package spec")
cx, cy = 10.15, 3.95
hub = box(s, cx - 1.1, cy - 0.42, 2.2, 0.84, fill=VIOLET_D, falpha=30, stroke=VIOLET, salpha=60, r=0.5, name="!!hub")
fill_text(hub, "ebike_pkg", size=15, color=INK, font=MONO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
members = [("battery_health_score", GOOD), ("next_service_due", GOOD), ("log_service", TEAL),
           ("assign_battery", TEAL), ("record_trip", TEAL), ("list_overdue", WATCH)]
for i, (m, col) in enumerate(members):
    ang = -math.pi / 2 + i * (2 * math.pi / 6)
    mx, my = cx + 2.05 * math.cos(ang), cy + 1.75 * math.sin(ang)
    arrow(s, cx + 1.0 * math.cos(ang), cy + 0.45 * math.sin(ang), mx - 0.0 * math.cos(ang), my - 0.2 * math.sin(ang),
          color=col, w=1, head=False)
    pill(s, mx - 1.05, my - 0.17, 2.1, m, col, size=10)
glass(s, 0.75, 4.95, 7.0, 1.55, alpha=4)
text(s, 1.05, 5.12, 6.5, 1.3, [[("2 functions", {"color": GOOD, "bold": True}), (" return values, ", {}),
                               ("3 procedures", {"color": TEAL, "bold": True}), (" change data and commit, ", {}),
                               ("1 procedure", {"color": WATCH, "bold": True}), (" runs the cursor. The web app calls these and nothing else.", {})]],
     size=15, color=INK2, spacing=1.2)

# 16. web app
s = new_slide("The innovation: a web app on the live database",
              notes="Flask and python-oracledb. The app holds no business rules: it calls ebike_pkg, and when Oracle says no, "
                    "it shows Oracle's message. A read-only copy is online at e-bikerwanda.vercel.app.")
picture(s, WS("01_map.png"), 0.75, 1.65, w=7.3, name="!!hero")
picture(s, WS("04_analytics.png"), 8.7, 1.65, w=3.9)
picture(s, WS("07_activity.png"), 8.7, 4.25, w=3.9)
text(s, 0.75, 6.35, 7.4, 0.5, [[("e-bikerwanda.vercel.app", {"color": VIOLET, "font": MONO}),
                               ("   map of Kigali · fleet · analytics · audit log", {})]], size=13, color=INK3)

# 17. proof
s = new_slide("Tested on the real database", "Each proof script ran in SQL*Plus on wed_29273_axel_ebikecare_db",
              notes="All screenshots are in the screenshots folder of the repo. Point at two or three, not all eight.")
proofs = [("01_tables_constraints.png", "tables + constraints"), ("04a_cursor_overdue.png", "cursor"),
          ("04b_functions_log_service.png", "functions + procedure"), ("05_exceptions.png", "exceptions"),
          ("06_triggers_audit.png", "triggers + audit"), ("07_data_load.png", "data load"),
          ("08_views.png", "views"), ("11_index_plan.png", "index plan")]
for i, (f, cap) in enumerate(proofs):
    x, y = 0.75 + (i % 4) * 3.0, 2.05 + (i // 4) * 2.3
    pic, w, h = picture(s, PS(f), x, y, w=2.8, r=0.03)
    text(s, x, y + h + 0.12, 2.8, 0.3, cap, size=11.5, color=INK3)

# 18. limits + next
s = new_slide("What it can't do yet",
              notes="Be honest here: the data is generic EV data, not Rwandan bikes, and some rules are simple on purpose.")
for col_i, (head, col, lst) in enumerate([
        ("Limits", WATCH, ["Battery data is generic EV data, scaled down; riders, trips and services are made up",
                           "The double-booking trigger checks single-row inserts only",
                           "The online copy is a read-only snapshot; changes need the local app and Oracle"]),
        ("Next", GOOD, ["Run list_overdue every morning with DBMS_SCHEDULER",
                        "Send the overdue list to mechanics by SMS",
                        "Feed real telemetry from swap stations into battery health"])]):
    x = 0.75 + col_i * 6.05
    glass(s, x, 1.75, 5.8, 4.75)
    text(s, x + 0.4, 2.0, 5, 0.5, head, size=22, font=HEAD, color=col)
    for j, t in enumerate(lst):
        y = 2.8 + j * 1.15
        box(s, x + 0.42, y + 0.12, 0.12, 0.12, fill=col, shape=MSO_SHAPE.OVAL)
        text(s, x + 0.75, y, 4.7, 1.0, t, size=15, color=INK2, spacing=1.12)

# 19. references
s = new_slide("References",
              notes="All eight were read on their pages. The full log with the key finding of each is in docs/research.")
refs = [
    "Gupta, J. (2026). EV battery state-of-health (SoH) telemetry [Data set]. Hugging Face. https://huggingface.co/datasets/Jayan12321/ev-battery-health-telemetry",
    "Geotab. (n.d.). EV fleet management solutions. https://www.geotab.com/fleet-management-solutions/electric-vehicles/",
    "Kalisa, E., Sudmant, A., Vasquez Ellis, L., Ujeneza, Y., & Ruberambuga, R. (2023, October 1). Electric mobility in Kigali: Building a city-wide clean transport network. International Growth Centre.",
    "Nkurunziza, M. (2026, April 27). What drivers should know before choosing electric. The New Times.",
    "Nyandwi, C. (2025, December 31). Rwanda: What will it take to convert 120,000 motorcycles into electric models? allAfrica.",
    "Oracle. (2024). PL/SQL triggers. In Database PL/SQL language reference (Release 21, F31827-07). Oracle Help Center.",
    "Parimala, C. H., Varma, P. S., Singh, C. P. B., & Karthick, A. (2026). Integrated predictive-maintenance framework for EV batteries using short-horizon SoH forecasting, degradation warning, and acceleration risk detection. World Electric Vehicle Journal, 17(6), 286. https://doi.org/10.3390/wevj17060286",
    "Wang, Y., Guo, S., Cui, Y., Deng, L., Zhao, L., Li, J., & Wang, Z. (2025). A comprehensive review of machine learning-based state of health estimation for lithium-ion batteries. Renewable and Sustainable Energy Reviews, 224, 116125. https://doi.org/10.1016/j.rser.2025.116125",
]
glass(s, 0.75, 1.65, 11.85, 4.1, alpha=4)
text(s, 1.1, 1.9, 11.2, 3.7, [[(r, {"after": 7})] for r in refs], size=11.5, color=INK2, spacing=1.08)

# 20. close
s = new_slide(notes="Offer the live demo: log a service with a lower odometer (ORA-20003), then swap in DEPOT-WORN-01 (ORA-20001).")
text(s, 0.8, 2.1, 8, 1.3, "Questions?", size=66, font=HEAD, name="!!title")
text(s, 0.8, 3.45, 7, 0.6, "Live demo: log a service, then try a worn battery", size=20, color=INK2)
for i, (lab, val) in enumerate([("Database", "github.com/Axello47/axel_29273_ebikeCare"),
                                ("Web app", "github.com/Axello47/e-bikerwanda"),
                                ("Online", "e-bikerwanda.vercel.app")]):
    y = 4.6 + i * 0.55
    text(s, 0.8, y, 1.6, 0.4, lab, size=13, color=INK3)
    text(s, 2.3, y, 6, 0.4, val, size=13.5, color=VIOLET, font=MONO)
picture(s, WS("13_light_map.png"), 7.6, 1.6, w=5.0, name="!!hero")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
