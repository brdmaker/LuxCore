# brdmaker/LuxCore fork: agent rules

This fork is upstream LuxCoreRender/LuxCore plus agent pointers in `.claude/` (keep fork changes
inside `.claude/`; source fixes go upstream as PRs, see PR #768). Prebuilt Linux binaries are
published on orphan branches `luxcore-cli-<YYYY-MM-DD>`.

## Skills live in brdmaker/brdskills

All agent skills, the LuxCore ones included (`luxcore-cli-start`, `luxcore-cli-render`,
`luxcore-scene-format`, `luxcore-render-cad-part` with its scripts and the bundled garage HDR,
`luxcore-decals`, `solidcraft-to-luxcore`), live in **brdmaker/brdskills** (`skills/`). Edit them
only there. `.claude/skills/` here holds one short pointer per skill; do not add skills here.

- The renderer itself stays here: the newest `luxcore-cli-<date>` branch holds the binary
  (`luxcore-cli-start` in brdskills installs it). A new binary branch holds the package only.
- Binary branches up to `luxcore-cli-2026-11-13` still carry a `skills/` copy from before the
  move; it is stale. `luxcore-cli-2026-12-01`'s `skills/` is a pointer to brdskills; from
  `luxcore-cli-2026-12-26` on a binary branch holds only the package and its README.
- File every problem as a GitHub issue: the renderer, its build or binary branches here on
  brdmaker/LuxCore, skills and their scripts on brdmaker/BrdSkills (how: the brdskills README,
  "Report every problem as a GitHub issue"). This repository is public. The former `issues`
  branch is gone; its one report is issue #1.
