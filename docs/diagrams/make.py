"""
Draws the four Developer's Manual diagrams as SVG files in this folder:
fig1 pipeline, fig2 data flow, fig3 planned 3D sequence, fig4 use cases.

    python3 docs/diagrams/make.py          # writes fig1..fig4 .svg and .html
    sh docs/diagrams/render.sh             # turns the .html files into PNGs with Chrome
"""
import html, os
OUT = os.path.dirname(os.path.abspath(__file__))
FONT = "Helvetica, Arial, sans-serif"
C = {"web": ("#e8f0fb", "#2f5d9e"), "ml": ("#e7f4ea", "#2e7d45"), "pipe": ("#fdf0e2", "#b5651d"),
     "data": ("#f2f2f2", "#555555"), "ext": ("#f5ecf8", "#7b3f99"), "user": ("#ffffff", "#333333")}
def esc(s): return html.escape(s)
def text(x, y, s, size=15, weight="normal", anchor="middle", fill="#222", italic=False):
    st = ' font-style="italic"' if italic else ''
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" font-family="{FONT}" stroke="white" stroke-width="4" stroke-linejoin="round" paint-order="stroke"{st}>{esc(s)}</text>'
def box(x, y, w, h, kind, lines, dashed=False, title_size=15, r=8):
    f, s = C[kind]; d = ' stroke-dasharray="7 5"' if dashed else ''
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="2"{d}/>']
    n = len(lines); lh = 19; y0 = y + h / 2 - (n - 1) * lh / 2 + 5
    for i, l in enumerate(lines):
        out.append(text(x + w / 2, y0 + i * lh, l, title_size if i == 0 else 13, "bold" if i == 0 else "normal", fill=s if i == 0 else "#333"))
    return ''.join(out)
def arrow(x1, y1, x2, y2, label=None, dashed=False, lx=None, ly=None, color="#444", anchor="middle", both=False):
    d = ' stroke-dasharray="7 5"' if dashed else ''
    ms = ' marker-start="url(#ah2)"' if both else ''
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.8" marker-end="url(#ah)"{ms}{d}/>'
    if label:
        lx = (x1 + x2) / 2 if lx is None else lx; ly = (y1 + y2) / 2 - 7 if ly is None else ly
        for i, l in enumerate(label.split('\n')):
            s += text(lx, ly + i * 16, l, 12.5, anchor=anchor, fill="#333")
    return s
DEFS = '<defs><marker id="ah" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#444"/></marker><marker id="ah2" markerWidth="10" markerHeight="8" refX="1" refY="4" orient="auto"><path d="M10,0 L0,4 L10,8 z" fill="#444"/></marker></defs>'
def svg(w, h, body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="white"/>{DEFS}{body}</svg>'
def legend(x, y, items):
    out = []
    for i, (kind, label, dashed) in enumerate(items):
        f, s = C[kind]; d = ' stroke-dasharray="5 4"' if dashed else ''
        out.append(f'<rect x="{x}" y="{y + i*24}" width="22" height="15" rx="3" fill="{f}" stroke="{s}" stroke-width="1.6"{d}/>')
        out.append(text(x + 30, y + i*24 + 12, label, 12.5, anchor="start", fill="#333"))
    return ''.join(out)

# Figure 1: pipeline
b = []
b.append(box(20, 70, 110, 70, "user", ["House photo", "front view"]))
steps = [("1. Cut out", ["background removal", "rembg + u2net"], "cutout.png"),
         ("2. 3D model", ["walls, roof, chimney", "gen_model.py"], "house.glb"),
         ("3. Brick grid", ["16, 20 or 24 studs", "hollow 2-stud walls"], "occupancy.npz"),
         ("4. Pick bricks", ["fewest pieces, staggered", "OR-Tools, 20 shapes"], "bricks.npz, bricks.glb"),
         ("5. Parts list", ["store IDs and prices", "base plate added"], "bom.json, report.json")]
x = 165; W = 165
for i, (t, sub, out) in enumerate(steps):
    b.append(box(x, 55, W, 100, "pipe", [t] + sub))
    b.append(arrow(x + W / 2, 155, x + W / 2, 195))
    b.append(f'<rect x="{x+8}" y="197" width="{W-16}" height="30" rx="4" fill="#f2f2f2" stroke="#888" stroke-width="1.2"/>')
    b.append(text(x + W / 2, 217, out, 12.5, fill="#333"))
    if i == 0: b.append(arrow(130, 105, x, 105))
    else: b.append(arrow(x - 25, 105, x, 105))
    x += W + 25
b.append(text(560, 30, "one_photo/", 13, "bold", fill="#b5651d"))
b.append(f'<line x1="165" y1="40" x2="520" y2="40" stroke="#b5651d" stroke-width="1.5"/><line x1="545" y1="40" x2="710" y2="40" stroke="#b5651d" stroke-width="1.5"/><line x1="735" y1="40" x2="1090" y2="40" stroke="#b5651d" stroke-width="1.5"/>')
b = [s for s in b]
b.append(text(342, 30, "one_photo/", 13, "bold", fill="#b5651d"))
b.append(text(627, 30, "mesh_voxel/", 13, "bold", fill="#b5651d"))
b.append(text(912, 30, "brick_optimizer/", 13, "bold", fill="#b5651d"))
b.append(text(560, 262, "Each step writes the file shown under it. All steps live in ml/src/ptb_ml/.", 13, fill="#555", italic=True))
fig1 = svg(1110, 280, ''.join(b).replace(text(560, 30, "one_photo/", 13, "bold", fill="#b5651d"), '', 1))

# Figure 2: data flow
b = []
b.append(box(10, 150, 110, 80, "user", ["User", "web browser"]))
b.append(box(230, 140, 170, 100, "web", ["Website", "Next.js, port 3000", "proxy routes app/api/"]))
b.append(box(230, 10, 170, 70, "ext", ["Clerk", "sign-in accounts"]))
b.append(box(500, 140, 170, 100, "ml", ["ML service", "FastAPI, port 8000", "ml/app.py"]))
b.append(box(740, 155, 120, 70, "data", ["Redis", "job queue"]))
b.append(box(930, 140, 190, 100, "ml", ["Background worker", "Celery, ml/tasks.py", "run_mosaic_job"]))
b.append(box(930, 10, 190, 80, "pipe", ["Photo to brick pipeline", "ml/src/ptb_ml/", "not connected yet"], dashed=True))
b.append('<rect x="500" y="320" width="620" height="120" rx="10" fill="none" stroke="#888" stroke-width="1.5" stroke-dasharray="3 3"/>')
b.append(text(512, 340, "Data stores", 13, "bold", anchor="start", fill="#555"))
b.append(box(540, 352, 230, 72, "data", ["PostgreSQL", "jobs table"]))
b.append(box(850, 352, 230, 72, "data", ["File storage", "local folder or S3"]))
b.append(arrow(120, 178, 230, 178, "photo,\ndetail level", ly=150))
b.append(arrow(230, 205, 120, 205, "mosaic, parts\nlist, progress", ly=224))
b.append(arrow(270, 140, 270, 80, "sign in", lx=262, ly=115, anchor="end"))
b.append(arrow(360, 80, 360, 140, "user token", lx=368, ly=115, anchor="start"))
b.append(arrow(400, 175, 500, 175, "upload, job ID", ly=166))
b.append(arrow(500, 210, 400, 210, "status, result", ly=228))
b.append(arrow(670, 190, 740, 190, "queue job", ly=180))
b.append(arrow(860, 190, 930, 190, "take job", ly=180))
b.append(arrow(1025, 140, 1025, 90, "will call", lx=1033, ly=120, anchor="start", dashed=True))
b.append(arrow(585, 240, 585, 320, "job records,\nuploaded photo", lx=593, ly=270, anchor="start"))
b.append(arrow(1025, 240, 1025, 320, "stage, progress,\nresults", lx=1017, ly=270, anchor="end"))
b.append(legend(10, 330, [("web", "Website", False), ("ml", "ML service", False), ("pipe", "Pipeline (planned link)", True), ("data", "Data stores", False), ("ext", "Outside service", False)]))
fig2 = svg(1140, 460, ''.join(b))

# Figure 3: sequence (planned 3D flow)
lanes = [("User", "user"), ("Website", "web"), ("ML service", "ml"), ("Redis queue", "data"), ("Worker", "ml"), ("Database, storage", "data")]
X = [90, 280, 470, 660, 850, 1050]
H = 700
b = []
for (n, k), x in zip(lanes, X):
    b.append(box(x - 80, 15, 160, 44, k, [n]))
y = 95
def msg(a, c, label, dashed=False):
    global y
    s = arrow(X[a], y, X[c], y, label, dashed=dashed, ly=y - 7)
    y += 46
    return s
def self_note(a, label):
    global y
    s = f'<path d="M{X[a]},{y-12} h40 v24 h-38" fill="none" stroke="#444" stroke-width="1.8" marker-end="url(#ah)"/>' + text(X[a] + 48, y + 4, label, 12.5, anchor="start", fill="#333")
    y += 46
    return s
b.append(msg(0, 1, "1. upload a house photo, pick a size"))
b.append(msg(1, 2, "2. POST /api/jobs/3d (via proxy route)"))
b.append(msg(2, 5, "3. save photo, create job (queued)"))
b.append(msg(2, 3, "4. queue the job"))
b.append(msg(2, 1, "5. job ID", dashed=True))
b.append(msg(3, 4, "6. worker takes the job"))
lt = y - 20
b.append(self_note(4, "7. cut out, 3D model, grid, bricks"))
b.append(msg(4, 5, "8. save stage and progress after each step"))
b.append(f'<rect x="{X[1]-70}" y="{y-40}" width="{X[2]-X[1]+140}" height="{110}" fill="none" stroke="#7b3f99" stroke-width="1.4" rx="6"/>')
b.append(text(X[1] - 62, y - 24, "loop every 2 s until completed", 12, "bold", anchor="start", fill="#7b3f99"))
y += 14
b.append(msg(1, 2, "9. GET /api/jobs/3d/{id}"))
b.append(msg(2, 1, "10. status, stage, progress", dashed=True))
y += 6
b.append(msg(4, 5, "11. save bricks.glb, bom.json; mark completed"))
b.append(msg(1, 2, "12. GET /api/jobs/3d/{id}/glb and parts list"))
b.append(msg(2, 1, "13. brick model, parts list, order total", dashed=True))
b.append(msg(1, 0, "14. show the brick model and parts list", dashed=True))
b.insert(0, ''.join(f'<line x1="{x}" y1="59" x2="{x}" y2="{y-20}" stroke="#999" stroke-width="1.4" stroke-dasharray="4 4"/>' for x in X))
b.append(text(600, y + 8, "Planned flow (Section 6.1). Today the same pattern runs for 2D mosaics through POST /api/jobs.", 13, fill="#555", italic=True))
fig3 = svg(1160, y + 30, ''.join(b))

# Figure 4: use cases
b = []
def actor(x, y, name):
    return (f'<circle cx="{x}" cy="{y}" r="14" fill="white" stroke="#333" stroke-width="2"/>'
            f'<line x1="{x}" y1="{y+14}" x2="{x}" y2="{y+52}" stroke="#333" stroke-width="2"/>'
            f'<line x1="{x-22}" y1="{y+28}" x2="{x+22}" y2="{y+28}" stroke="#333" stroke-width="2"/>'
            f'<line x1="{x}" y1="{y+52}" x2="{x-18}" y2="{y+80}" stroke="#333" stroke-width="2"/>'
            f'<line x1="{x}" y1="{y+52}" x2="{x+18}" y2="{y+80}" stroke="#333" stroke-width="2"/>'
            + text(x, y + 102, name, 14, "bold"))
def uc(cx, cy, label, planned=False):
    d = ' stroke-dasharray="7 5"' if planned else ''
    f, s = (C["pipe"] if planned else C["web"])
    out = f'<ellipse cx="{cx}" cy="{cy}" rx="150" ry="34" fill="{f}" stroke="{s}" stroke-width="2"{d}/>'
    ls = label.split('\n')
    for i, l in enumerate(ls): out += text(cx, cy + 5 - (len(ls) - 1) * 9 + i * 18, l, 14, fill="#222")
    return out
b.append('<rect x="200" y="20" width="560" height="560" rx="10" fill="none" stroke="#555" stroke-width="2"/>')
b.append(text(480, 48, "BrickLab", 16, "bold"))
U = [(480, 100, "Sign In", False), (480, 185, "Create a 2D Mosaic", False), (480, 270, "Manage My Builds", False),
     (480, 355, "Upload a House Photo\n(planned)", True), (480, 440, "Generate the 3D Model\nand Bricks (planned)", True),
     (480, 525, "View the Brick Model\nand Parts List (planned)", True)]
for cx, cy, l, p in U: b.append(uc(cx, cy, l, p))
b.append(actor(90, 230, "User"))
for cx, cy, l, p in U:
    if not l.startswith("Generate"):
        b.append(f'<line x1="115" y1="270" x2="{cx-150}" y2="{cy}" stroke="#333" stroke-width="1.6"/>')
b.append(actor(880, 380, "Background worker"))
b.append(f'<line x1="855" y1="420" x2="630" y2="440" stroke="#333" stroke-width="1.6"/>')
def dep(y1, y2, label="needs"):
    return (f'<line x1="640" y1="{y1}" x2="640" y2="{y2}" stroke="#666" stroke-width="1.4" stroke-dasharray="5 4" marker-end="url(#ah)"/>'
            + text(648, (y1 + y2) / 2 + 4, label, 12, anchor="start", fill="#555", italic=True))
b.append(dep(460, 375)); b.append(dep(545, 462))
b.append(legend(20, 470, [("web", "Works today", False), ("pipe", "Planned", True)]))
b.append(text(20, 545, "Dashed arrow: needs the", 12.5, anchor="start", fill="#555", italic=True))
b.append(text(20, 562, "case it points to. Every", 12.5, anchor="start", fill="#555", italic=True))
b.append(text(20, 579, "case needs Sign In first.", 12.5, anchor="start", fill="#555", italic=True))
fig4 = svg(1010, 600, ''.join(b))

for n, s in [("fig1", fig1), ("fig2", fig2), ("fig3", fig3), ("fig4", fig4)]:
    open(os.path.join(OUT, n + ".svg"), "w").write(s)
    w = s.split('width="')[1].split('"')[0]; h = s.split('height="')[1].split('"')[0]
    open(os.path.join(OUT, n + ".html"), "w").write(f'<html><body style="margin:0">{s}</body></html>')
    print(n, w, h)
