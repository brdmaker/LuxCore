# Bundled lighting environment

`skylit_garage_2k.hdr`: Poly Haven's "Skylit Garage" (2048 x 1024 Radiance HDR), **CC0**
(public domain dedication, Poly Haven's licence covers all its assets). It is the default
lighting of `luxcore_part_scene.py` / `solidcraft_to_luxcore.py` (`--env garage`), bundled here
so the skills snapshot on the newest `luxcore-cli-<date>` branch can render with no other
download. Soft overcast light from skylights, ~6.5 stops above median; measured ground albedo
0.18 0.17 0.14; irradiance on an up-facing surface ~4.6 (linear units of the file).

The 4K OpenEXR of the same environment, test renders and details: brdmaker/3dassets
`environments/skylit-garage/` (use it with `--env-map` for sharper reflections in close-ups).

`skylit_garage_preview.png`: tone-mapped preview, not for rendering.
