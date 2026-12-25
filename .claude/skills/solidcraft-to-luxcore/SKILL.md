---
name: solidcraft-to-luxcore
description: Use when rendering a SolidCraft part or assembly (script .json, design .sc or STEP, including inserted STEP assemblies) photorealistically in LuxCore with the materials and looks assigned in SolidCraft - setting up solidcraft-cli, luxcoreconsole and solidcraft_to_luxcore.py, describing materials in SolidCraft (physical grade + PBR look, per body or face), adding looks with --looks, render.json for finishes (plastics: gloss, satin, matte, moulded texture, 3D-printed layer lines, translucent, clear; paints: gloss/clear-coat, satin, matte, metallic, powder coat, structure; RAL colours; blasted metals...), edge bevels, emitters (LEDs, displays with an image), decals (logos, labels: see luxcore-decals), reading materials.json, checking mass, and fixing grey or wrong-looking bodies. Pointer - the skill itself is in brdmaker/brdskills.
---

# solidcraft-to-luxcore (moved)

This skill and all other agent skills now live in **brdmaker/brdskills**. Do not add or edit skills
here; edit them there.

1. If `/home/user/brdskills` is missing, attach `brdmaker/brdskills` to the session and clone it.
   If it is there, update it: `git -C /home/user/brdskills pull --ff-only`.
2. Read `/home/user/brdskills/skills/solidcraft-to-luxcore/SKILL.md` and follow it. The renderer itself is still the prebuilt binary on this repo's newest `luxcore-cli-<date>` branch.

The brdskills README lists all the skills.
