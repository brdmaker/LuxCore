# luxcoreconsole, Linux x86_64 build of 2026-12-26

Prebuilt LuxCoreRender command-line renderer (`luxcoreconsole`). This orphan branch holds only
the package, no source history and no skills: the agent skills that use it (`luxcore-cli-start`
first) live in **brdmaker/BrdSkills**. It replaces `luxcore-cli-2026-12-01`.

| File | What |
|---|---|
| `luxcore-cli-linux-x86_64.tar.xz` | `bin/luxcoreconsole`, `lib/` (Open Image Denoise 2.5.1, oneTBB 2023.0.0), `COPYING.txt`, `BUILDINFO.txt` |
| `SHA256SUMS` | SHA-256 of the tarball |

## Build
- Source: brdmaker/LuxCore `main` at `00d84b6` = upstream LuxCoreRender/LuxCore `main` at
  `b61859f` (merge of PR #803) plus fork files in `.claude/` only. LuxCore 2.11.2, Release.
- Ubuntu 24.04, gcc 14.2, CMake 3.31, Conan 2.32, LuxCoreDeps **v2.3.0** (prebuilt; OpenColorIO
  2.5.2 linked in statically). `make deps && make luxcoreconsole`; shared libraries bundled next
  to the binary (`RPATH=$ORIGIN/../lib`); binary stripped.
- The deps' signature check could not run (sigstore hosts blocked in the build sandbox); the
  download came from the LuxCoreDeps GitHub release over HTTPS.

## What changed since 2026-12-01 (upstream, 121 commits)
- **Bevelled edges render correctly**: builds up to 2026-12-01 drew a dark line along some
  bevelled edges (brdmaker/LuxCore issue #2), fixed by the shape/mesh refactor (shapes are
  defined apart from meshes, shape modifiers work on vertex maps).
- **Denoiser**: the OIDN prefilter now treats albedo and normals as auxiliary images
  (negative normal components were clamped to 0): slightly cleaner edges.
- Halting at `batch.haltspp` finishes the current Sobol bucket cycle on every CPU engine,
  so the image has even noise when it stops.
- New object flag `scene.objects.<name>.holdout`; subdiv creases use the unsigned face angle;
  out-of-bounds read with the alpha channel of 3-channel images fixed; faster scene parsing.
- OpenCL from Khronos headers and the ICD loader (needs an OpenCL platform; none in a cloud
  container, which prints `OpenCL disabled: no OpenCL platform found`; CPU engines work).

## Use
```bash
git fetch origin luxcore-cli-2026-12-26
git show origin/luxcore-cli-2026-12-26:luxcore-cli-linux-x86_64.tar.xz > luxcore-cli-linux-x86_64.tar.xz
git show origin/luxcore-cli-2026-12-26:SHA256SUMS > SHA256SUMS && sha256sum -c SHA256SUMS
tar -xJf luxcore-cli-linux-x86_64.tar.xz
luxcore-cli-linux-x86_64/bin/luxcoreconsole -h
```
Needs glibc >= 2.38, libstdc++ with `GLIBCXX_3.4.31` and `libgomp1` (Ubuntu 24.04, Debian 13 or
newer).

## Tested (2026-12-26)
- `scenes/cornell/cornell.cfg`, 16 spp: renders.
- brdskills `luxcore-render-cad-part/examples/device` (SolidCraft model, finishes, bevel, screen
  image, LEDs, decals), 800 x 560, 64 spp, OIDN, ACES tone mapping through OpenColorIO's built-in
  config: 50 s on 4 threads, no warnings.
- Known problem: resume files and binary `.bcf` exports can't be loaded (issue #3); use the
  text export (`filesaver.format = TXT`).
