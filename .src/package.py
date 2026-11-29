import os
import zipfile
from pathlib import Path


def pack_plugin(src_dir: str, out_file: str):
    src = Path(src_dir)
    with zipfile.ZipFile(out_file, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(src):
            for f in files:
                full = Path(root) / f
                arcname = full.relative_to(src)
                z.write(full, arcname)


if __name__ == "__main__":
    if "plugin" not in os.listdir("data/"):
        os.mkdir("data/plugin")
    for path in os.listdir("data/plugin/"):
        if Path(f"data/plugin/{path}").is_file() and path.endswith(".zip"):
            os.remove(f"data/plugin/{path}")
    for path in os.listdir("data/plugin/"):
        if not (Path(f"data/plugin/{path}").is_file() or path.startswith("_")):
            pack_plugin(f"data/plugin/{path}", f"data/plugin/{path}.zip")
