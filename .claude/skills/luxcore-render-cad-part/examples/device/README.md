# Example: a small device with a screen, LEDs, a decal and real finishes

Everything the SolidCraft → LuxCore exporter can add on top of a model's own looks, on one
part. All files are original (images drawn with `make_images.py`, DejaVu Sans font).

| File | What |
|---|---|
| `device.json` | SolidCraft script: housing, screen, two LEDs, knob; physical materials with PBR looks |
| `render.json` | render-only additions: finishes, bevel, a display image, two LEDs, two decals |
| `screen.png` | what the display shows (640x360, same 16:9 as its 80 x 45 mm screen); `make_images.py` |
| `decal.json` → `decal.png` | the logo: a `make_decal.py` layout (80 x 20 mm, white text, transparent) |
| `knob_scale.json` → `knob_scale.png` | a tick scale wrapped round the knob (24 x 4 mm) |
| `expected.png` | the render below, for comparison |

```bash
export SOLIDCRAFT_CLI=$HOME/solidcraft-bin/solidcraft-cli
X=../../scripts/solidcraft_to_luxcore.py
python3 $X device.json --overrides render.json --out /tmp/r/device \
  --width 800 --height 560 --spp 64
luxcoreconsole -d /tmp/r/device render.cfg        # ~30-40 s on 4 threads
```

What each part of `render.json` does:
- `materials`: every ABS body gets the `plastic-textured` finish (moulded grain); its colour
  still comes from the ABS look in `device.json`, so one line covers ABS parts of any colour.
- `bodies`: the knob gets `aluminium-blasted` (its SolidCraft look is plain aluminium).
- `bevel`: 0.8 mm on everything, 0.2 mm on the LEDs, none on the 0.6 mm screen.
- `emitters`: the screen's top face shows `screen.png`, placed by `center` + `up` + `size`;
  the LEDs' top faces glow green and red in light group 3.
- `decals`: the logo on the housing's front (`center`, `up: +z`, `normal: -y`; its size comes
  from the PNG), and the tick scale wrapped round the knob (`wrap: cylinder`).

Rebuild the decals: `python3 ../../scripts/make_decal.py decal.json -o decal.png` (same for
`knob_scale`). Add `--decal-preview` to the exporter for close-ups of each placed image.

Lighting: the scripts' default, the bundled skylit garage HDR (CC0) with a ground floor in its
measured colour and a soft key light (`--env garage`, `--key soft`); add `--env studio` for the
older softbox studio.

Checked 2026-12-11 with solidcraft-cli 0.27.1 and the luxcore-cli-2026-12-01 build: no warnings,
render below (800 x 560, 64 spp, default lighting). The decal checks found that the logo of an
earlier version ran 1 mm past the housing's top edge; its centre is now z = 14.5.

![expected render](expected.png)
