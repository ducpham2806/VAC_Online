"""Composite native-size inventory icon QA sheets: preview_rice_bowl_icon.py ICON_DIR OUTPUT_DIR."""
import argparse
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def label(draw, xy, text, size, color, anchor="la", bold=False):
    face = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    draw.text(xy, text, font=ImageFont.truetype(face, size), fill=color, anchor=anchor)


def sheet(icons, width, height):
    compact = width < 1000
    image = Image.new("RGBA", (width, height), "#eeeae1")
    draw = ImageDraw.Draw(image)
    margin = 28 if compact else 62
    panel_top = 78 if compact else 145
    panel_bottom = height - margin
    label(draw, (margin, margin - 8), "Bát cơm trong Kho", 25 if compact else 38, "#352f28", bold=True)
    label(draw, (width - margin, margin), "Mẫu duyệt  ·  1:1 px", 14 if compact else 18, "#534b41", "ra")
    gap = 12 if compact else 20
    panel_width = (width - 2 * margin - gap) // 2
    for column, (title, background, ink, rule) in enumerate([
        ("Nền sáng", "#fff6e5", "#4b3527", "#d8c4a6"),
        ("Nền tối", "#3d332f", "#fff0dd", "#69594d"),
    ]):
        x = margin + column * (panel_width + gap)
        inset = 18 if compact else 28
        draw.rounded_rectangle((x, panel_top, x + panel_width, panel_bottom), radius=12, fill=background)
        label(draw, (x + inset, panel_top + inset), title, 18 if compact else 24, ink, bold=True)
        line_y = panel_top + (57 if compact else 82)
        draw.line((x + inset, line_y, x + panel_width - inset, line_y), fill=rule)
        center_y = (line_y + panel_bottom - 25) // 2
        for index, (size, icon) in enumerate(icons):
            center_x = x + (2 * index + 1) * panel_width // 6
            left, top = center_x - size // 2, center_y - size // 2
            image.alpha_composite(icon, dest=(left, top))
            label(draw, (center_x, center_y + 62), f"{size} px", 14 if compact else 18, ink, "ma")
            print(f"{width}x{height} {title} {size}px top-left=({left},{top})")
    return image.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("icon_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    icons = []
    for size in (32, 48, 96):
        source = args.icon_dir / f"rice-bowl-{size}.png"
        with Image.open(source) as icon:
            if icon.format != "PNG" or icon.mode != "RGBA" or icon.size != (size, size):
                raise ValueError(f"Expected native {size}px RGBA PNG: {source}")
            icons.append((size, icon.copy()))
        print(source.name, hashlib.sha256(source.read_bytes()).hexdigest())
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for width, height in [(1280, 720), (844, 390)]:
        target = args.output_dir / f"rice-bowl-inventory-{width}x{height}.png"
        sheet(icons, width, height).save(target)
        print("Output:", target.name, hashlib.sha256(target.read_bytes()).hexdigest())
    print("Static Pillow QA composition from native-size icons; no game UI or browser rendered.")


if __name__ == "__main__":
    main()
