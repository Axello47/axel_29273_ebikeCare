"""Builds docs/business_process/EbikeCare_BPMN.drawio (Phase I business process, BPMN with swimlanes)
and bpmn_link.txt (a link that opens it in draw.io). Process: service check and battery swap of an e-moto."""
import base64, os, urllib.parse, zlib
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
X0, W = 40, 2420
LANES = [("Rider", 100, 180), ("Mechanic", 280, 200), ("EbikeCare system (Oracle)", 480, 260), ("Cooperative manager", 740, 160)]
CY = {"R": 190, "M": 380, "S": 560, "G": 820}  # lane centre lines
FILL = {"R": "#fff2cc", "M": "#d5e8d4", "S": "#dae8fc", "G": "#f8cecc"}
STROKE = {"R": "#d6b656", "M": "#82b366", "S": "#6c8ebf", "G": "#b85450"}

cells, n = [], [10]
def nid():
    n[0] += 1
    return "c%d" % n[0]

def cell(value, style, x, y, w, h, parent="1"):
    i = nid()
    cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%d" y="%d" width="%d" height="%d" as="geometry"/></mxCell>'
                 % (i, escape(value, {'"': "&quot;"}), style, parent, x, y, w, h))
    return i

def edge(src, dst, label="", exit=None, entry=None, pts=(), dashed=False):
    i = nid()
    st = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeWidth=1.5;fontSize=11;fontStyle=1;"
    if dashed:
        st = "edgeStyle=orthogonalEdgeStyle;html=1;dashed=1;endArrow=open;endFill=0;strokeColor=#666666;"
    if exit:
        st += "exitX=%s;exitY=%s;exitDx=0;exitDy=0;" % exit
    if entry:
        st += "entryX=%s;entryY=%s;entryDx=0;entryDy=0;" % entry
    wp = ""
    if pts:
        wp = "<Array as=\"points\">" + "".join('<mxPoint x="%d" y="%d"/>' % p for p in pts) + "</Array>"
    cells.append('<mxCell id="%s" value="%s" style="%s" edge="1" parent="1" source="%s" target="%s"><mxGeometry relative="1" as="geometry">%s</mxGeometry></mxCell>'
                 % (i, escape(label), st, src, dst, wp))

# title
cell("Phase I: Business process, service check and battery swap of an e-moto",
     "text;html=1;fontSize=18;fontStyle=1;align=left;verticalAlign=middle;", X0, 20, 1200, 30)
cell("Axel Shema, 29273, INSY 8311 Group C. BPMN with swimlanes. [RETRIEVE] / [CREATE] / [UPDATE] mark the steps that touch the Oracle database.",
     "text;html=1;fontSize=11;align=left;verticalAlign=middle;fontColor=#555555;", X0, 52, 1800, 24)

# lanes
for k, (name, y, h) in zip("RMSG", LANES):
    cell(name, "swimlane;horizontal=0;startSize=34;html=1;whiteSpace=wrap;fontStyle=1;fontSize=13;fillColor=%s;strokeColor=%s;swimlaneFillColor=#ffffff;"
         % (FILL[k], STROKE[k]), X0, y, W, h)

def task(k, x, text, tag=""):
    v = text.replace("\n", "<br>") + ("<br><font style='font-size:9px;color:#444'>%s</font>" % tag if tag else "")
    return cell(v, "rounded=1;arcSize=12;whiteSpace=wrap;html=1;fontSize=11;fillColor=%s;strokeColor=%s;strokeWidth=1.5;" % ("#ffffff", STROKE[k]),
                x - 65, CY[k] - 35, 130, 70)

def event(k, x, text, kind):
    st = {"start": "ellipse;html=1;strokeWidth=2;strokeColor=#2e7d32;fillColor=#ffffff;verticalLabelPosition=bottom;verticalAlign=top;fontSize=10;",
          "end": "ellipse;html=1;strokeWidth=4;strokeColor=#c62828;fillColor=#ffffff;verticalLabelPosition=bottom;verticalAlign=top;fontSize=10;",
          "timer": "ellipse;html=1;strokeWidth=2;strokeColor=#2e7d32;fillColor=#ffffff;verticalLabelPosition=bottom;verticalAlign=top;fontSize=10;"}[kind]
    i = cell(text, st, x - 18, CY[k] - 18, 36, 36)
    if kind == "timer":  # clock face inside the start event
        cell("", "ellipse;html=1;strokeColor=#2e7d32;fillColor=none;", x - 11, CY[k] - 11, 22, 22)
        cell("", "endArrow=none;html=1;", x, CY[k], 0, 0)
        cells.pop()
        cell("&#8986;", "text;html=1;fontSize=11;align=center;verticalAlign=middle;", x - 11, CY[k] - 11, 22, 22)
    return i

def gate(k, x, label, above=False):
    i = cell("X", "rhombus;html=1;strokeWidth=2;fontStyle=1;fontSize=16;fillColor=#ffffff;strokeColor=%s;" % STROKE[k], x - 32, CY[k] - 32, 64, 64)
    ly = CY[k] - 32 - 34 if above else CY[k] + 34
    cell(label, "text;html=1;fontSize=11;fontStyle=1;align=center;verticalAlign=middle;whiteSpace=wrap;", x - 60, ly, 120, 32)
    return i

def store(x, text="Oracle"):
    return cell(text, "shape=cylinder3;boundedLbl=1;size=7;html=1;fontSize=9;fillColor=#fff2cc;strokeColor=#d6b656;", x - 20, CY["S"] + 52, 40, 46)

# ---- rider / mechanic / system flow
start = event("R", 120, "Bike arrives at garage", "start")
hand = task("R", 250, "Hand over bike, give odometer")
look = task("M", 420, "Look up bike by plate")
show = task("S", 570, "Show bike, battery and history", "[RETRIEVE]")
comp = task("S", 740, "Compute km to service and battery health", "[RETRIEVE]")
g1 = gate("M", 900, "Service due?")
svc = task("M", 1040, "Do the service, record the job")
logs = task("S", 1180, "log_service: save job, update bike", "[CREATE] [UPDATE]")
g2 = gate("S", 1320, "Odometer valid?", above=True)
g3 = gate("M", 1470, "Battery worn?", above=True)
swap = task("M", 1620, "Take battery from depot, swap it")
asg = task("S", 1770, "assign_battery: check and save swap", "[UPDATE]")
g4 = gate("S", 1920, "Health at least 20%?", above=True)
aud = task("S", 2070, "Write audit row", "[CREATE] audit_log")
insp = task("M", 2200, "Fill inspection checklist", "[CREATE] inspection")
coll = task("R", 2330, "Collect the bike")
end1 = event("R", 2425, "Done", "end")

edge(start, hand)
edge(hand, look, exit=("0.5", "1"), entry=("0", "0.5"), pts=((250, 380),))
edge(look, show, exit=("1", "0.5"), entry=("0.5", "0"), pts=((570, 380),))
edge(show, comp)
edge(comp, g1, exit=("0.5", "0"), entry=("0.5", "1"), pts=((740, 450), (900, 450)))
edge(g1, svc, "Yes")
edge(svc, logs, exit=("0.5", "1"), entry=("0", "0.5"), pts=((1040, 560),))
edge(logs, g2)
edge(g2, svc, "No: error -20003, correct it", exit=("0.5", "1"), entry=("0.5", "1"), pts=((1320, 690), (1040, 690)))
edge(g2, g3, "Yes", exit=("1", "0.5"), entry=("0", "0.5"), pts=((1400, 560), (1400, 380)))
edge(g1, g3, "No: no service needed", exit=("0.5", "0"), entry=("0", "0.5"), pts=((900, 300), (1400, 300), (1400, 380)))
edge(g3, swap, "Yes")
edge(swap, asg, exit=("0.5", "1"), entry=("0", "0.5"), pts=((1620, 560),))
edge(asg, g4)
edge(g4, swap, "No: rejected, error -20001, pick another", exit=("0.5", "1"), entry=("0.5", "1"), pts=((1920, 690), (1620, 690)))
edge(g4, aud, "Yes")
edge(aud, insp, exit=("0.5", "0"), entry=("0", "0.5"), pts=((2070, 380),))
edge(g3, insp, "No: battery is fine", exit=("0.5", "1"), entry=("0.5", "1"), pts=((1470, 455), (2200, 455)))
edge(insp, coll, exit=("1", "0.5"), entry=("0.5", "1"), pts=((2330, 380),))
edge(coll, end1)

# ---- manager flow (timer)
tmr = event("G", 250, "Every morning", "timer")
rep = task("S", 420, "Run overdue report (cursor)", "[RETRIEVE]")
dec = task("G", 420, "Decide which bikes to call in")
end2 = event("G", 580, "Riders called", "end")
edge(tmr, rep, exit=("0.5", "0"), entry=("0", "0.5"), pts=((250, 560),))
edge(rep, dec)
edge(dec, end2)

# ---- Oracle data stores with dashed associations
for t, x in ((show, 570), (comp, 740), (logs, 1180), (asg, 1770), (aud, 2070)):
    s = store(x)
    edge(t, s, dashed=True, exit=("0.5", "1"), entry=("0.5", "0"))

# ---- legend
cell("Legend: green circle = start (clock = timer), red thick circle = end, X diamond = exclusive gateway (decision), rounded box = task, "
     "cylinder = Oracle database (dashed line = data read or written), error numbers come from the PL/SQL package and triggers.",
     "text;html=1;whiteSpace=wrap;fontSize=10;align=left;verticalAlign=top;fontColor=#555555;", X0, 910, 1700, 40)

xml = ('<mxfile host="app.diagrams.net"><diagram id="bpmn" name="Business process (Phase I)">'
       '<mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
       'pageScale="1" pageWidth="2600" pageHeight="1000" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
       + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")
out = os.path.join(HERE, "EbikeCare_BPMN.drawio")
with open(out, "w", encoding="utf-8") as f:
    f.write(xml)
raw = zlib.compressobj(9, zlib.DEFLATED, -15)
packed = base64.b64encode(raw.compress(urllib.parse.quote(xml, safe="").encode()) + raw.flush()).decode()
with open(os.path.join(HERE, "bpmn_link.txt"), "w") as f:
    f.write("https://app.diagrams.net/#R" + urllib.parse.quote(packed, safe=""))
print("saved", out, len(xml))
