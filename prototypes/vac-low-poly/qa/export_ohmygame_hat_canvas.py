#!/usr/bin/env python3
"""Export the reviewed VAC hat and its exact renders as a static OhMyGame board."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

BOARD = "vac-hat-review"
ART = Path(__file__).resolve().parents[1] / "art"
ASSETS = (
    ("hat", "farmer_conical_hat.glb", "Nón lá 3D", "model",
     "7832f7b741144a8a6a19398df48636f73265dcc1796b143d45e902bf2f8bcd5f"),
    ("studio", "farmer-conical-hat-1280x720.png", "Studio 1280×720", "image",
     "7500f5fd650062a0ee7047c679df7430cd5e1fe15549fe3e0de997ed8afac4d2"),
    ("wide", "farmer-conical-hat-844x390.png", "Studio 844×390", "image",
     "e07d16a4c82f8918683fabb820ec5b7f70d97c5dd993f68ad1ee77cd997f57bd"),
    ("inside", "farmer-conical-hat-underside-640x480.png", "Lòng nón", "image",
     "c7b64efae1bb5954431d6ee94604998c4a128f6cad9243c73a3dd951452b3f5a"),
)
REVIEW = (
    "O-W-R · VAC · PR #19 (chưa merge khi duyệt mẫu)\n"
    "Design: đối chiếu điểm đặt; chưa kiểm độ khớp với đầu.\n"
    "Art: GLB rời, 624 tam giác, không rig/hoạt ảnh.\n"
    "Dev: hai ảnh studio và một ảnh lòng nón, không phải ảnh trong game.\n"
    "QC/Reviewer: Godot nhập lạnh, 9 tia xác nhận lòng nón rỗng.\n"
    "Chưa gắn vào nhân vật, chưa kiểm game/Web/thiết bị."
)


def json_data(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode()


def build(previews, output):
    entries, manifest, nodes = {}, {}, [
        {"id": "review", "type": "text", "title": "Bàn giao Game Studio Agents",
         "data": {"text": REVIEW, "instruction": ""}},
    ]
    for key, filename, label, kind, digest in ASSETS:
        source = (ART if kind == "model" else previews) / filename
        with source.open("rb") as handle:
            payload = handle.read(4_000_001)
        if len(payload) > 4_000_000 or hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError(f"{filename}: không khớp bản đã duyệt.")
        relative = f"media/{filename}"
        entries[relative] = payload
        manifest[key] = {"name": label, "path": relative}
        if kind == "model":
            manifest[key]["model3d"] = {
                "triangles": 624, "textured": False, "rigged": False, "animations": [],
            }
        nodes.append({"id": key, "type": "asset", "title": label,
                      "data": {"assetId": key, "mediaType": kind}})
    entries["canvas/index.json"] = json_data({
        "version": 1, "boards": [{"id": BOARD, "name": "VAC · Duyệt nón lá"}],
        "documents": [],
    })
    entries["canvas/assets.json"] = json_data({"version": 1, "assets": manifest})
    entries[f"canvas/boards/{BOARD}.json"] = json_data({
        "id": BOARD, "version": 1, "viewport": {"width": 1280, "height": 720},
        "nodes": nodes, "edges": [],
    })
    entries[f"canvas/editor/{BOARD}.json"] = json_data({
        "version": 1, "view": "canvas", "fitView": True,
        "viewport": {"x": 64, "y": 32, "zoom": 1},
        "nodes": {"review": {"x": 32, "y": 32, "width": 460, "height": 360},
                  "hat": {"x": 544, "y": 32}, "studio": {"x": 1080, "y": 32},
                  "wide": {"x": 32, "y": 520}, "inside": {"x": 544, "y": 520}},
    })
    entries["README.txt"] = (
        "VAC · Gói thử Asset Canvas tĩnh\n"
        "Có thể mở ba ảnh PNG và GLB trực tiếp trong media/.\n"
        "Canvas dựa trên contract OhMyGame ae465347; kiểm ngoại tuyến, "
        "chưa mở trong app. Không chép lên thư mục canvas đang dùng.\n"
        "Gói chỉ chứa bằng chứng được duyệt, không chứa app/game chạy được.\n"
    ).encode()
    with ZipFile(output, "x") as archive:
        for name, data in sorted(entries.items()):
            archive.writestr(ZipInfo(name, (2026, 12, 3, 0, 0, 0)), data,
                             compress_type=ZIP_DEFLATED)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previews", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        build(args.previews, args.output)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
