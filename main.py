"""Cat Mug Innocent — write the entry image to /output/entry.png.

The bounty gate requires /output/entry.png to be a whole PNG (or JPEG),
at most 1 MiB, and exactly 1024x1024 pixels. This program validates the
bundled entry.png against that spec before copying it, fails loudly with
a clear message if anything is off, and verifies the written output is
byte-identical to the source. Standard library only.
"""

import hashlib
import shutil
import struct
import sys
from pathlib import Path

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576  # 1 MiB gate limit
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message: str) -> "SystemExit":
    print(f"error: {message}", file=sys.stderr)
    return SystemExit(1)


def validate_png(path: Path) -> bytes:
    """Return the file bytes if `path` is a spec-conforming PNG."""
    if not path.is_file():
        raise fail(f"source image not found: {path}")
    data = path.read_bytes()
    if not data:
        raise fail(f"source image is empty: {path}")
    if len(data) > MAX_BYTES:
        raise fail(
            f"source image is {len(data)} bytes, over the {MAX_BYTES}-byte limit"
        )
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise fail(f"source image is not a PNG (bad signature): {path}")
    # IHDR is the first chunk: width/height are big-endian uint32 at 16..24.
    if data[12:16] != b"IHDR":
        raise fail(f"source PNG has no IHDR first chunk: {path}")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise fail(
            f"source PNG is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return data


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    output_dir = Path("/output")
    destination = output_dir / "entry.png"

    expected = validate_png(source)

    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise fail(f"cannot create output directory {output_dir}: {exc}")

    try:
        shutil.copyfile(source, destination)
    except OSError as exc:
        raise fail(f"cannot write {destination}: {exc}")

    written = destination.read_bytes()
    if written != expected:
        raise fail(
            f"output {destination} does not match source "
            f"({len(written)} vs {len(expected)} bytes)"
        )

    digest = hashlib.sha256(written).hexdigest()
    print(
        f"wrote {destination}: {len(written)} bytes, "
        f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT} PNG, sha256={digest}"
    )


if __name__ == "__main__":
    main()
