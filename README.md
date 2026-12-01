# luxcoreconsole, Linux x86_64 build of 2026-12-01

Prebuilt LuxCoreRender command-line renderer (`luxcoreconsole`). This orphan branch holds
only the build output and its docs, no source history. It replaces
`luxcore-cli-2026-11-13`.

| File | What |
|---|---|
| `luxcore-cli-linux-x86_64.tar.xz` | `bin/luxcoreconsole`, `lib/` (Open Image Denoise 2.5.0, oneTBB 2023.0.0), `COPYING.txt`, `BUILDINFO.txt` |
| `SHA256SUMS` | SHA-256 of the tarball |
| `skills/` | agent skills for this build (snapshot of `.claude/skills` on `claude/bold-gauss-8rzxny`), including `solidcraft-to-luxcore`, the exporter scripts and `luxcore-render-cad-part/examples/device` |

## Build
- Source: upstream `LuxCoreRender/LuxCore` `main` at `4af33377` (merge of PR #779),
  **unmodified**. It contains the bevel crash fix (PR #768, from this fork) and the upstream
  mesh/shape refactors since 2026-11-13. LuxCore 2.11.2, Release.
- Ubuntu 24.04, gcc 14.2, CMake 3.31, Conan 2.32, LuxCoreDeps v2.2.4 (prebuilt).
- `make deps && make luxcoreconsole`; shared libraries bundled next to the binary
  (`RPATH=$ORIGIN/../lib`); binary stripped.

## Use
```bash
git fetch origin luxcore-cli-2026-12-01
git show origin/luxcore-cli-2026-12-01:luxcore-cli-linux-x86_64.tar.xz > luxcore-cli-linux-x86_64.tar.xz
git show origin/luxcore-cli-2026-12-01:SHA256SUMS > SHA256SUMS && sha256sum -c SHA256SUMS
tar -xJf luxcore-cli-linux-x86_64.tar.xz
luxcore-cli-linux-x86_64/bin/luxcoreconsole -h
```
Needs glibc >= 2.38, libstdc++ with `GLIBCXX_3.4.31` and `libgomp1` (Ubuntu 24.04,
Debian 13 or newer). See `skills/luxcore-cli-start/SKILL.md`.

## Tested (2026-12-01, 4 CPU threads)
- `scenes/cornell/cornell.cfg`, PATHCPU, 32 spp: correct image.
- Upstream regression test `BevelShapeWithoutConvexEdges` (with pyluxcore from the same
  build): 3/3 pass; the flat-quad and concave-fold bevel scenes render instead of crashing.
- `skills/luxcore-render-cad-part/examples/device` (finishes, bevel, display image, LEDs,
  decal): matches `expected.png` within noise (mean difference 0.03/255), 26 s.
- STL path (`luxcore_part_scene.py`, paint finish, bevel) and the brdmot PSU enclosure with
  its inserted KiCad board (280 bodies, 760k triangles): 16 s at 800x550, 48 spp.
- No GPU in the build machine: OpenCL/CUDA engines not exercised.

## Known issues
- Loading binary serialized files fails: a resume file (`.rsm`) or a FILESAVER `BIN` `.bcf`
  gives `ERROR: class version St10unique_ptr...` (re-checked on this build: still fails).
  FILESAVER `TXT` is fine.
- `pyluxcore` (not shipped here) can segfault at Python interpreter exit after a successful
  render.

## Licences
LuxCoreRender: Apache-2.0 (`COPYING.txt` in the tarball). Open Image Denoise and oneTBB:
Apache-2.0.
