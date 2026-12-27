#!/usr/bin/env python3
"""Check that catalog logos are local, present, and recognizable image files."""

import json
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def valid_image(path):
    data = path.read_bytes()
    suffix = path.suffix.lower()
    if suffix == ".png":
        return (len(data) >= 24 and data.startswith(b"\x89PNG\r\n\x1a\n")
                and data[12:16] == b"IHDR" and all(struct.unpack(">II", data[16:24])))
    if suffix == ".webp":
        return len(data) >= 16 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if suffix == ".svg":
        try:
            return ET.fromstring(data).tag in ("svg", "{http://www.w3.org/2000/svg}svg")
        except ET.ParseError:
            return False
    if suffix in (".jpg", ".jpeg"):
        return data.startswith(b"\xff\xd8\xff")
    return False


def main():
    catalog = json.loads((ROOT / "data/software.json").read_text(encoding="utf-8"))
    errors = []
    for item in catalog["software_list"]:
        logo = item.get("logo", "")
        path = (ROOT / logo).resolve()
        if not logo or not path.is_relative_to(ROOT / "images") or not path.is_file():
            errors.append(f"{item['name']}: missing or non-local logo: {logo}")
        elif not valid_image(path):
            errors.append(f"{item['name']}: invalid image: {logo}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Logo checks passed: {len(catalog['software_list'])} items")
    return 0


if __name__ == "__main__":
    sys.exit(main())
