#!/usr/bin/env python3
"""Independently import a Bình Tưới GLB in a disposable Godot 4.7.2 project."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile


GODOT_ERROR = re.compile(r"^(?:ERROR:|SCRIPT ERROR:|Parse Error:|QA_FAIL\b)", re.M)
PROJECT = """config_version=5
[application]
config/name="VAC independent Bình Tưới GLB check"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
"""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def has_external_uri(item):
    if isinstance(item, dict):
        return any(
            (key.lower() == "uri" and not (isinstance(value, str) and value.lower().startswith("data:")))
            or has_external_uri(value)
            for key, value in item.items()
        )
    return isinstance(item, list) and any(has_external_uri(entry) for entry in item)


def verify_container(path):
    data = path.read_bytes()
    require(len(data) >= 20, "GLB header is truncated")
    magic, version, size = struct.unpack_from("<4sII", data)
    require(magic == b"glTF" and version == 2 and size == len(data), "not a complete GLB v2")
    cursor = 12
    chunks = []
    while cursor < size:
        require(size - cursor >= 8, "truncated GLB chunk header")
        length, kind = struct.unpack_from("<I4s", data, cursor)
        cursor += 8
        require(length % 4 == 0 and cursor + length <= size, "invalid GLB chunk length")
        chunks.append((kind, data[cursor:cursor + length]))
        cursor += length
    require(chunks[0][0] == b"JSON" and any(kind == b"BIN\0" for kind, _ in chunks), "missing embedded GLB chunks")
    doc = json.loads(chunks[0][1])
    require(doc.get("asset", {}).get("version") == "2.0", "not a glTF v2 asset")
    require(len(doc.get("meshes", [])) == 1, "expected exactly one glTF mesh")
    require(not doc.get("skins") and not doc.get("animations"), "source GLB contains rig or animation")
    require(not has_external_uri(doc), "GLB has a nonembedded URI")
    require(not doc.get("extensions", {}).get("KHR_lights_punctual"), "GLB unexpectedly contains an effect light")
    require(not doc.get("images") and not doc.get("textures"), "expected texture-free GLB")
    require(2 <= len(doc.get("materials", [])) <= 4, "expected two to four source materials")
    return data, {
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "meshes": len(doc["meshes"]),
        "materials": len(doc.get("materials", [])),
        "embedded_images": len(doc.get("images", [])),
        "external_refs": 0,
    }


def run(args, env, log, success_marker=None):
    process = subprocess.run(
        args,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=60,
        check=False,
    )
    text = process.stdout
    if log is not None:
        log.write_text(text, encoding="utf-8")
    print(text, end="" if text.endswith("\n") else "\n")
    require(process.returncode == 0 and not GODOT_ERROR.search(text), f"Godot step failed ({process.returncode})")
    if success_marker is not None:
        require(success_marker in text, "Godot did not finish its validation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--godot", default=os.getenv("GODOT_BIN", "godot"), help="Godot 4.7.2 executable")
    parser.add_argument("--logs-dir", type=Path, help="optional output directory for raw logs, separate from the game")
    args = parser.parse_args()
    try:
        data, info = verify_container(args.glb)
        print("GLB_CONTAINER", json.dumps(info, sort_keys=True))
        godot = shutil.which(os.path.expanduser(args.godot))
        require(godot is not None, "Godot binary not found; use --godot")
        godot = str(Path(godot).resolve())
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True, exist_ok=True)
            (args.logs_dir / "container.json").write_text(json.dumps(info, sort_keys=True) + "\n", encoding="utf-8")
        with tempfile.TemporaryDirectory(prefix="vac-watering-can-import-") as td:
            root = Path(td)
            work = root / "project"
            work.mkdir()
            (work / "project.godot").write_text(PROJECT, encoding="utf-8")
            (work / "watering_can.glb").write_bytes(data)
            shutil.copyfile(Path(__file__).with_name("check_watering_can_glb.gd"), work / "check_watering_can_glb.gd")
            env = dict(os.environ)
            for env_name, dirname in (
                ("XDG_CACHE_HOME", "cache"), ("XDG_CONFIG_HOME", "config"), ("XDG_DATA_HOME", "data")
            ):
                (root / dirname).mkdir()
                env[env_name] = str(root / dirname)
            cmd = [godot, "--headless", "--path", str(work)]
            run([*cmd, "--editor", "--import"], env, args.logs_dir / "import.log" if args.logs_dir else None)
            run(
                [*cmd, "--script", "res://check_watering_can_glb.gd"], env,
                args.logs_dir / "instantiate.log" if args.logs_dir else None,
                success_marker="WATERING_CAN_IMPORT_SMOKE PASS",
            )
        return 0
    except (OSError, ValueError, struct.error, subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
