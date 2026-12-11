# White lines along the edges and corners of a bevelled metal plate in a render

Status: Not a bug (filed 2026-12-10; analysed 2026-12-11: a specular glint of the light sources in the bevel's rounded edge, physically expected on polished metal; mitigations below)

## Observed

In a render of a SolidCraft assembly (about 480 mesh pieces, 855k triangles) made with `solidcraft_to_luxcore.py ... --bevel 0.3 --denoise` and `luxcoreconsole` from the `luxcore-cli-2026-12-01` build, thin white lines run along the outer edges and corners of a flat aluminium base plate (a chamfered-corner rectangle, about 3 mm thick, with a tab at each end). They follow the plate's silhouette and corner chamfers as a bright outline. Real edges of that part are neither bright nor white, and the other bodies with bevelled edges (the black hood) show no such lines.

## Expected

Bevelled edges show a soft highlight that matches the material and the light. No white outline.

## Setup

- Build: `luxcore-cli-2026-12-01` (LuxCore 2.11.2, upstream `4af33377`), CPU only
- Command: `python3 solidcraft_to_luxcore.py model.json --out DIR --view iso --width 1600 --height 1100 --spp 160 --denoise --bevel 0.3`, then `luxcoreconsole -d DIR render.cfg`
- Plate material: Disney, metallic, `aluminium` look from the converter default, studio light

## Minimal reproduction (no SolidCraft, tested 2026-12-10)

Files in `issues/0001/`: `make_plate.py` (stdlib, writes a 200 x 81.4 x 3 mm plate with 3 mm corner chamfers),
`plate.stl` (its output), `repro.sh` (renders the four cases), `matrix.png` (result).

```
sh issues/0001/repro.sh /path/to/luxcore_part_scene.py     # luxcoreconsole of luxcore-cli-2026-12-01 on PATH
```
It renders `plate.stl:aluminium`, view `iso`, 800 x 550, 96 spp, studio light, with all four combinations of
`--bevel 0.3|0` and `--denoise` on|off. `matrix.png`: top row `--bevel 0.3`, bottom row `--bevel 0`, left
with `--denoise`, right without.

![matrix](0001/matrix.png)

## Result

- With `--bevel 0.3` a thin, uniformly bright white line runs along the top edge of the plate (the edge facing the
  camera and the light), and the corner chamfers get a lighter rim. With `--bevel 0` there is no such line.
- The line is the same with and without `--denoise`: **the denoiser is not the cause**; the bevel is.
- The line is much brighter than the plate surface and about one pixel wide at 800 px, so it reads as a white
  outline rather than a soft highlight. A bevel of 0.3 mm on a metallic plate would be expected to give a narrow
  but metal-coloured glint. Not checked: whether the white comes from the bevelled normals reflecting the white
  floor or softbox, or from a normal error on the bevel facets.

## Not yet checked (open; guesses, not findings)

- whether other materials (plastic, paint) show it
- whether `--floor none` or a darker environment removes the line (reflection of the white floor)
- whether metallic material plus bevel is needed

## Analysis (2026-12-11)

Reproduced with `luxcore_part_scene.py` at `claude/bold-gauss-8rzxny` 3eb66fc2 and the luxcore-cli-2026-12-01 build.
**The default lighting changed on 2026-12-11** (garage HDR + soft key light); to reproduce the original studio setup
add `--env studio` to `repro.sh`'s command. Crops of the plate's near edge and right chamfer, all `--bevel 0.3`,
64 spp (`0001/experiments.png`):

![experiments](0001/experiments.png)

| Case | Line |
|---|---|
| `aluminium`, studio (the report) | thin bright white line |
| `clay` (matte), studio | **no line**: the edge only shades a little lighter, as a rounded diffuse edge does |
| `aluminium-blasted` (rough metal), studio | softer, dimmer, wider: what a reflection does when the surface gets rougher |
| `aluminium`, studio, `--exposure 0.15` | still far brighter than the plate: it mirrors something very bright, not a shading error |
| `aluminium`, garage HDR + key light | present: the edge now mirrors the skylights and the key light |

Conclusion: the line is a **specular glint**. The bevel turns the sharp edge into a 0.3 mm round whose normal sweeps
from the top face to the side face, so somewhere across the round it reflects the studio softboxes (radiance ~4,
against ~0.2 for what the flat top reflects). Polished aluminium (`metal2` aluminium, roughness 0.08) is nearly
colourless, so the glint is white, and it clips in the tone mapping. It appears only on edges whose angle mirrors a
light (the near long edge and the right chamfers here), and its width (~1 px at 800 px for a 0.3 mm round on a 200 mm
plate) matches the radius. A normal error in the bevel would show on every bevelled edge and on matte materials too.
A real polished plate with 0.3 mm edges shows the same thin bright line.

## If the line is unwanted

- Use a finish that matches a real machined or blasted plate: `aluminium-blasted`, or `{"finish": ...}` with more
  roughness; the glint widens and dims.
- Smaller bevel for that body (`render.json` `"bevel": {"bodies": {"Plate": 0.1}}`) or none (`0`).
- Dimmer or no reflected lights: `--key-ratio 1` with the garage, or `--env garage` instead of `--env studio`.

Documented in the `luxcore-render-cad-part` skill's troubleshooting table.

