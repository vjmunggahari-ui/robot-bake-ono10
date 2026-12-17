#!/usr/bin/env python3
"""Write the bundled entry.png to the output directory.

A tiny earnest kitchen robot proudly hoisting a hilariously lopsided
sourdough loaf. Deterministic, no network: copies the bundled PNG,
validates it, and asserts the written bytes match the source.
"""
import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def validate(data: bytes) -> None:
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png too large: {len(data)} > {MAX_BYTES}")
    if not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG (bad magic)")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("entry.png missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED:
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    if not data.endswith(b"\x00\x00\x00\x00IEND\xaeB`\x82"):
        raise ValueError("entry.png missing IEND trailer (truncated?)")


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    data = source.read_bytes()
    validate(data)

    out_dir = Path(
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("OUTPUT_DIR")
        or "/output"
    )
    if not out_dir.exists():
        out_dir.mkdir(parents=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(source, dest)

    written = dest.read_bytes()
    validate(written)
    assert written == data, "written entry.png differs from bundled source"
    digest = hashlib.sha256(written).hexdigest()
    print(f"wrote {dest} ({len(written)} bytes, 1024x1024, sha256={digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
