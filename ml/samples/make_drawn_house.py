"""Drawn front view of a house on sky and grass, for photo_to_bricks.py.

    ml/.venv/bin/python ml/samples/make_drawn_house.py
"""
import cv2
import numpy as np

img = np.zeros((600, 600, 3), np.uint8)
img[:] = (235, 206, 170)                                   # sky (OpenCV colors are BGR)
img[520:] = (60, 140, 70)                                  # grass
parts = [
    ([(150, 300), (450, 300), (450, 550), (150, 550)], (200, 210, 230)),   # walls
    ([(120, 300), (200, 180), (400, 180), (480, 300)], (60, 60, 140)),     # hip roof
    ([(330, 110), (370, 110), (370, 200), (330, 200)], (90, 90, 100)),     # chimney
]
for poly, color in parts:
    cv2.fillPoly(img, [np.array(poly, np.int32)], color)
cv2.rectangle(img, (270, 430), (330, 550), (40, 60, 100), -1)  # door
cv2.imwrite("ml/samples/drawn_house.jpg", img)
print("ok")
