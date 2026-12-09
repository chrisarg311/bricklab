"""Synthetic test model: L-shaped house, colored, Y-up glb.

    ml/.venv/bin/python ml/samples/make_l_house.py
"""
import numpy as np, trimesh

def box(lo, hi, rgb):
    lo, hi = np.array(lo, float), np.array(hi, float)
    m = trimesh.creation.box(extents=hi - lo); m.apply_translation((lo + hi) / 2)
    m.visual.face_colors = [*rgb, 255]; return m

def gable(x0, x1, z0, z1, y0, h, rgb, ridge="x"):
    if ridge == "x":
        zm = (z0 + z1) / 2
        v = [[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y0+h,zm],[x1,y0+h,zm]]
    else:
        xm = (x0 + x1) / 2
        v = [[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[xm,y0+h,z0],[xm,y0+h,z1]]
    m = trimesh.convex.convex_hull(np.array(v)); m.visual.face_colors = [*rgb, 255]; return m

WALL, ROOF, DOOR, WIN, CHIM = (190, 70, 50), (70, 70, 75), (100, 60, 35), (150, 200, 230), (120, 110, 100)
parts = [
    box([0,0,0],[12,4,6], WALL),                  # main block
    box([0,0,6],[5,4,11], WALL),                  # wing (L)
    gable(-0.4,12.4,-0.4,6.4,4,3, ROOF, "x"),
    gable(-0.4,5.4,6,11.4,4,3, ROOF, "z"),
    box([7,0,-0.35],[8.6,2.6,0.02], DOOR),         # front door
    box([2,1.4,-0.35],[4,3,0.02], WIN),            # front windows
    box([9.6,1.4,-0.35],[11.2,3,0.02], WIN),
    box([9,5,2.2],[10,8.2,3.2], CHIM),             # chimney
]
trimesh.Scene(parts).export("ml/samples/l_house.glb")
print("ok")
