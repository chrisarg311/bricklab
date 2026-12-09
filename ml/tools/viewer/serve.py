"""
Local viewer: 3D model (.glb) -> brick grid -> brick model, with the parts list.

    PYTHONPATH=ml/src ml/.venv/bin/python ml/tools/viewer/serve.py
    open http://localhost:8765

Standard-library HTTP server; the page sends a .glb, the server runs mesh_voxel and
brick_optimizer, and returns the grid and bricks for the browser to draw.
"""
from __future__ import annotations

import base64
import os
import json
import tempfile
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np

from ptb_ml.brick_optimizer import BrickOptReq, BrickOptSettings, run_brick_optimization
from ptb_ml.mesh_voxel import MeshVoxelReq, MeshVoxelSettings, run_mesh_voxelization

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SAMPLE_DIRS = [ROOT / "ml/samples"]
WORK = Path(tempfile.mkdtemp(prefix="brick_viewer_"))
PORT = int(os.environ.get("PORT", 8765))


def samples() -> list[dict]:
    out = []
    for d in SAMPLE_DIRS:
        for p in sorted(d.glob("*.glb")):
            out.append({"name": p.name, "path": str(p.relative_to(ROOT))})
    return out


def run(glb: Path, studs: int, up: str) -> dict:
    job = WORK / uuid.uuid4().hex[:8]
    t0 = time.perf_counter()
    vox = run_mesh_voxelization(
        MeshVoxelReq(job_id=job.name, mesh_path=glb, output_dir=job),
        MeshVoxelSettings(target_studs=studs, up_axis=up, hollow_wall_studs=2,
                          snap_to_courses=True, floor=False),
    )
    if not vox.ok:
        return {"error": vox.error}
    t1 = time.perf_counter()
    res = run_brick_optimization(BrickOptReq(job_id=job.name, voxel_path=vox.voxel_path, output_dir=job),
                                 BrickOptSettings())
    if not res.ok:
        return {"error": res.error}
    t2 = time.perf_counter()

    d = np.load(vox.voxel_path)
    occ, col = d["occupancy"], d["colors"]
    cells = np.argwhere(occ)
    rgb = col[occ]
    pal, idx = np.unique(rgb, axis=0, return_inverse=True)
    grid = np.hstack([cells, idx.reshape(-1, 1)]).astype(np.uint16)

    bd = np.load(res.bricks_path)
    bricks = bd["bricks"]
    bom = json.loads(Path(res.bom_path).read_text())
    return {
        "grid": {
            "shape": [int(v) for v in occ.shape],
            "palette": ["#%02x%02x%02x" % tuple(int(c) for c in p) for p in pal],
            "cells": base64.b64encode(grid.tobytes()).decode(),        # uint16 x,y,z,colorIdx
        },
        "bricks": bricks.astype(int).tolist(),                         # x,y,z,w,d,h,r,g,b
        "bom": bom["entries"],
        "order": bom["order"],
        "stats": {
            "pieces": res.num_bricks,
            "unique_parts": bom["unique_parts"],
            "dropped": res.num_dropped,
            "base_plate": bom["base_plate"],
            "cells": int(occ.sum()),
            "grid": f"{occ.shape[0]} × {occ.shape[2]} studs, {occ.shape[1]} plates tall",
            "voxel_s": round(t1 - t0, 2),
            "bricks_s": round(t2 - t1, 2),
        },
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(code, json.dumps(obj).encode(), "application/json")

    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            self._send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif url.path == "/api/samples":
            self._json(samples())
        elif url.path == "/sample":
            rel = parse_qs(url.query).get("path", [""])[0]
            p = (ROOT / rel).resolve()
            if p.suffix != ".glb" or not any(p.parent == d.resolve() for d in SAMPLE_DIRS) or not p.exists():
                return self._json({"error": "not found"}, 404)
            self._send(200, p.read_bytes(), "model/gltf-binary")
        else:
            self._json({"error": "not found"}, 404)

    def do_POST(self) -> None:
        url = urlparse(self.path)
        if url.path != "/api/run":
            return self._json({"error": "not found"}, 404)
        q = parse_qs(url.query)
        studs = int(q.get("studs", ["16"])[0])
        up = q.get("up", ["y"])[0]
        if studs not in (12, 16, 20, 24) or up not in ("y", "z"):
            return self._json({"error": "bad parameters"}, 400)
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if body[:4] != b"glTF":
            return self._json({"error": "not a .glb file"}, 400)
        glb = WORK / f"{uuid.uuid4().hex[:8]}.glb"
        glb.write_bytes(body)
        try:
            self._json(run(glb, studs, up))
        except Exception as e:                       # report any pipeline failure to the page
            self._json({"error": f"{type(e).__name__}: {e}"}, 500)

    def log_message(self, fmt, *args) -> None:
        print("  " + fmt % args)


if __name__ == "__main__":
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        raise SystemExit(f"Port {PORT} is busy: the viewer is probably already running. "
                         f"Open http://localhost:{PORT}, or stop the other one with: kill $(lsof -ti tcp:{PORT})")
    print(f"Brick viewer on http://localhost:{PORT}  (Ctrl+C to stop)")
    server.serve_forever()
