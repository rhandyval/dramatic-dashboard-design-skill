#!/usr/bin/env python3
"""Zip skills/dramatic-dashboard-design into dist/dramatic-dashboard-design.zip for Claude.ai / Claude Desktop upload.

    python3 tools/package_skill.py
"""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "dramatic-dashboard-design")
OUT = os.path.join(ROOT, "dist", "dramatic-dashboard-design.zip")
SKIP_DIRS = {"__pycache__", ".git"}
SKIP_FILES = {".DS_Store"}


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(SKILL):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for f in sorted(files):
                if f in SKIP_FILES or f.endswith(".pyc"):
                    continue
                full = os.path.join(root, f)
                z.write(full, os.path.join("dramatic-dashboard-design", os.path.relpath(full, SKILL)))
                count += 1
    print("%s (%d files, %.1f KB)" % (os.path.relpath(OUT, ROOT), count, os.path.getsize(OUT) / 1024))


if __name__ == "__main__":
    main()
