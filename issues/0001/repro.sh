#!/bin/sh
# Reproduces issue 0001 in about 4 minutes on 4 CPU threads, no SolidCraft needed.
# Needs: luxcoreconsole on PATH (luxcore-cli-2026-12-01 build) and luxcore_part_scene.py
#        (skills/luxcore-render-cad-part/scripts/ on the same branch). Usage: repro.sh /path/to/luxcore_part_scene.py
set -e
SCENE=${1:-luxcore_part_scene.py}
cd "$(dirname "$0")"
mkdir -p out
python3 make_plate.py out/plate.stl
for v in b03_dn:0.3:--denoise b03:0.3: b0_dn:0:--denoise b0:0:; do
  IFS=: read n b d <<EOF
$v
EOF
  python3 "$SCENE" out/plate.stl:aluminium --out out/$n --view iso --width 800 --height 550 --spp 96 --bevel $b $d
  luxcoreconsole -d out/$n render.cfg
done
echo "compare out/b03*/render.png (bevel 0.3) with out/b0*/render.png (bevel 0): only the bevelled ones show the line"
