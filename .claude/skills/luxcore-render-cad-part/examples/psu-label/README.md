# Example: a laser-marked label aligned to LEDs, in a rotated mounting

The front label of the stmbl PSU enclosure (brdmaker/brdmot, `hardware/psu/enclosure/
psu_full.json`): a black anodised aluminium plate whose laser marks show bare metal, with a
ring and a caption at each of five LED light pipes. It is the hard case for decals: the PSU is
mounted standing on its side, so the label's "up" is **-x** on the model, and the marks must
line up with holes in the real geometry.

| File | What |
|---|---|
| `psu_label.json` | `make_decal.py` layout, 39 x 74 mm (portrait, as an operator reads it) |
| `psu_label.png` | the artwork (24 px/mm, size stored in the PNG) |
| `psu_label_preview.png` | the same on a checkerboard (= transparent) |
| `render.json` | the placement: `center`, `up: "-x"`, `normal: "-y"`, ink `anodized-black` |

## How the numbers were found

1. **The face.** The plate body `LabelPlate` spans x 67.25..141.25, z -8..31, with its front at
   y = -143 facing -y (bounding box of its mesh; `inspect.measure` gives the same).
2. **Orientation.** Mounted, the mains end (-x) is up, so `up: "-x"`; the outward normal is
   `-y`. The decal's right is then up x normal = **+z**: 39 mm along z is the label's width,
   74 mm along x its height. So the layout is 39 x 74 mm, and `center` is the plate's middle.
3. **Features in layout mm.** The light pipes' centres (from their bounding boxes) converted with
   the same placement:
   ```bash
   python3 ../../scripts/decal_place.py --center 104.25,-143,11.5 --up=-x --normal=-y --size 39,74 \
     --point 99.25,-143,2.35 --point 108.25,-143,2.35 --point 117.25,-143,2.35 \
     --point 126.25,-143,2.35 --point 135.25,-143,2.35
   # -> layout [10.35, 32], [10.35, 41], [10.35, 50], [10.35, 59], [10.35, 68]
   ```
   The rings in `psu_label.json` are drawn at exactly those points.
4. **Marks through the coat.** `"background": "#141416"` (the anodising) and `"erase": true` on
   every mark, so the marks are holes in the decal: the plate's own aluminium shows through.
   The decal's ink is `anodized-black`.
5. **Artwork check.** `make_decal.py --preview` warned that "STMBL PSU" at 4 mm cap height ran
   8 mm past the edge; 2.7 mm fits.
6. **Placement check.** `solidcraft_to_luxcore.py ... --overrides render.json --decal-preview`
   printed the frame it derived (origin [141.25, -143, -8], u [0, 0, 39], v [-74, 0, 0]) and
   rendered a straight-on close-up: upright, not mirrored, rings round the light-pipe holes.

The model on brdmot's `claude/fervent-euler-d1a8n2` branch also has the old label engraved in
the plate's geometry (and as `LabelInk*` glyph bodies): render with `--bodies` leaving out the
`LabelInk*` bodies, and expect the engraved pockets to show under a different layout. With
a decal, such marks no longer need to be modelled at all.

Checked 2026-12-10 with solidcraft-cli 0.27.1 and the luxcore-cli-2026-12-01 build.
