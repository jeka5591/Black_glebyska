"""Render a selection of the saved cameras at their correct aspect ratios."""

import bpy
import sys
import os
from pathlib import Path

if not bpy.data.filepath:
    raise RuntimeError("Open Chestnut.blend before running this script.")
here = Path(bpy.data.filepath).parent
dest = Path(os.environ.get("STILLS_OUT", here / "stills"))
dest.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
views = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
for name in views or ["Full", "Portrait"]:
    cam = bpy.data.objects[name]
    if cam.type != "CAMERA" or "height" not in cam:
        raise ValueError(f"No saved view {name!r}")
    sc.camera = cam
    sc.render.resolution_x = cam["width"]
    sc.render.resolution_y = cam["height"]
    sc.render.resolution_percentage = int(os.environ.get("SCALE_PERCENT", "100"))
    sc.render.filepath = str((dest / (name + ".png")).resolve())
    sc.cycles.samples = int(os.environ.get("SAMPLES", "64"))
    sc.cycles.use_denoising = os.environ.get("DENOISE", "0") == "1"
    bpy.ops.render.render(write_still=True)
