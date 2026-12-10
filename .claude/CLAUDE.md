# brdmaker/LuxCore fork: agent rules

This fork is upstream LuxCoreRender/LuxCore plus agent skills in `.claude/skills/` (keep fork
changes inside `.claude/`; source fixes go upstream as PRs, see PR #768). Prebuilt Linux
binaries are published on orphan branches `luxcore-cli-<YYYY-MM-DD>`.

## The newest binary branch carries the current skills

Fetching the newest `luxcore-cli-<date>` branch must be enough to render: it holds the
binary **and** a `skills/` snapshot (SKILL.md files, `reference.md`, the scripts
`luxcore_part_scene.py`, `solidcraft_to_luxcore.py`, the device example). Other repos (e.g.
brdmaker/3dassets) only point at it.

- Whenever you change anything under `.claude/skills/`, after committing and pushing it, run
  `.claude/skills/luxcore-cli-start/scripts/publish_skills_snapshot.sh`. It copies
  `.claude/skills/` to `skills/` on the newest `luxcore-cli-*` branch and pushes it (a no-op
  when already current). Do it in the same task, so the snapshot never lags.
- A new binary branch (`luxcore-cli-<today>`) starts with a full copy of `.claude/skills/`
  (the packaging steps are in `luxcore-cli-start`); older binary branches are not updated.
- Never change `skills/` on a binary branch by hand: edit `.claude/skills/` and republish.
