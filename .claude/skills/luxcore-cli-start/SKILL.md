---
name: luxcore-cli-start
description: Use when you need the LuxCore command-line renderer (luxcoreconsole) in a fresh session - fetch and unpack the prebuilt Linux binary from an orphan luxcore-cli-<date> branch, verify it, smoke-test it, or rebuild it from source (including the offline Conan workaround for sandboxed containers). Pointer - the skill itself is in brdmaker/brdskills.
---

# luxcore-cli-start (moved)

This skill and all other agent skills now live in **brdmaker/brdskills**. Do not add or edit skills
here; edit them there.

1. If `/home/user/brdskills` is missing, attach `brdmaker/brdskills` to the session and clone it.
   If it is there, update it: `git -C /home/user/brdskills pull --ff-only`.
2. Read `/home/user/brdskills/skills/luxcore-cli-start/SKILL.md` and follow it. The renderer itself is still the prebuilt binary on this repo's newest `luxcore-cli-<date>` branch.

The brdskills README lists all the skills.
