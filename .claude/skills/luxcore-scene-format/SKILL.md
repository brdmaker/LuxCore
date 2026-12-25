---
name: luxcore-scene-format
description: Use when writing or editing LuxCore SDL text files for luxcoreconsole - the render config (.cfg) and scene (.scn) - cameras, meshes (PLY), objects and transforms, materials (matte, glossy2, metal2, glass, disney...), textures and image maps, lights (sky, sun, HDR environment, area emission, spot...), volumes; includes a minimal working template and the format traps. Full source-verified property tables are in reference.md. Pointer - the skill itself is in brdmaker/brdskills.
---

# luxcore-scene-format (moved)

This skill and all other agent skills now live in **brdmaker/brdskills**. Do not add or edit skills
here; edit them there.

1. If `/home/user/brdskills` is missing, attach `brdmaker/brdskills` to the session and clone it.
   If it is there, update it: `git -C /home/user/brdskills pull --ff-only`.
2. Read `/home/user/brdskills/skills/luxcore-scene-format/SKILL.md` and follow it. The renderer itself is still the prebuilt binary on this repo's newest `luxcore-cli-<date>` branch.

The brdskills README lists all the skills.
