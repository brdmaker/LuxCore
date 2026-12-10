#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Tests for decal_place.py (stdlib unittest): python3 -m unittest test_decal_place -v"""

import math
import os
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decal_place as dp  # noqa: E402


def write_png(path, w, h, px_per_mm=None, alpha=True):
    """Minimal valid PNG (all transparent) with an optional pHYs chunk."""
    def chunk(t, b):
        return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xffffffff)
    ct = 6 if alpha else 2
    bpp = 4 if alpha else 3
    raw = b"".join(b"\0" + b"\0" * (w * bpp) for _ in range(h))
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
    if px_per_mm:
        ppm = int(round(px_per_mm * 1000))
        data += chunk(b"pHYs", struct.pack(">IIB", ppm, ppm, 1))
    data += chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


def plate_face(x0, x1, z0, z1, y, chamfer=3.0, holes=()):
    """Triangles of a front face at y (normal -y) with chamfered corners; holes approximated by
    leaving out the triangles of small squares (enough for the in-face test)."""
    pts = [(x0 + chamfer, z0), (x1 - chamfer, z0), (x1, z0 + chamfer), (x1, z1 - chamfer),
           (x1 - chamfer, z1), (x0 + chamfer, z1), (x0, z1 - chamfer), (x0, z0 + chamfer)]
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    tris = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
        # winding so the normal is -y: (b - a) x (c - a) along -y
        tris.append(((ax, y, az), (bx, y, bz), (cx, y, cz)))
    return tris


class TestPlanar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.png = os.path.join(self.tmp, "label.png")
        write_png(self.png, 39 * 4, 74 * 4, px_per_mm=4.0)   # 39 x 74 mm, coarse is fine here
        self.face = plate_face(67.25, 141.25, -8.0, 31.0, -143.0)

    def test_normal_points_out(self):
        n = dp.face_normal_at(self.face, [104, -143, 11])
        self.assertAlmostEqual(n[1], -1.0, places=6)

    def test_center_up_gives_readable_frame(self):
        m, info, warns = dp.build_mapping(
            {"center": [104.25, -143, 11.5], "up": "-x"}, self.face, self.png, "t")
        self.assertEqual(info["size_mm"], [39.0, 74.0])          # from the PNG's pHYs
        self.assertEqual([round(x, 6) for x in m.u], [0.0, 0.0, 39.0])   # right = +z
        self.assertEqual([round(x, 6) for x in m.v], [-74.0, 0.0, 0.0])  # up = -x
        n = info["normal"]
        self.assertGreater(dp.dot(dp.cross(m.u, m.v), n), 0)     # not mirrored from outside
        self.assertFalse([w for w in warns if "runs off" in w], warns)
        # the image centre maps to the texture centre
        u, t = m.uv([104.25, -143, 11.5])
        self.assertAlmostEqual(u, 0.5, places=6)
        self.assertAlmostEqual(t, 0.5, places=6)
        # image top-left (top = -x end, left = -z end) is texture (0, 0) in LuxCore terms
        u, t = m.uv([67.25, -143, -8.0])
        self.assertAlmostEqual(u, 0.0, places=6)
        self.assertAlmostEqual(t, 0.0, places=6)

    def test_overhang_is_reported_with_side(self):
        _, _, warns = dp.build_mapping(
            {"center": [104.25, -143, 21.5], "up": "-x"}, self.face, self.png, "t")   # 10 mm too far +z
        w = [w for w in warns if "runs off" in w]
        self.assertTrue(w, warns)
        self.assertIn("right edge", w[0])                         # +z is the image's right

    def test_mirrored_frame_is_reported(self):
        _, _, warns = dp.build_mapping(
            {"frame": {"origin": [67.25, -143, -8], "u": [0, 0, 39], "v": [74, 0, 0]}},
            self.face, self.png, "t")
        self.assertTrue([w for w in warns if "MIRRORED" in w], warns)

    def test_up_along_normal_is_an_error(self):
        with self.assertRaises(ValueError):
            dp.build_mapping({"center": [104, -143, 11], "up": "-y"}, self.face, self.png, "t")

    def test_aspect_mismatch_and_no_alpha(self):
        jpgish = os.path.join(self.tmp, "flat.png")
        write_png(jpgish, 100, 100, alpha=False)
        _, _, warns = dp.build_mapping({"center": [104, -143, 11], "up": "+z", "size": [40, 20]},
                                       self.face, jpgish, "t")
        self.assertTrue([w for w in warns if "stretched" in w], warns)
        self.assertTrue([w for w in warns if "no transparency" in w], warns)

    def test_width_only_keeps_aspect(self):
        _, info, _ = dp.build_mapping({"center": [104, -143, 11], "up": "-x", "width": 19.5},
                                      self.face, self.png, "t")
        self.assertEqual(info["size_mm"], [19.5, 37.0])


class TestLayoutMm(unittest.TestCase):
    def test_layout_mm_matches_texture_coordinates(self):
        """Artwork drawn at the layout mm that world_to_layout_mm gives lands on that world point:
        layout x = u * width, layout y = t * height for the exporter's mapping."""
        tmp = tempfile.mkdtemp()
        png = os.path.join(tmp, "l.png")
        write_png(png, 39 * 10, 74 * 10, px_per_mm=10.0)
        face = plate_face(67.25, 141.25, -8.0, 31.0, -143.0)
        spec = {"center": [104.25, -143, 11.5], "up": "-x", "normal": "-y"}
        m, info, _ = dp.build_mapping(spec, face, png, "t")
        pts = [[99.25, -143, 2.35], [135.25, -143, 2.35], [80, -143, 20]]
        mm = dp.world_to_layout_mm(pts, spec["center"], spec["up"], spec["normal"], info["size_mm"])
        for p, (x, y) in zip(pts, mm):
            u, t = m.uv(p)
            self.assertAlmostEqual(x, u * 39, places=2)
            self.assertAlmostEqual(y, t * 74, places=2)
        self.assertEqual(mm[0], (10.35, 32.0))                    # D18 light pipe on the PSU


class TestCylinder(unittest.TestCase):
    def test_wrap_around_axis(self):
        tmp = tempfile.mkdtemp()
        png = os.path.join(tmp, "strip.png")
        write_png(png, 400, 40, px_per_mm=10.0)                   # 40 x 4 mm
        r = 7.0
        tris = []
        for i in range(64):  # side of a cylinder r = 7, axis z through (45, 18), z 25..33
            a0, a1 = 2 * math.pi * i / 64, 2 * math.pi * (i + 1) / 64
            p0 = (45 + r * math.cos(a0), 18 + r * math.sin(a0))
            p1 = (45 + r * math.cos(a1), 18 + r * math.sin(a1))
            tris += [((p0[0], p0[1], 25), (p1[0], p1[1], 25), (p1[0], p1[1], 33)),
                     ((p0[0], p0[1], 25), (p1[0], p1[1], 33), (p0[0], p0[1], 33))]
        m, info, warns = dp.build_mapping(
            {"center": [45, 11, 29], "up": "+z", "wrap": "cylinder", "axis": "+z",
             "axis_point": [45, 18, 25]}, tris, png, "t")
        self.assertAlmostEqual(info["radius"], 7.0, places=6)
        u, t = m.uv([45, 11, 29])                                 # centre -> middle
        self.assertAlmostEqual(u, 0.5, places=6)
        self.assertAlmostEqual(t, 0.5, places=6)
        # a quarter turn towards +x (seen from outside at -y, +x is the image's right):
        # arc = r * pi/2 = 11.0 mm -> u = 0.5 + 11.0/40
        u, _ = m.uv([45 + 7, 18, 29])
        self.assertAlmostEqual(u, 0.5 + 7 * math.pi / 2 / 40, places=6)
        u, t = m.uv([45, 11, 31])                                 # 2 mm up = image top
        self.assertAlmostEqual(t, 0.0, places=6)


if __name__ == "__main__":
    unittest.main()
