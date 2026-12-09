"""
Front photo of a house -> cut-out -> 3D model -> bricks and parts list, in one command.

    PYTHONPATH=ml/src ml/.venv/bin/python ml/scripts/photo_to_bricks.py house.jpg --studs 16

Writes into --out (default ml/tmp/<photo name>/): cutout.png, debug.png, house.glb, and
bricks/ with occupancy.npz, bricks.npz, bricks.glb, bom.json and report.json.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from types import SimpleNamespace

from ptb_ml.one_photo.bg_remover import remove_background
from ptb_ml.one_photo.gen_model import gen_model

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_to_bricks import _optimized  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("photo", type=Path)
    ap.add_argument("--studs", type=int, choices=[16, 20, 24], default=16)
    ap.add_argument("--hollow", type=int, default=2, help="wall studs; 0 = solid")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    if not args.photo.exists():
        raise SystemExit(f"No such photo: {args.photo}")

    out = args.out or Path("ml/tmp") / args.photo.stem
    out.mkdir(parents=True, exist_ok=True)
    t = time.perf_counter()

    print("1/3 cutting the house out of the background")
    cutout = remove_background(args.photo, out / "cutout.png")
    print("2/3 making the 3D model")
    glb = gen_model(cutout, out / "house.glb", debug_img=out / "debug.png")
    print("3/3 turning the model into bricks")
    report = _optimized(SimpleNamespace(mesh=glb, studs=args.studs, up="y", hollow=args.hollow), out / "bricks")

    order = report["order"]
    print(f"\n{report['total_pieces']} pieces including the base plate, "
          f"order total {order['total']} {order['currency']}, {time.perf_counter() - t:.1f} s")
    print(", ".join(f"{k} x{v}" for k, v in report["parts"].items()))
    if order.get("lines_out_of_stock"):
        print(f"Out of stock in the store: {order['lines_out_of_stock']} line(s), see bom.json")
    print(f"Files in {out}/")


if __name__ == "__main__":
    main()
