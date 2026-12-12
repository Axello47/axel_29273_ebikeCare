# Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
# writes data_pipeline.drawio (editable) and data_pipeline.png
import os, textwrap, html
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
S = [("1. Data source", "huggingface.co: Jayan12321/ ev-battery-health-telemetry, CC0, 4,500 records, in data/raw/"),
     ("2. Quality and design", "Issues counted in the dataset card; UNF to 3NF; ERD and data dictionary"),
     ("3. Database", "PDB wed_29273_axel_ ebikecare_db, user axel_admin, data, index and temp tablespaces"),
     ("4. Cleaning and loading", "SQL*Loader into staging, convert and clean, insert into tables"),
     ("5. Business logic", "Package ebike_pkg: functions, procedures, cursor; window-function analyses"),
     ("6. Rules and auditing", "Triggers allow or deny changes (battery, booking, weekday, holiday); audit_log"),
     ("7. Innovation", "Flask web app reads the tables and calls ebike_pkg"),
     ("8. Final results", "Fleet map, battery health, overdue bikes, audit history")]
W, Hh = 340, 230
pos = [(40 + (i if i < 4 else 7 - i) * 420, 110 if i < 4 else 440) for i in range(8)]
im = Image.new("RGB", (1680, 720), "white"); d = ImageDraw.Draw(im)
F = lambda n, s: ImageFont.truetype("C:/Windows/Fonts/" + n, s)
d.text((40, 30), "EbikeCare data pipeline", font=F("segoeuib.ttf", 40), fill="#1c1b2e")
for i, ((t, b), (x, y)) in enumerate(zip(S, pos)):
    d.rounded_rectangle([x, y, x + W, y + Hh], 16, fill="#f1effd", outline="#7c6cf0", width=3)
    d.text((x + 20, y + 18), t, font=F("segoeuib.ttf", 26), fill="#1c1b2e")
    d.multiline_text((x + 20, y + 72), "\n".join(textwrap.wrap(b, 27)), font=F("segoeui.ttf", 23), fill="#333", spacing=8)
for i in range(7):
    (x, y), (a, b) = pos[i], pos[i + 1]
    if y != b:
        p, q, head = (x + W / 2, y + Hh), (a + W / 2, b), [(-10, -16), (10, -16)]
    elif a > x:
        p, q, head = (x + W, y + Hh / 2), (a, b + Hh / 2), [(-16, -10), (-16, 10)]
    else:
        p, q, head = (x, y + Hh / 2), (a + W, b + Hh / 2), [(16, -10), (16, 10)]
    d.line([p, q], fill="#7c6cf0", width=5)
    d.polygon([q] + [(q[0] + dx, q[1] + dy) for dx, dy in head], fill="#7c6cf0")
im.save(os.path.join(H, "data_pipeline.png"))
c = ['<mxCell id="0"/><mxCell id="1" parent="0"/>']
for i, ((t, b), (x, y)) in enumerate(zip(S, pos)):
    c.append(f'<mxCell id="n{i}" value="{html.escape("<b>" + t + "</b><br>" + b)}" style="rounded=1;whiteSpace=wrap;html=1;fontSize=18;fillColor=#f1effd;strokeColor=#7c6cf0;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{W}" height="{Hh}" as="geometry"/></mxCell>')
c += [f'<mxCell id="e{i}" edge="1" parent="1" source="n{i}" target="n{i+1}"><mxGeometry relative="1" as="geometry"/></mxCell>' for i in range(7)]
open(os.path.join(H, "data_pipeline.drawio"), "w", encoding="utf-8").write(f'<mxfile><diagram name="Pipeline"><mxGraphModel><root>{"".join(c)}</root></mxGraphModel></diagram></mxfile>')
