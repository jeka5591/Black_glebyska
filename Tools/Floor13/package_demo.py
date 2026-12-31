"""Pack a self-contained Godot project for the thirteenth-floor walkthrough."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[1] / "Models" / "Floor13"


def create_project(models: Path, output: Path) -> None:
    files = {f: models / f for f in (
        "Floor13.glb", "Floor13.tscn", "Floor13.gd", "Walk.tscn", "Walk.gd"
    )}
    for name in ("Floor13.glb.import", "project.godot", "export_presets.cfg"):
        files[name] = HERE / (name + ".in")
    files["icon.svg"] = HERE / "icon.svg"
    files["README.txt"] = HERE / "Walk.txt"
    for src in files.values():
        if not src.is_file():
            raise FileNotFoundError(src)
    output.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=5) as archive:
        for name, src in files.items():
            archive.write(src, name)
    with ZipFile(output) as archive:
        error = archive.testzip()
        if error:
            raise ValueError(f"Could not verify {error}")
    print(output.resolve())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("Floor13_Godot.zip"))
    parser.add_argument("--models", type=Path, default=MODELS)
    args = parser.parse_args()
    create_project(args.models, args.out)
