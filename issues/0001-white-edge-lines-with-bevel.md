# White lines along the edges and corners of a bevelled metal plate in a render

Status: Open (filed 2026-12-10, reproduced on a minimal plate)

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

## Not yet checked (open) (these are guesses, not findings)

- whether other materials (plastic, paint) show it
- whether `--floor none` or a darker environment removes the line (reflection of the white floor)
- whether metallic material plus bevel is needed

I can attach the render and a minimal scene if that helps.
