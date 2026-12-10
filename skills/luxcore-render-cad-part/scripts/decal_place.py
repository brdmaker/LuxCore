# SPDX-License-Identifier: Apache-2.0
"""Placing an image (decal, screen content) on a face of a CAD mesh: stdlib only.

An image is placed by a *mapping* from world points to texture coordinates. Two kinds:
  planar    origin / u / v in world mm (u = image width vector, v = image height vector)
  cylinder  the image wrapped around a cylinder axis (labels on round parts)

`build_mapping()` turns a user spec into a mapping, choosing the orientation so the image
reads correctly from OUTSIDE the face (never mirrored), and returns warnings about mistakes
agents commonly make (mirrored frame, aspect mismatch, decal off the face, low resolution,
no transparency).

Spec keys (render.json "decals" / image "emitters"):
  center   [x,y,z]  where the image centre goes, on or near the face (world mm)
  up       [x,y,z] or "+z", "-x", ...: the world direction that is 'up' in the image; it is
           projected onto the face. Default: +z, or +y when the face is horizontal.
  size     [w,h] mm | width: w | height: h   (missing values come from the PNG's physical
           size written by make_decal.py, else from its pixel aspect)
  normal   [x,y,z] or "-y" ...: optional hint, picks the face whose normal matches
  wrap     "cylinder" with axis [x,y,z] and axis_point [x,y,z] (a point on the axis)
  frame    {origin,u,v}: the old explicit form, still accepted (checked for mirroring)
"""

import math
import struct

AXES = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0),
        "+z": (0, 0, 1), "-z": (0, 0, -1), "x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}


def vec(v):
    if isinstance(v, str):
        if v.lower() not in AXES:
            raise ValueError(f"direction {v!r}: use [x,y,z] or one of {sorted(AXES)}")
        return list(AXES[v.lower()])
    return [float(x) for x in v]


def sub(a, b): return [a[i] - b[i] for i in range(3)]
def add(a, b): return [a[i] + b[i] for i in range(3)]
def mul(a, k): return [a[i] * k for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a): return math.sqrt(dot(a, a))


def unit(a):
    n = norm(a)
    return [x / n for x in a] if n > 0 else [0.0, 0.0, 0.0]


def png_info(path):
    """(width px, height px, px per mm or None, has alpha) from a PNG header, without Pillow."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos = 8
    w = h = None
    ppm = None
    alpha = False
    color_type = None
    while pos + 8 <= len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h = struct.unpack(">II", body[:8])
            color_type = body[9]
            alpha = color_type in (4, 6)
        elif typ == b"pHYs":
            px, py, unit_ = struct.unpack(">IIB", body[:9])
            if unit_ == 1 and px > 0:  # pixels per metre
                ppm = px / 1000.0
        elif typ == b"tRNS":
            alpha = True
        elif typ == b"IEND":
            break
        pos += 12 + ln
    return {"width": w, "height": h, "px_per_mm": ppm, "alpha": alpha}


class Planar:
    kind = "planar"

    def __init__(self, origin, u, v):
        self.origin, self.u, self.v = origin, u, v
        self.uu = dot(u, u) or 1.0
        self.vv = dot(v, v) or 1.0

    def uv(self, p):
        """Texture coordinates; LuxCore reads image row 0 at t = 0, so t = 1 - v."""
        d = sub(p, self.origin)
        return (dot(d, self.u) / self.uu, 1.0 - dot(d, self.v) / self.vv)

    def frame(self):
        return {"origin": [round(x, 4) for x in self.origin], "u": [round(x, 4) for x in self.u],
                "v": [round(x, 4) for x in self.v]}


class Cylinder:
    kind = "cylinder"

    def __init__(self, axis, axis_point, center, right, up, w, h):
        self.a = unit(axis)
        self.p0 = axis_point
        radial = sub(sub(center, axis_point), mul(self.a, dot(sub(center, axis_point), self.a)))
        self.r = norm(radial)
        self.e1 = unit(radial)                 # angle 0 direction (through the centre)
        self.e2 = cross(self.a, self.e1)       # direction of increasing angle at the centre
        self.c_axis = dot(sub(center, axis_point), self.a)
        self.w, self.h = w, h
        # image right/up as combinations of (arc direction e2, axis direction a) at the centre
        self.R = (dot(right, self.e2), dot(right, self.a))
        self.U = (dot(up, self.e2), dot(up, self.a))

    def uv(self, p):
        d = sub(p, self.p0)
        z = dot(d, self.a) - self.c_axis
        rad = sub(d, mul(self.a, dot(d, self.a)))
        ang = math.atan2(dot(rad, self.e2), dot(rad, self.e1))
        s = ang * self.r
        x = self.R[0] * s + self.R[1] * z
        y = self.U[0] * s + self.U[1] * z
        return (x / self.w + 0.5, 1.0 - (y / self.h + 0.5))

    def frame(self):
        return {"wrap": "cylinder", "radius": round(self.r, 4), "axis": [round(x, 4) for x in self.a]}


def face_normal_at(tris, center):
    """Unit normal of the face triangle nearest to center (area-weighted triangle normal)."""
    best, bn = math.inf, [0.0, 0.0, 1.0]
    for t in tris:
        c = [sum(v[i] for v in t) / 3 for i in range(3)]
        d = norm(sub(c, center))
        if d < best:
            n = cross(sub(t[1], t[0]), sub(t[2], t[0]))
            if norm(n) > 0:
                best, bn = d, unit(n)
    return bn


def point_in_face(p, tris, n, tol):
    """Is p (in the face plane) inside one of the face's triangles (2D test in the plane)?"""
    for t in tris:
        if abs(dot(sub(p, t[0]), n)) > tol:
            continue
        a, b, c = t
        v0, v1, v2 = sub(c, a), sub(b, a), sub(p, a)
        d00, d01, d02, d11, d12 = dot(v0, v0), dot(v0, v1), dot(v0, v2), dot(v1, v1), dot(v1, v2)
        den = d00 * d11 - d01 * d01
        if den == 0:
            continue
        uu = (d11 * d02 - d01 * d12) / den
        vv = (d00 * d12 - d01 * d02) / den
        if uu >= -1e-6 and vv >= -1e-6 and uu + vv <= 1 + 1e-6:
            return True
    return False


def build_mapping(spec, face_tris, image_path, what, expect_alpha=True):
    """Return (mapping, info dict, warnings list) for a decal/emitter spec on one face."""
    warn = []
    info = png_info(image_path) or {"width": None, "height": None, "px_per_mm": None, "alpha": False}
    img_aspect = (info["width"] / info["height"]) if info.get("width") and info.get("height") else None

    if "frame" in spec and "center" not in spec:
        f = spec["frame"]
        o, u, v = vec(f["origin"]), vec(f["u"]), vec(f["v"])
        center = add(o, mul(add(u, v), 0.5))
        n = face_normal_at(face_tris, center)
        if dot(cross(u, v), n) < 0:
            warn.append(f"{what}: the frame is MIRRORED as seen from outside the face (u x v points "
                        "into the part); swap u's sign, or use center/up instead of frame")
        if img_aspect and norm(v) > 0 and abs(norm(u) / norm(v) / img_aspect - 1) > 0.02:
            warn.append(f"{what}: frame aspect {norm(u) / norm(v):.3f} differs from the image's "
                        f"{img_aspect:.3f}: the image is stretched")
        m = Planar(o, u, v)
        w, h = norm(u), norm(v)
    else:
        if "center" not in spec:
            raise ValueError(f"{what}: give `center` (and `up`), or an explicit `frame`")
        center = vec(spec["center"])
        n = face_normal_at(face_tris, center)
        # size: explicit, else from the PNG's physical size, else width + image aspect
        w = h = None
        if "size" in spec:
            w, h = float(spec["size"][0]), float(spec["size"][1])
        else:
            w = float(spec["width"]) if "width" in spec else None
            h = float(spec["height"]) if "height" in spec else None
            if w is None and h is None and info.get("px_per_mm"):
                w, h = info["width"] / info["px_per_mm"], info["height"] / info["px_per_mm"]
            if img_aspect:
                if w is not None and h is None:
                    h = w / img_aspect
                elif h is not None and w is None:
                    w = h * img_aspect
        if w is None or h is None:
            raise ValueError(f"{what}: give `size` [w,h] or `width` (the PNG has no physical size)")
        if img_aspect and abs((w / h) / img_aspect - 1) > 0.02:
            warn.append(f"{what}: size {w:g} x {h:g} mm (aspect {w / h:.3f}) differs from the image's "
                        f"aspect {img_aspect:.3f}: the image is stretched")
        up = vec(spec["up"]) if "up" in spec else ([0, 1, 0] if abs(n[2]) > 0.9 else [0, 0, 1])
        if spec.get("wrap") == "cylinder":
            axis = unit(vec(spec["axis"]))
            ap = vec(spec["axis_point"])
            radial = unit(sub(sub(center, ap), mul(axis, dot(sub(center, ap), axis))))
            nn = radial                                   # outward normal at the centre
            up_p = sub(up, mul(nn, dot(up, nn)))
            if norm(up_p) < 1e-6:
                raise ValueError(f"{what}: `up` is perpendicular to the surface")
            up_p = unit(up_p)
            right = cross(up_p, nn)                       # right x up = outward normal
            m = Cylinder(axis, ap, center, right, up_p, w, h)
            if 2 * math.pi * m.r < w and abs(dot(right, axis)) < 0.5:
                warn.append(f"{what}: {w:g} mm is longer than the circumference {2 * math.pi * m.r:.1f} mm")
        else:
            up_p = sub(up, mul(n, dot(up, n)))
            if norm(up_p) < 1e-6:
                raise ValueError(f"{what}: `up` {up} is along the face normal {[round(x, 3) for x in n]}; "
                                 "give a direction lying in the face")
            up_p = unit(up_p)
            right = cross(up_p, n)                        # so that right x up = n (readable outside)
            origin = sub(sub(center, mul(right, w / 2)), mul(up_p, h / 2))
            m = Planar(origin, mul(right, w), mul(up_p, h))
        if "frame" in spec:
            warn.append(f"{what}: both center and frame given; frame ignored")

    # overhang: do the image's corners and edge midpoints (inset 4%) lie on the face? Holes and
    # engravings inside the face don't count; an image running past the face edge does.
    if m.kind == "planar":
        tol = max(0.05, 1e-3 * max(w, h))
        names = {(0, 0): "lower-left corner", (1, 0): "lower-right corner", (0, 1): "upper-left corner",
                 (1, 1): "upper-right corner", (0.5, 0): "bottom edge", (0.5, 1): "top edge",
                 (0, 0.5): "left edge", (1, 0.5): "right edge"}
        off = []
        for (fu, fv), label in names.items():
            iu, iv = 0.04 + 0.92 * fu, 0.04 + 0.92 * fv
            p = add(add(m.origin, mul(m.u, iu)), mul(m.v, iv))
            p_on = sub(p, mul(n, dot(sub(p, face_tris[0][0]), n)))
            if not point_in_face(p_on, face_tris, n, tol + 1e-3):
                off.append(label)
        if off:
            warn.append(f"{what}: the image runs off the face at its {', '.join(off)} (as seen from "
                        "outside, image upright): that part is cut off. Check center/size/up, or that "
                        "the right face was picked (normal hint)")
    if info.get("width") and w:
        ppmm = info["width"] / w
        if ppmm < 8:
            warn.append(f"{what}: {ppmm:.1f} px per mm: too coarse for close-ups (edges blur); "
                        "render the artwork at >= 10 px/mm (make_decal.py --px-per-mm)")
    if expect_alpha and (image_path.lower().endswith((".jpg", ".jpeg"))
                         or (info.get("width") and not info["alpha"])):
        warn.append(f"{what}: the image has no transparency, so it covers its whole rectangle")
    return m, {"normal": [round(x, 4) for x in n], "size_mm": [round(w, 3), round(h, 3)],
               "center": [round(x, 4) for x in (vec(spec["center"]) if "center" in spec else center)],
               **m.frame()}, warn


def preview_camera(center, normal, up, w, h, fov=30.0, margin=1.3):
    """Camera lines looking straight at the image (for a quick check render)."""
    t = math.tan(math.radians(fov) / 2)
    aspect = w / h
    tan_x, tan_y = (t, t / aspect) if aspect >= 1 else (t * aspect, t)
    dist = max(w * margin / 2 / tan_x, h * margin / 2 / tan_y)
    eye = add(center, mul(unit(normal), dist))
    f = lambda v: " ".join(f"{x:.6g}" for v_ in [v] for x in v_)
    return [f"scene.camera.type = perspective",
            f"scene.camera.lookat.orig = {f(eye)}",
            f"scene.camera.lookat.target = {f(center)}",
            f"scene.camera.up = {f(up)}",
            f"scene.camera.fieldofview = {fov:g}",
            f"scene.camera.cliphither = {dist * 1e-3:.6g}"], dist


def world_to_layout_mm(points, center, up, normal, size):
    """Layout coordinates (mm, origin top-left, x right, y down, as in make_decal.py) of world
    points, for a planar decal placed with center/up/normal/size. Use it to put artwork on
    features of the part (LED holes, screws, edges)."""
    n = unit(vec(normal))
    up_p = unit(sub(vec(up), mul(n, dot(vec(up), n))))
    right = cross(up_p, n)
    w, h = size
    top_left = add(sub(vec(center), mul(right, w / 2)), mul(up_p, h / 2))
    out = []
    for p in points:
        d = sub(vec(p), top_left)
        out.append((round(dot(d, right), 3), round(-dot(d, up_p), 3)))
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(
        description="World points -> decal layout mm (x right, y down from the top-left), for "
                    "the same center/up/normal/size you put in render.json. Example: "
                    "decal_place.py --center 104.25,-143,11.5 --up=-x --normal=-y --size 39,74 "
                    "--point 99.25,-143,2.35 --point 108.25,-143,2.35")
    ap.add_argument("--center", required=True)
    ap.add_argument("--up", required=True, help="+z, -x, ... or x,y,z")
    ap.add_argument("--normal", required=True, help="outward face normal: -y, ... or x,y,z")
    ap.add_argument("--size", required=True, help="w,h in mm")
    ap.add_argument("--point", action="append", default=[], help="x,y,z (repeat)")
    a = ap.parse_args()
    parse = lambda s: s if s.lower() in AXES else [float(x) for x in s.split(",")]
    size = [float(x) for x in a.size.split(",")]
    for p, (x, y) in zip(a.point, world_to_layout_mm([parse(q) for q in a.point], parse(a.center),
                                                     parse(a.up), parse(a.normal), size)):
        inside = 0 <= x <= size[0] and 0 <= y <= size[1]
        print(f"{p:>28} -> layout [{x:g}, {y:g}]" + ("" if inside else "   (outside the decal)"))
