import os
import zipfile
from pathlib import Path


def package_global_plugins(source_path: str, out_file: str):
    source = Path(source_path)
    with zipfile.ZipFile(out_file, "w", zipfile.ZIP_DEFLATED) as f:
        for root, dirs, files in os.walk(source):
            for file in files:
                full_name = Path(root) / file
                zip_path = full_name.relative_to(source)
                f.write(full_name, zip_path)


if __name__ == "__main__":
    if "plugin" not in os.listdir("data/"):
        os.mkdir("data/plugin")
    for path in os.listdir("data/plugin/"):
        if Path(f"data/plugin/{path}").is_file() and path.endswith(".zip"):
            os.remove(f"data/plugin/{path}")
    for path in os.listdir("data/plugin/"):
        if not (Path(f"data/plugin/{path}").is_file() or path.startswith("_")):
            package_global_plugins(f"data/plugin/{path}", f"data/plugin/{path}.zip")
