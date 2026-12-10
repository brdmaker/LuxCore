#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw decal artwork (labels, logos, markings) from a JSON layout in millimetres.

Writes a transparent PNG whose physical size is stored in the file (pHYs), so
solidcraft_to_luxcore.py places it at the right size without being told again. Needs Pillow.

  make_decal.py label.json -o label.png [--px-per-mm 20] [--preview]

Layout (all lengths in mm; origin top-left of the decal, x right, y DOWN, as on a drawing):
{
  "size": [58, 26],                  decal width, height
  "px_per_mm": 20,                   optional (default 20; >= 10 for close-ups)
  "background": "#202022",           optional: an opaque plate colour (default transparent)
  "color": "#e8e8e8",                optional default colour of all elements
  "elements": [
    {"type": "text", "text": "STMBL PSU", "at": [4, 3], "size": 4,
     "font": "sans-bold", "anchor": "left-top", "rotate": 0},
         size = cap height (height of 'H') in mm; anchor = left|center|right - top|middle|
         baseline|bottom; "\\n" in text makes lines (line_spacing, default 1.4 x size);
         font = sans | sans-bold | mono | mono-bold | serif | condensed | condensed-bold |
         a font family for fc-match ("Inter:bold") | a .ttf/.otf path
    {"type": "line", "points": [[2, 10], [56, 10]], "width": 0.3, "dash": [1, 0.6]},
    {"type": "rect", "at": [1, 1], "size": [56, 24], "width": 0.3, "radius": 1.5},
         omit width for no outline; "fill": colour to fill
    {"type": "circle", "center": [10, 18], "r": 1.6, "width": 0.25},   ("fill" to fill)
    {"type": "polygon", "points": [[...], ...], "fill": "#ffcc00"},    ("width" to outline)
    {"type": "image", "file": "logo.png", "at": [40, 2], "size": [14, 14]}   (aspect kept
         if one of size is null)
  ]
}
Colours: "#rrggbb", "#rrggbbaa" or CSS names. Every element takes "color" (and "opacity").
"erase": true on an element cuts its shape OUT of what is drawn below it instead of painting
it: with an opaque "background" this makes marks that show the surface under the decal
(laser-marked anodising, paint scratched through, a printed film with clear windows).
--preview also writes <out>_preview.png on a checkerboard, to look at.
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageColor, ImageDraw, ImageFont

FONT_QUERIES = {
    "sans": ["DejaVu Sans", "Liberation Sans", "Inter", "sans-serif"],
    "sans-bold": ["DejaVu Sans:bold", "Liberation Sans:bold", "Inter:bold", "sans-serif:bold"],
    "mono": ["DejaVu Sans Mono", "Liberation Mono", "monospace"],
    "mono-bold": ["DejaVu Sans Mono:bold", "Liberation Mono:bold", "monospace:bold"],
    "serif": ["DejaVu Serif", "Liberation Serif", "serif"],
    "condensed": ["DejaVu Sans Condensed", "Liberation Sans Narrow", "Inter"],
    "condensed-bold": ["DejaVu Sans Condensed:bold", "Liberation Sans Narrow:bold", "Inter:bold"],
}
_font_cache = {}


def font_file(name):
    if name in _font_cache:
        return _font_cache[name]
    path = None
    if os.path.isfile(name):
        path = name
    else:
        queries = FONT_QUERIES.get(name, [name])
        if shutil.which("fc-match"):
            for q in queries:
                p = subprocess.run(["fc-match", "-f", "%{file}", q], capture_output=True, text=True)
                if p.returncode == 0 and p.stdout and os.path.isfile(p.stdout) \
                        and p.stdout.lower().endswith((".ttf", ".otf", ".ttc")):
                    path = p.stdout
                    break
        if path is None:  # no fontconfig: look for DejaVu where Debian/Ubuntu put it
            bold = "bold" in name
            for d in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu"):
                f = os.path.join(d, "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
                if os.path.isfile(f):
                    path = f
                    break
    _font_cache[name] = path
    return path


def load_font(name, cap_px):
    """A font sized so that a capital H is cap_px pixels tall."""
    path = font_file(name)
    if path is None:
        print(f"warning: no font found for {name!r}; using Pillow's built-in font", file=sys.stderr)
        return ImageFont.load_default(size=max(1, int(cap_px * 1.4)))
    ref = ImageFont.truetype(path, 1000)
    l, t, r, b = ref.getbbox("H")
    return ImageFont.truetype(path, max(1, int(round(1000 * cap_px / max(1, b - t)))))


def colour(c, opacity=1.0):
    r, g, b, *a = ImageColor.getrgb(c) if isinstance(c, str) else tuple(c)
    a = a[0] if a else 255
    return (r, g, b, int(round(a * opacity)))


def dashed(points, dash):
    """Split a polyline into dash segments (lengths in the same units as the points)."""
    on, off = dash
    segs, draw, left = [], True, on
    cur = [points[0]]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        pos = 0.0
        while L - pos > 1e-9:
            step = min(left, L - pos)
            pos += step
            p = (x0 + (x1 - x0) * pos / L, y0 + (y1 - y0) * pos / L)
            left -= step
            if draw:
                cur.append(p)
            if left <= 1e-9:
                if draw and len(cur) > 1:
                    segs.append(cur)
                draw = not draw
                left = on if draw else off
                cur = [p]
    if draw and len(cur) > 1:
        segs.append(cur)
    return segs


def _erase(a, cut):
    """alpha * (1 - cut): pixel-wise, cut = the element's coverage."""
    from PIL import ImageChops
    return ImageChops.multiply(a, ImageChops.invert(cut))


def render(layout, base_dir, px_per_mm=None):
    W, H = (float(x) for x in layout["size"])
    ppm = float(px_per_mm or layout.get("px_per_mm", 20))
    ss = 4
    while max(W, H) * ppm * ss > 12000 and ss > 1:
        ss -= 1
    k = ppm * ss  # pixels per mm on the supersampled canvas
    size = (max(1, int(round(W * ppm))), max(1, int(round(H * ppm))))
    bg = colour(layout["background"]) if layout.get("background") else (0, 0, 0, 0)
    canvas = Image.new("RGBA", (size[0] * ss, size[1] * ss), bg)
    default = layout.get("color", "#ffffff")
    warns = []

    def P(pt):
        return (pt[0] * k, pt[1] * k)

    for i, el in enumerate(layout.get("elements", [])):
        t = el.get("type")
        col = colour(el.get("color", default), float(el.get("opacity", 1.0)))
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        sw = float(el.get("width", 0)) * k
        if sw and float(el.get("width", 0)) * ppm < 1.5:
            warns.append(f"element {i} ({t}): line width {el['width']} mm is {float(el['width']) * ppm:.1f} px; "
                         "raise px_per_mm or the width, or it will look broken")
        if t == "text":
            cap = float(el["size"])
            if cap < 1.0:
                warns.append(f"element {i}: text cap height {cap} mm is below 1 mm; it will not be "
                             "readable in a render of the whole part")
            font = load_font(el.get("font", "sans"), cap * k)
            ha, _, va = el.get("anchor", "left-top").partition("-")
            va = va or "top"
            lines = str(el["text"]).split("\n")
            lh = float(el.get("line_spacing", 1.4 * cap)) * k
            # draw on its own layer around the anchor, then rotate about the anchor
            x0, y0 = P(el["at"])
            asc = font.getbbox("H")[1]
            widths = [font.getlength(line) for line in lines]
            block_h = (len(lines) - 1) * lh + cap * k
            for j, (line, lw) in enumerate(zip(lines, widths)):
                dx = {"left": 0, "center": -lw / 2, "right": -lw}[ha]
                top = {"top": 0, "middle": -block_h / 2, "bottom": -block_h,
                       "baseline": -cap * k}[va] + j * lh
                d.text((x0 + dx, y0 + top - asc), line, font=font, fill=col)
            rot = float(el.get("rotate", 0))
            if rot:
                layer = layer.rotate(rot, resample=Image.BICUBIC, center=(x0, y0))
            # extent of the text block from the font metrics, rotated about the anchor
            corners = []
            for j, (line, lw) in enumerate(zip(lines, widths)):
                dx = {"left": 0, "center": -lw / 2, "right": -lw}[ha]
                top = {"top": 0, "middle": -block_h / 2, "bottom": -block_h,
                       "baseline": -cap * k}[va] + j * lh
                l_, t_, r_, b_ = font.getbbox(line)
                corners += [(dx + l_, top + t_ - asc), (dx + r_, top + b_ - asc)]
                corners += [(dx + l_, top + b_ - asc), (dx + r_, top + t_ - asc)]
            ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            xs = [x0 + cx * ca + cy * sa for cx, cy in corners]   # PIL rotates counter-clockwise
            ys = [y0 - cx * sa + cy * ca for cx, cy in corners]
            over = max(-min(xs), -min(ys), max(xs) - canvas.size[0], max(ys) - canvas.size[1])
            if over > 0:
                warns.append(f"element {i}: text {el['text']!r} runs {over / k:.1f} mm past the decal edge "
                             "(cut off): make it smaller, move it, or enlarge the decal")
        elif t == "line":
            pts = [P(p) for p in el["points"]]
            segs = dashed(pts, [x * k for x in el["dash"]]) if el.get("dash") else [pts]
            for seg in segs:
                d.line(seg, fill=col, width=max(1, int(round(sw or k * 0.3))), joint="curve")
                r = (sw or k * 0.3) / 2  # round caps
                for p in (seg[0], seg[-1]):
                    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)
        elif t == "rect":
            x, y = P(el["at"])
            w, h = (float(v) * k for v in el["size"])
            box = [x, y, x + w, y + h]
            fill = colour(el["fill"], float(el.get("opacity", 1.0))) if el.get("fill") else None
            rad = float(el.get("radius", 0)) * k
            d.rounded_rectangle(box, radius=rad, fill=fill, outline=col if sw else None,
                                width=int(round(sw)) if sw else 0)
        elif t == "circle":
            cx, cy = P(el["center"])
            r = float(el["r"]) * k
            fill = colour(el["fill"], float(el.get("opacity", 1.0))) if el.get("fill") else None
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=col if sw else None,
                      width=int(round(sw)) if sw else 0)
        elif t == "polygon":
            pts = [P(p) for p in el["points"]]
            fill = colour(el["fill"], float(el.get("opacity", 1.0))) if el.get("fill") else (None if sw else col)
            d.polygon(pts, fill=fill, outline=col if sw else None, width=int(round(sw)) if sw else 1)
        elif t == "image":
            f = el["file"] if os.path.isabs(el["file"]) else os.path.join(base_dir, el["file"])
            im = Image.open(f).convert("RGBA")
            w, h = el.get("size", [None, None])
            if w is None and h is None:
                raise ValueError(f"element {i}: image needs size [w, h] (one may be null)")
            if w is None:
                w = float(h) * im.width / im.height
            if h is None:
                h = float(w) * im.height / im.width
            im = im.resize((max(1, int(round(float(w) * k))), max(1, int(round(float(h) * k)))), Image.LANCZOS)
            layer.alpha_composite(im, (int(round(P(el["at"])[0])), int(round(P(el["at"])[1]))))
        else:
            raise ValueError(f"element {i}: unknown type {t!r} (text, line, rect, circle, polygon, image)")
        if el.get("erase"):
            # cut the element's shape out of everything below it (laser marks through a coat)
            a_layer = layer.getchannel("A")
            a = canvas.getchannel("A")
            canvas.putalpha(_erase(a, a_layer))
        else:
            canvas = Image.alpha_composite(canvas, layer)
    out = canvas.resize(size, Image.LANCZOS) if ss > 1 else canvas
    return out, ppm, warns


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("layout", help="layout JSON (mm)")
    ap.add_argument("-o", "--out", required=True, help="output PNG")
    ap.add_argument("--px-per-mm", type=float, default=None, help="resolution (default: layout's, else 20)")
    ap.add_argument("--preview", action="store_true", help="also write <out>_preview.png on a checkerboard")
    a = ap.parse_args(argv)
    with open(a.layout, encoding="utf-8") as f:
        layout = json.load(f)
    img, ppm, warns = render(layout, os.path.dirname(os.path.abspath(a.layout)), a.px_per_mm)
    dpi = ppm * 25.4
    img.save(a.out, dpi=(dpi, dpi))
    for w in warns:
        print("warning: " + w, file=sys.stderr)
    print(f"wrote {a.out}: {img.width} x {img.height} px = {layout['size'][0]:g} x {layout['size'][1]:g} mm "
          f"at {ppm:g} px/mm (size stored in the PNG)")
    if a.preview:
        cs = max(4, int(ppm))
        bg = Image.new("RGBA", img.size, (150, 150, 150, 255))
        dr = ImageDraw.Draw(bg)
        for y in range(0, img.height, cs):
            for x in range((y // cs) % 2 * cs, img.width, 2 * cs):
                dr.rectangle([x, y, x + cs - 1, y + cs - 1], fill=(110, 110, 110, 255))
        prev = os.path.splitext(a.out)[0] + "_preview.png"
        Image.alpha_composite(bg, img).convert("RGB").save(prev)
        print(f"wrote {prev} (checkerboard = transparent)")


if __name__ == "__main__":
    main()
