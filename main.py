"""Cat Mug Innocent — write the entry image to /output/entry.png."""

import os
import shutil
from pathlib import Path


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    output_dir = Path("/output")
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError:
        pass
    shutil.copyfile(source, output_dir / "entry.png")


if __name__ == "__main__":
    main()
