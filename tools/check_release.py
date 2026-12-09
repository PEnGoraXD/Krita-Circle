#!/usr/bin/env python3
"""Release gate: fail before a broken package gets published.

    python tools/check_release.py

Checks, in order:
  1. every text file is valid UTF-8 and free of double-encoded CJK;
  2. the version string agrees across Manual.html, Manual.en.html,
     INSTALL_README.txt and tools/build_zip.py;
  3. the built zip is structurally importable by Krita and carries no junk;
  4. (optional) the git tree is clean and the matching tag exists.

Run from anywhere. Exit code 1 means "do not publish".
"""

from pathlib import Path
import re
import subprocess
import sys
import unicodedata
import zipfile

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "krita_circle"
TEXT_SUFFIXES = {".py", ".html", ".md", ".txt", ".desktop", ".action", ".svg", ".colors"}

# Characters that only appear when UTF-8 bytes were decoded as GBK and then
# encoded again: the signature of the PowerShell rewriting accident.
MOJIBAKE = ("\u9346", "\u951b", "\u93c4", "\u9036", "\u6d94")

errors = []
notes = []


def read(path):
    return path.read_text(encoding="utf-8")


def check_encoding():
    for path in sorted(ROOT.rglob("*")):
        if "__pycache__" in path.parts or not path.is_file():
            continue
        if path.suffix not in TEXT_SUFFIXES:
            continue
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{path}: has a UTF-8 BOM")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{path}: not valid UTF-8 ({exc})")
            continue
        if "\ufffd" in text:
            errors.append(f"{path}: contains U+FFFD replacement characters")
        hit = [c for c in MOJIBAKE if c in text]
        if hit:
            errors.append(f"{path}: looks double-encoded (found {''.join(hit)!r})")


def version():
    match = re.search(r"<h1>Krita Circle ([\d.]+)</h1>", read(PLUGIN / "Manual.html"))
    if not match:
        errors.append("krita_circle/Manual.html: no '<h1>Krita Circle X.Y.Z</h1>'")
        return None
    return match.group(1)


def check_versions(ver):
    if not ver:
        return
    checks = {
        PLUGIN / "Manual.html": f"<title>Krita Circle {ver}",
        PLUGIN / "Manual.en.html": f"<h1>Krita Circle {ver}</h1>",
        ROOT / "INSTALL_README.txt": f"Krita Circle {ver}",
        ROOT / "tools" / "build_zip.py": f'VERSION = "{ver}"',
    }
    for path, needle in checks.items():
        if needle not in read(path):
            errors.append(f"{path.relative_to(ROOT)}: expected {needle!r}")


def check_zip(ver):
    if not ver:
        return
    zpath = ROOT / "dist" / f"Krita-Circle-v{ver}.zip"
    if not zpath.exists():
        errors.append(f"missing {zpath.relative_to(ROOT)} - run tools/build_zip.py")
        return
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
    required = ["krita_circle/", "krita_circle/__init__.py",
                "krita_circle.desktop", "krita_circle/LICENSE"]
    for name in required:
        if name not in names:
            errors.append(f"{zpath.name}: missing {name}")
    junk = [n for n in names if "__pycache__" in n or n.endswith((".pyc", ".pyo"))]
    if junk:
        errors.append(f"{zpath.name}: ships build junk {junk[:3]}")
    themes = [n for n in names if n.endswith(".colors")]
    if themes:
        errors.append(f"{zpath.name}: ships a theme file {themes}")
    notes.append(f"zip {zpath.name}: {len(names)} entries")


def check_git(ver):
    try:
        status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                                capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        notes.append("git unavailable: skipped tree and tag checks")
        return
    if status.returncode != 0:
        notes.append("not a git checkout: skipped tree and tag checks")
        return
    if status.stdout.strip():
        errors.append("git tree is dirty - commit before publishing")
    if ver:
        tag = subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/tags/v{ver}"],
                             cwd=ROOT, capture_output=True, text=True)
        if tag.returncode != 0:
            notes.append(f"tag v{ver} does not exist yet")


def main():
    check_encoding()
    ver = version()
    check_versions(ver)
    check_zip(ver)
    check_git(ver)

    for note in notes:
        print(f"note: {note}")
    if errors:
        print()
        for err in errors:
            print(f"FAIL: {err}")
        print(f"\n{len(errors)} problem(s) - do not publish.")
        return 1
    print(f"\nOK: version {ver} is consistent and the package is publishable.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
