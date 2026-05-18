#!/usr/bin/env python3
"""Decode the latest puppeteer_screenshot base64 file into a PNG.

Usage: python3 save_screenshot.py <agent-tools-uuid.txt> <output-png>

The puppeteer_screenshot tool with `encoded: true` writes the data URI
into a temp file under
`/Users/osmani.duenas/.cursor/projects/.../agent-tools/<uuid>.txt`.
This script reads that file, strips the `data:image/...;base64,` prefix,
base64-decodes the rest, and writes the binary PNG to disk.
"""

import sys
import re
import base64
from pathlib import Path


def main(src: str, out: str) -> None:
    data = Path(src).read_text().strip()
    m = re.match(r"data:image/[^;]+;base64,(.+)", data, re.DOTALL)
    b64 = m.group(1) if m else data
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(base64.b64decode(b64))
    print(f"wrote {out}  ({Path(out).stat().st_size:,} bytes)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: save_screenshot.py <agent-tools-txt> <out-png>")
        sys.exit(2)
    main(sys.argv[1], sys.argv[2])
