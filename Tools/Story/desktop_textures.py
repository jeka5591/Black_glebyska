"""Configure compact Windows imports on a separate, already imported game copy.

The full-resolution models in the source tree retain all embedded images.
The small high-contrast type on the actual buttons must remain readable.
"""
import argparse
from pathlib import Path
import re


def profile(name):
    if name.startswith(("crew.", "fall.")):
        return None
    if name.startswith("Chestnut_Lite"):
        if name.endswith("iris.png"):
            return None
        return 1536, 0.9
    if name.startswith("Room_") and name.endswith(".png"):
        return None
    if not name.startswith(("Entrance_", "Floor13_", "Room_")):
        return None
    stem = Path(name).stem.split("_", 1)[1]
    if stem in {"buttons", "info", "rules", "cctv", "service", "caps",
                "Meter", "Inspection", "Schedule", "Notice", "Print", "Tag"}:
        return None
    if stem in {"Hydrant", "Writing", "notices", "Posters"}:
        return 2048, 0.92
    if stem in {"AsphaltN", "FacadeN", "StoneN", "AsphaltM", "FacadeM", "StoneM", "StuccoM"}:
        return 1216, 0.794
    if stem.endswith(("M", "N", "_n", "_r")):
        return 1536, 0.841
    if stem in {"Screed", "Gallery", "Leaf", "Tile", "bed", "wall", "Apricot"}:
        return 2048, 0.889
    return 2048, 0.88


def adjust(root):
    count = 0
    for folder in ("art", "location", "adventure/upper", "adventure/attic"):
        for img in (root / folder).glob("*.import"):
            name = img.stem
            if not name.endswith((".jpg", ".png")):
                continue
            settings = profile(name)
            if settings is None:
                continue
            limit, quality = settings
            data = img.read_text()
            for field, value in (("compress/mode", 1), ("compress/lossy_quality", quality),
                                 ("process/size_limit", limit)):
                data = re.sub(rf"^{field}=.*$", f"{field}={value}", data, flags=re.MULTILINE)
            if data != img.read_text():
                img.write_text(data)
                count += 1
    print(f"Configured {count} import files in {root}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    opt = parser.parse_args()
    if not (opt.project / ".godot/imported").is_dir():
        parser.error("Run godot --headless --path <project> --import first.")
    adjust(opt.project.resolve())
