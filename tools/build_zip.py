#!/usr/bin/env python3
"""Build the installable Krita plugin zip.

    python tools/build_zip.py

Output goes to ``dist/Krita-Circle-v<version>.zip``.  Krita's built-in
"Import Python Plugin from File" only recognises a zip that contains a
directory entry (``krita_circle/``) next to ``__init__.py``, so the
directory entries are written explicitly and stored uncompressed.
"""

from pathlib import Path
import zipfile

# Keep in sync with krita_circle/Manual.html and INSTALL_README.txt.
VERSION = "1.3.42"

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "dist"
OUT = OUT_DIR / f"Krita-Circle-v{VERSION}.zip"

ITEMS = ["krita_circle", "krita_circle.desktop", "INSTALL_README.txt"]

SKIP_DIRS = {"__pycache__"}
SKIP_SUFFIXES = {".pyc", ".pyo"}


def collect():
    """Return (directory entries, file entries) relative to ROOT."""
    dirs = set()
    files = []

    for item in ITEMS:
        path = ROOT / item
        if path.is_dir():
            for base in sorted(path.rglob("*")):
                rel = base.relative_to(ROOT).as_posix()
                if base.is_dir():
                    if base.name in SKIP_DIRS:
                        continue
                    dirs.add(rel + "/")
                elif base.suffix not in SKIP_SUFFIXES:
                    files.append((base, rel))
            dirs.add(item + "/")
        else:
            files.append((path, item))

    return dirs, files


def main():
    dirs, files = collect()
    OUT_DIR.mkdir(exist_ok=True)

    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for directory in sorted(dirs):
            info = zipfile.ZipInfo(directory)
            info.external_attr = (0o40755 << 16) | 0x10
            info.compress_type = zipfile.ZIP_STORED
            z.writestr(info, b"")
        for path, rel in sorted(files, key=lambda entry: entry[1]):
            z.write(path, rel)

    with zipfile.ZipFile(OUT) as z:
        names = z.namelist()

    missing = [n for n in ("krita_circle/", "krita_circle/__init__.py")
               if n not in names]
    if missing:
        raise SystemExit(f"zip is not importable, missing: {missing}")

    print(f"{OUT.relative_to(ROOT)}  entries={len(names)}")


if __name__ == "__main__":
    main()
