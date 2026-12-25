---
name: luxcore-render-cad-part
description: Use when making a photoreal render (product shot) of a CAD part or assembly with luxcoreconsole - rendering a SolidCraft design with the materials and looks assigned in it (solidcraft_to_luxcore.py), converting STL (e.g. from solidcraft-cli) to PLY with smooth crease-angle normals, framing the camera from the bounding box, lighting (default: bundled garage HDR + soft key light; studio, daylight, own HDR maps), metal and plastic materials, denoising, and judging the result. Ships scripts/luxcore_part_scene.py which writes a ready-to-render scene. Pointer - the skill itself is in brdmaker/brdskills.
---

# luxcore-render-cad-part (moved)

This skill and all other agent skills now live in **brdmaker/brdskills**. Do not add or edit skills
here; edit them there.

1. If `/home/user/brdskills` is missing, attach `brdmaker/brdskills` to the session and clone it.
   If it is there, update it: `git -C /home/user/brdskills pull --ff-only`.
2. Read `/home/user/brdskills/skills/luxcore-render-cad-part/SKILL.md` and follow it. The renderer itself is still the prebuilt binary on this repo's newest `luxcore-cli-<date>` branch.

The brdskills README lists all the skills.
