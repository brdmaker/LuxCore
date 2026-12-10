---
name: luxcore-decals
description: Use when putting printed or marked graphics on a CAD part in a LuxCore render - labels, logos, type plates, warning signs, front-panel legends, dials and scales, laser marking on anodised parts, screen content - designing the artwork in millimetres (make_decal.py), aligning it to features of the part (LED holes, screws), placing it on the right face the right way up (center/up/normal, wrap round cylinders), and checking it with warnings and close-up previews before the final render.
---

# Decals: design, place, check

Tools in `luxcore-render-cad-part/scripts/` (all stdlib Python except `make_decal.py`, which
needs Pillow):

| Tool | Does |
|---|---|
| `make_decal.py layout.json -o label.png --preview` | draws the artwork from a JSON layout in mm; stores the physical size in the PNG |
| `decal_place.py --center .. --up .. --normal .. --size w,h --point x,y,z` | world points → layout mm, to align artwork with holes/screws/edges |
| `solidcraft_to_luxcore.py ... --overrides render.json --decal-preview` | places it, prints the derived frame and warnings, renders a close-up per decal |
| `test_decal_place.py` | `python3 -m unittest test_decal_place` (placement maths) |

Worked examples: `luxcore-render-cad-part/examples/device` (logo, screen, scale wrapped round
a knob) and `examples/psu-label` (laser-marked label in a rotated mounting, rings aligned to
five LED holes). Read `psu-label/README.md` before a label that must line up with features.

## The workflow

1. **Pick the face and the reading orientation.** Find the body (names: `materials.json` of a
   first export, or `inspect.measure`), the face's extent and outward normal (bounding box of
   the body, `model.faces`). Decide which world direction is **up for the person reading it**
   as the product is mounted (not necessarily +z: a unit standing on its side has up = -x).
   The decal's right is then up x normal. Size the decal to the face (leave a margin).
2. **Draw the artwork in mm** (`make_decal.py`, layout below). If marks must sit on features,
   get their layout coordinates from step 3's tool, not by eye. Run with `--preview` and
   **look at** `<name>_preview.png` (checkerboard = transparent). Fix every warning.
3. **Align to features** (optional): `decal_place.py --center ... --up ... --normal ...
   --size w,h --point <feature centre> ...` prints each point's layout `[x, y]`.
4. **Place it** in `render.json` with `center` / `up` / `normal` (below), not a hand-written
   frame. Export with `--decal-preview`, read the printed placement line, fix every warning,
   and **look at** `decal_<n>_preview.png`: readable (not mirrored), upright, on the right
   face, aligned with the features, nothing cut off.
5. **Final render** (`luxcoreconsole -d <out> render.cfg`), then look at it as a whole: is the
   text big enough to read at that distance?

## Artwork layout (`make_decal.py`)

```json
{"size": [39, 74], "px_per_mm": 24, "background": "#141416", "color": "#e8e8e8",
 "elements": [
  {"type": "text", "text": "STMBL PSU", "at": [12, 5], "size": 2.7, "font": "sans-bold"},
  {"type": "text", "text": "RUNNING", "at": [17.5, 32], "size": 2.2, "anchor": "left-middle"},
  {"type": "circle", "center": [10.35, 32], "r": 2.4, "width": 0.3},
  {"type": "line", "points": [[3, 23], [36, 23]], "width": 0.25, "dash": [1, 0.7]},
  {"type": "rect", "at": [1.2, 1.2], "size": [36.6, 71.6], "width": 0.3, "radius": 1.5},
  {"type": "polygon", "points": [[7, 3.5], [4, 10], [6.4, 10], [5, 15.5], [9.6, 8.2]]},
  {"type": "image", "file": "logo.png", "at": [2, 2], "size": [10, null]}]}
```
- **Coordinates:** mm, origin at the top-left of the decal, x right, **y down** (as on a
  drawing). The decal's top is the reading "up" you will give in step 4.
- **Text size** is the **cap height** (height of "H") in mm, as on technical labels. Readable in
  a render of the whole part: >= 1.5 mm for small parts seen close, >= 2.5-3 mm for headings;
  below 1 mm warns. `anchor`: `left|center|right` - `top|middle|baseline|bottom`; `rotate` in
  degrees (counter-clockwise); `\n` makes lines.
- **Fonts:** `sans`, `sans-bold`, `mono`, `mono-bold`, `serif`, `condensed(-bold)`, a family for
  fc-match (`"Inter:bold"`) or a font file. Machines differ: the tool finds one or warns.
- **Lines:** `width` in mm (>= 0.2 mm; under ~1.5 px warns); `dash: [on, off]` mm; round caps.
- **Resolution:** `px_per_mm` >= 10 (20-40 for small labels and close-ups). The PNG stores it,
  so placement knows the size.
- **Transparent by default.** `background` makes an opaque plate; `"erase": true` on an element
  cuts it OUT of the layers below: marks that show the surface underneath (laser marking
  through anodising, scratched paint, a film with clear windows). Then the decal's `ink` is the
  coat (e.g. `anodized-black`) and the part's own material shows in the marks.
- **Warnings** (fix them): text past the edge (with the overflow in mm), text under 1 mm, lines
  too thin for the resolution, missing font.

## Placement (`render.json`)

```json
{"decals": [
  {"body": "LabelPlate", "image": "label.png", "center": [104.25, -143, 11.5],
   "up": "-x", "normal": "-y", "ink": "anodized-black"},
  {"body": "Housing", "image": "logo.png", "center": [0, -35, 14.5], "up": "+z", "width": 80},
  {"body": "Knob", "image": "scale.png", "center": [49.95, 13.05, 30.5], "up": "+z",
   "wrap": "cylinder", "axis": "+z", "axis_point": [45, 18, 25]}]}
```
| Key | Meaning |
|---|---|
| `body` | body name, or its definition name (then the placement nearest `center`) |
| `center` | where the image centre goes, on the face (world mm) |
| `up` | world direction that is up **for the reader**, e.g. `"+z"`, `"-x"`, `[0, 0.7, 0.7]`; projected onto the face. Default +z (+y on a horizontal face) |
| `normal` | outward normal hint (`"-y"`): picks the right face where faces meet (edges, thin plates, pockets) |
| `size` / `width` / `height` | mm; default from the PNG (`make_decal.py`), one of them keeps the aspect |
| `wrap: "cylinder"` + `axis` + `axis_point` | wrap round a cylindrical face (labels on round parts, dials); `up` along the axis gives text running round it |
| `offset` | lift above the face, mm (default 0.02) |
| `ink` | finish or LuxCore properties for the printed parts; its colour comes from the image |
| `frame: {origin, u, v}` | the old explicit form (origin = image lower-left, u = width, v = height vectors); accepted, checked for mirroring |

The exporter chooses right = up x normal, so the image always **reads correctly from
outside** (never mirrored), and prints the result for each decal:
`decal 0: body `LabelPlate` face 993, normal [0, -1, 0], 39 x 74 mm, frame origin [...] u [...] v [...]`.

Screens use the same keys under `emitters` with `"image"` (opaque images are fine there).

## Checks and what to do

| Warning / sign | Cause | Fix |
|---|---|---|
| `the image runs off the face at its right edge` (sides as seen upright from outside) | centre/size wrong, or another face was picked | move `center`, shrink, or add `normal` |
| `frame is MIRRORED as seen from outside` | hand-written frame with u x v pointing into the part | use `center`/`up` instead |
| `size ... differs from the image's aspect ... stretched` | size does not match the PNG | give only `width` or `height`, or fix the layout size |
| `... px per mm: too coarse` | low-resolution artwork | `make_decal.py --px-per-mm 20` |
| `no transparency, so it covers its whole rectangle` | JPG or PNG without alpha for a decal | transparent PNG (make_decal.py's default) |
| `up ... is along the face normal` | `up` perpendicular to the face | give a direction lying in the face |
| `no face near the point has normal ...` | wrong hint, or the point is off the body | check the face's real normal and the coordinates |
| Preview upside down or turned 90° | wrong `up` | `up` = the direction a reader calls up, as mounted |
| Marks offset from holes | artwork drawn by eye | layout coordinates from `decal_place.py --point` |
| Doubled / ghost marks | the CAD model already engraves or models the marks | leave those bodies out (`--bodies`) or remove them from the model; don't model marks that a decal draws |
| Decal invisible in the full render | too small to see at that distance, or hidden by another body | preview shows it? then enlarge text or move the camera |

## Good to know
- A decal is a copy of the face's triangles lifted by `offset`: it follows curved faces, keeps
  the face's holes, and ends at the face's edges. A decal cannot cross onto a neighbouring face;
  use one decal per face.
- The overhang check tests the decal's corners and edge midpoints (inset 4%), so holes and
  engravings inside the face do not count as "off the face".
- Previews use 24 spp at 640 px: grainy, but they show position and orientation in seconds.
- LuxCore reads image row 0 at texture t = 0; the scripts handle the flip, so never flip the
  artwork yourself.
