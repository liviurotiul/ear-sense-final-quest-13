# Rebuilds every deliverable from nothing: bash build.sh   (about 3 minutes on a Radeon RX 6600; needs Blender 4.5 and Python with numpy, scipy, pillow)
cd "$(dirname "$0")"; . ./run.sh
rm -rf work/bite_? work/play_? bite_? play_?; mkdir -p work
(bl shot bite p 0 34; bl shot play l 0 42) > work/a.log & (bl shot play p 0 42; bl shot bite l 0 34) > work/b.log & wait
for s in bite play; do for f in p l; do $PY export.py frames $s $f; done; done
$PY export.py sheets
