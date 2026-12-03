"""Validate the three transparent rice bowl inventory icons at their native sizes."""
import argparse
import hashlib
import sys
from pathlib import Path

from PIL import Image


def check(path: Path, size: int) -> None:
    # verify() checks PNG stream integrity; reopen to inspect the decoded pixels.
    with Image.open(path) as png:
        if png.format != "PNG" or png.mode != "RGBA" or png.size != (size, size):
            raise ValueError(f"expected {size}x{size} RGBA PNG, got {png.format} {png.mode} {png.size}")
        png.verify()
    with Image.open(path) as png:
        alpha = png.getchannel("A")
        bounds = alpha.getbbox()
        if not bounds:
            raise ValueError("empty foreground")
        left, top, right, bottom = bounds
        margins = (left, top, size - right, size - bottom)
        if min(margins) == 0:
            raise ValueError(f"foreground touches image edge, margins={margins}")
        solid = [pixel[:3] for pixel in (png.getpixel((x, y)) for y in range(size) for x in range(size)) if pixel[3] == 255]
        if len(set(solid)) < 2:
            raise ValueError("expected visible opaque foreground with more than one color")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"PASS {path.name} margins(L,T,R,B)={margins} opaque_pixels={len(solid)} sha256={digest}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path(__file__).resolve().parents[1] / "art" / "rice_bowl_icon"
    parser.add_argument("directory", type=Path, nargs="?", default=default)
    directory = parser.parse_args().directory
    failed = False
    for size in (32, 48, 96):
        path = directory / f"rice-bowl-{size}.png"
        try:
            check(path, size)
        except (OSError, ValueError, SyntaxError) as exc:
            print(f"FAIL {path.name}: {exc}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
