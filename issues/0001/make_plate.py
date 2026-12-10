#!/usr/bin/env python3
"""Writes plate.stl: a 3 mm thick rectangular plate (200 x 81.4 mm) with the four corners chamfered 3 mm,
the part on which the white edge lines were seen. Stdlib only. Usage: make_plate.py plate.stl"""
import struct, sys
L, W, T, C = 200.0, 81.4, 3.0, 3.0
x, y = L / 2, W / 2
poly = [(-x + C, -y), (x - C, -y), (x, -y + C), (x, y - C), (x - C, y), (-x + C, y), (-x, y - C), (-x, -y + C)]
tris = []
def n(a, b, c):
    u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
    return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
# caps: fan from the centre (polygon is convex)
for z, flip in ((T, False), (0.0, True)):
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        t = [(0, 0, z), (a[0], a[1], z), (b[0], b[1], z)]
        tris.append(t[::-1] if flip else t)
for i in range(len(poly)):
    a, b = poly[i], poly[(i + 1) % len(poly)]
    p = [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], T), (a[0], a[1], T)]
    tris += [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]
with open(sys.argv[1], "wb") as f:
    f.write(b"plate".ljust(80, b"\0")); f.write(struct.pack("<I", len(tris)))
    for t in tris:
        f.write(struct.pack("<12fH", *n(*t), *t[0], *t[1], *t[2], 0))
