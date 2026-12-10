# White lines along the edges and corners of a bevelled metal plate in a render

Status: Open (filed 2026-12-10)

## Observed

In a render of a SolidCraft assembly (about 480 mesh pieces, 855k triangles) made with `solidcraft_to_luxcore.py ... --bevel 0.3 --denoise` and `luxcoreconsole` from the `luxcore-cli-2026-12-01` build, thin white lines run along the outer edges and corners of a flat aluminium base plate (a chamfered-corner rectangle, about 3 mm thick, with a tab at each end). They follow the plate's silhouette and corner chamfers as a bright outline. Real edges of that part are neither bright nor white, and the other bodies with bevelled edges (the black hood) show no such lines.

## Expected

Bevelled edges show a soft highlight that matches the material and the light. No white outline.

## Setup

- Build: `luxcore-cli-2026-12-01` (LuxCore 2.11.2, upstream `4af33377`), CPU only
- Command: `python3 solidcraft_to_luxcore.py model.json --out DIR --view iso --width 1600 --height 1100 --spp 160 --denoise --bevel 0.3`, then `luxcoreconsole -d DIR render.cfg`
- Plate material: Disney, metallic, `aluminium` look from the converter default, studio light

## Not yet checked (these are guesses, not findings)

- whether the lines go away with `--bevel 0` (the exporter's own notes say the bevel leaves a light seam where a convex edge stands on the floor)
- whether they come from the denoiser (OIDN) treating the thin bevel facets as noise, or from the bevel shape itself
- whether metallic material plus bevel is needed

I can attach the render and a minimal scene if that helps.
