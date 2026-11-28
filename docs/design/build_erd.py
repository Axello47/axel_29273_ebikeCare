"""Writes docs/design/EbikeCare_ERD.drawio with two pages:
  1. Logical ERD (Phase II): entities, attributes, keys, crow's foot cardinality
  2. Physical ERD (Phase IV): Oracle tables as built, with types, constraints and delete rules

Taken from database/ddl/01_create_tables.sql. Open the file in draw.io (app.diagrams.net).
Run:  python docs/design/build_erd.py
"""
import base64
import os
import urllib.parse
import zlib
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "EbikeCare_ERD.drawio")

# table: [(key, column, logical attribute, oracle type + rules)]
T = {
    "COOPERATIVE": [("PK", "coop_id", "Coop ID", "NUMBER identity"),
                    ("UQ", "coop_name", "Coop name", "VARCHAR2(80) NN"),
                    ("", "district", "District", "VARCHAR2(40)")],
    "RIDER": [("PK", "rider_id", "Rider ID", "NUMBER identity"),
              ("FK", "coop_id", "Coop ID", "NUMBER"),
              ("", "full_name", "Full name", "VARCHAR2(80) NN"),
              ("UQ", "phone", "Phone", "VARCHAR2(20) NN")],
    "BATTERY": [("PK", "battery_id", "Battery ID", "NUMBER identity"),
                ("UQ", "serial_no", "Serial number", "VARCHAR2(30) NN"),
                ("CK", "capacity_kwh", "Capacity (kWh)", "NUMBER(5,2) NN, > 0"),
                ("CK", "cycles", "Charge cycles", "NUMBER NN, def 0, >= 0"),
                ("CK", "health_pct", "Health %", "NUMBER NN, def 100, 0-100"),
                ("CK", "chemistry", "Chemistry", "VARCHAR2(10) NMC/LFP/NCA"),
                ("", "resistance_mohm", "Resistance (mOhm)", "NUMBER(5,2)"),
                ("CK", "status", "Status", "VARCHAR2(15) NN, def AVAILABLE")],
    "BIKE": [("PK", "bike_id", "Bike ID", "NUMBER identity"),
             ("UQ", "plate_no", "Plate number", "VARCHAR2(15) NN"),
             ("FK", "coop_id", "Coop ID", "NUMBER NN"),
             ("FK", "battery_id", "Battery ID", "NUMBER"),
             ("CK", "mileage_km", "Mileage (km)", "NUMBER NN, def 0, >= 0"),
             ("", "last_service_km", "Km at last service", "NUMBER NN, def 0"),
             ("CK", "status", "Status", "VARCHAR2(15) NN, def ACTIVE"),
             ("", "lat", "Latitude", "NUMBER(9,6)"),
             ("", "lon", "Longitude", "NUMBER(9,6)")],
    "TRIP_LOG": [("PK", "trip_id", "Trip ID", "NUMBER identity"),
                 ("FK", "bike_id", "Bike ID", "NUMBER NN"),
                 ("FK", "rider_id", "Rider ID", "NUMBER NN"),
                 ("", "start_time", "Start time", "DATE NN"),
                 ("CK", "end_time", "End time", "DATE NN, > start_time"),
                 ("CK", "distance_km", "Distance (km)", "NUMBER(6,2) NN, > 0")],
    "MAINTENANCE_JOB": [("PK", "job_id", "Job ID", "NUMBER identity"),
                        ("FK", "bike_id", "Bike ID", "NUMBER NN"),
                        ("FK", "type_id", "Service type ID", "NUMBER NN"),
                        ("", "job_date", "Job date", "DATE NN, def SYSDATE"),
                        ("", "mileage_at_service", "Mileage at service", "NUMBER NN"),
                        ("", "notes", "Notes", "VARCHAR2(200)")],
    "SERVICE_TYPE": [("PK", "type_id", "Type ID", "NUMBER identity"),
                     ("UQ", "type_name", "Type name", "VARCHAR2(50) NN"),
                     ("CK", "interval_km", "Interval (km)", "NUMBER NN, > 0")],
    "PART_USED": [("PK", "part_id", "Part ID", "NUMBER identity"),
                  ("FK", "job_id", "Job ID", "NUMBER NN"),
                  ("", "part_name", "Part name", "VARCHAR2(60) NN"),
                  ("CK", "qty", "Quantity", "NUMBER NN, def 1, > 0")],
    "INSPECTION": [("PK", "insp_id", "Inspection ID", "NUMBER identity"),
                   ("FK", "bike_id", "Bike ID", "NUMBER NN"),
                   ("", "insp_date", "Date", "DATE NN, def SYSDATE"),
                   ("CK", "brake_ok", "Brakes OK", "CHAR(1) NN, Y/N"),
                   ("CK", "tyre_ok", "Tyres OK", "CHAR(1) NN, Y/N"),
                   ("CK", "battery_ok", "Battery OK", "CHAR(1) NN, Y/N")],
    "AUDIT_LOG": [("PK", "log_id", "Log ID", "NUMBER identity"),
                  ("", "table_name", "Table name", "VARCHAR2(30)"),
                  ("", "action", "Action", "VARCHAR2(10)"),
                  ("", "old_value", "Old value", "VARCHAR2(200)"),
                  ("", "new_value", "New value", "VARCHAR2(200)"),
                  ("", "changed_by", "Changed by", "VARCHAR2(30) def USER"),
                  ("", "changed_at", "Changed at", "DATE def SYSDATE")],
}
LOGICAL_NAME = {"COOPERATIVE": "Cooperative", "RIDER": "Rider", "BATTERY": "Battery", "BIKE": "Bike",
                "TRIP_LOG": "Trip", "MAINTENANCE_JOB": "Maintenance job", "SERVICE_TYPE": "Service type",
                "PART_USED": "Part used", "INSPECTION": "Inspection", "AUDIT_LOG": "Audit log"}

# (child, fk column, parent, child end, parent end, delete rule)
REL = [("RIDER", "coop_id", "COOPERATIVE", "ERzeroToMany", "ERzeroToOne", "SET NULL"),
       ("BIKE", "coop_id", "COOPERATIVE", "ERzeroToMany", "ERmandOne", "NO ACTION"),
       ("BIKE", "battery_id", "BATTERY", "ERzeroToMany", "ERzeroToOne", "SET NULL"),
       ("TRIP_LOG", "bike_id", "BIKE", "ERzeroToMany", "ERmandOne", "CASCADE"),
       ("TRIP_LOG", "rider_id", "RIDER", "ERzeroToMany", "ERmandOne", "NO ACTION"),
       ("MAINTENANCE_JOB", "bike_id", "BIKE", "ERzeroToMany", "ERmandOne", "CASCADE"),
       ("MAINTENANCE_JOB", "type_id", "SERVICE_TYPE", "ERzeroToMany", "ERmandOne", "NO ACTION"),
       ("PART_USED", "job_id", "MAINTENANCE_JOB", "ERzeroToMany", "ERmandOne", "CASCADE"),
       ("INSPECTION", "bike_id", "BIKE", "ERzeroToMany", "ERmandOne", "CASCADE")]

# every relationship goes between neighbouring columns, so lines stay short
COLS = [["COOPERATIVE", "BATTERY"], ["RIDER", "BIKE"], ["TRIP_LOG", "MAINTENANCE_JOB", "INSPECTION"],
        ["SERVICE_TYPE", "PART_USED", "AUDIT_LOG"]]
Y = {"COOPERATIVE": 150, "BATTERY": 420, "RIDER": 120, "BIKE": 400, "TRIP_LOG": 90, "MAINTENANCE_JOB": 400,
     "INSPECTION": 700, "SERVICE_TYPE": 250, "PART_USED": 520, "AUDIT_LOG": 760}

HEAD, ROW = 32, 26
VIOLET, VIOLET_BG, BIKE_BG = "#6E5FE0", "#EEEBFD", "#DCD6FB"


def a(s):
    return escape(str(s), {'"': "&quot;"})


def page(kind):
    phys = kind == "physical"
    col_w = [36, 150, 190] if phys else [36, 170]
    width = sum(col_w)
    gap = 150 if phys else 130
    cells, ids = [], {}
    nid = [2]

    def new_id():
        nid[0] += 1
        return f"c{nid[0]}"

    def cell(value, style, x, y, w, h, parent="1", vertex=True):
        i = new_id()
        cells.append(f'<mxCell id="{i}" value="{a(value)}" style="{style}" {"vertex" if vertex else "edge"}="1" parent="{parent}">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    title = ("Physical ERD (Phase IV): EbikeCare, Oracle schema axel_admin in wed_29273_axel_ebikecare_db" if phys
             else "Logical ERD (Phase II): EbikeCare")
    cell(title, "text;html=1;fontSize=20;fontStyle=1;align=left;verticalAlign=middle;", 40, 10, 900, 40)
    cell("Axel Shema, 29273, INSY 8311 Group C. " + ("Tables, types and constraints as created in 01_create_tables.sql."
         if phys else "Entities, attributes and relationships, normalized to 3NF."),
         "text;html=1;fontSize=12;fontColor=#555555;align=left;", 40, 46, 900, 24)

    for ci, names in enumerate(COLS):
        x = 40 + ci * (width + gap)
        for n in names:
            rows = T[n]
            h = HEAD + ROW * len(rows)
            fill = BIKE_BG if n == "BIKE" else VIOLET_BG
            dash = "dashed=1;" if n == "AUDIT_LOG" else ""
            label = n if phys else LOGICAL_NAME[n]
            tid = cell(label, f"shape=table;startSize={HEAD};container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;"
                       f"rowLines=0;fontStyle=1;align=center;resizeLast=1;html=1;fillColor={fill};strokeColor={VIOLET};"
                       f"fontColor=#1F1B3A;fontSize=13;{dash}", x, Y[n], width, h)
            for ri, (key, colname, attr, typ) in enumerate(rows):
                last = "bottom=0;"
                rid = cell("", "shape=tableRow;horizontal=0;startSize=0;swimlaneHead=0;swimlaneBody=0;fillColor=none;"
                           "collapsible=0;dropTarget=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;top=0;left=0;"
                           f"right=0;{last}html=1;", 0, HEAD + ri * ROW, width, ROW, parent=tid)
                ids[(n, colname)] = rid
                kstyle = "fontStyle=1;" if key in ("PK", "FK") else "fontColor=#777777;"
                kcol = {"PK": "fontColor=#6E5FE0;", "FK": "fontColor=#C2410C;"}.get(key, "")
                cell(key if (phys or key in ("PK", "FK")) else "",
                     f"shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=0;{kstyle}{kcol}"
                     "overflow=hidden;html=1;fontSize=11;align=center;", 0, 0, col_w[0], ROW, parent=rid)
                name = colname if phys else attr
                nstyle = "fontStyle=5;" if key == "PK" else ""
                cell(name, f"shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=0;{nstyle}"
                     "align=left;spacingLeft=6;overflow=hidden;html=1;fontSize=12;", col_w[0], 0, col_w[1], ROW, parent=rid)
                if phys:
                    cell(typ, "shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=0;"
                         "align=left;spacingLeft=6;overflow=hidden;html=1;fontSize=11;fontColor=#555555;",
                         col_w[0] + col_w[1], 0, col_w[2], ROW, parent=rid)

    for child, fk, parent, cend, pend, rule in REL:
        src = ids[(child, fk)]
        pk = T[parent][0][1]
        tgt = ids[(parent, pk)]
        color = {"CASCADE": "#DC2626", "SET NULL": "#D97706"}.get(rule, "#444444") if phys else "#444444"
        i = new_id()
        lab = f"ON DELETE {rule}" if phys and rule != "NO ACTION" else ""
        cells.append(f'<mxCell id="{i}" value="{a(lab)}" style="edgeStyle=entityRelationEdgeStyle;html=1;fontSize=10;'
                     f'fontColor={color};strokeColor={color};strokeWidth=1.5;startArrow={cend};endArrow={pend};'
                     f'startFill=0;endFill=0;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="{src}" target="{tgt}">'
                     f'<mxGeometry relative="1" as="geometry"/></mxCell>')

    # notes
    lx = 40 + 3 * (width + gap)
    if phys:
        legend = ("PK primary key, FK foreign key, UQ unique, CK check, NN not null, def default.<br>"
                  "<font color='#DC2626'>Red</font>: ON DELETE CASCADE. <font color='#D97706'>Amber</font>: ON DELETE SET NULL. "
                  "Grey: no action (delete refused while children exist).<br>"
                  "Ids use GENERATED ALWAYS AS IDENTITY. Tables in tablespace EBIKECARE_DATA; the 10 FK and composite "
                  "indexes in EBIKECARE_IDX.<br>AUDIT_LOG has no foreign key: trigger trg_bike_audit writes to it.")
    else:
        legend = ("Crow's foot notation. A bike belongs to one cooperative and may carry one battery. "
                  "Trips, maintenance jobs and inspections each belong to one bike. "
                  "A job uses zero or more parts and is of one service type.<br>"
                  "Audit log is filled by a trigger and has no relationship.")
    cell(legend, "text;html=1;fontSize=11;align=left;verticalAlign=top;whiteSpace=wrap;fillColor=#F8F8FC;"
         "strokeColor=#D6D3EA;spacing=10;rounded=1;", 40, 1000, 3 * (width + gap) - gap, 90)

    body = "".join(cells)
    return (f'<mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="1" pageScale="1" pageWidth="{80 + 4 * (width + gap)}" pageHeight="1150" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel>')


pages = [("Logical ERD (Phase II)", page("logical")), ("Physical ERD (Phase IV)", page("physical"))]
xml = ('<mxfile host="app.diagrams.net">' +
       "".join(f'<diagram id="p{i}" name="{a(n)}">{g}</diagram>' for i, (n, g) in enumerate(pages)) + "</mxfile>")
with open(OUT, "w", encoding="utf-8") as f:
    f.write(xml)

# a link that opens the file straight in draw.io (same packing as draw.io: url-encode, raw deflate, base64)
z = zlib.compressobj(9, zlib.DEFLATED, -15)
encoded = urllib.parse.quote(xml, safe="~()*!.'-_").encode("ascii")
packed = base64.b64encode(z.compress(encoded) + z.flush()).decode()
with open(os.path.join(HERE, "erd_link.txt"), "w") as f:
    f.write("https://app.diagrams.net/#R" + urllib.parse.quote(packed, safe=""))
print("saved", OUT, len(xml), "chars; link", len(packed), "chars")
