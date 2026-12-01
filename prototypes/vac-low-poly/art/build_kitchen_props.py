"""Build the editable low-poly kitchen props with Blender's Python API."""

from math import cos, pi, sin
from pathlib import Path

import bpy


def matte(name, hex_color):
    channels = [int(hex_color[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
              for value in channels]
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*linear, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = 0.82
    return material


def lathe(name, profile, material, *, sides=12, center=(0, 0)):
    vertices = []
    for radius, height in profile:
        for side in range(sides):
            angle = side * 2 * pi / sides
            vertices.append((center[0] + radius * cos(angle), center[1] + radius * sin(angle), height))

    faces = [tuple(reversed(range(sides)))]
    for ring in range(len(profile) - 1):
        for side in range(sides):
            current = ring * sides + side
            following = ring * sides + (side + 1) % sides
            faces.append((current, following, following + sides, current + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    prop = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(prop)
    prop.data.materials.append(material)
    return prop


def export_props(path, parts):
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    asset_dir = Path(__file__).resolve().parents[2] / "vac-p2-godot" / "Godot-Thu-Trung-Hai-O" / "asset"

    clay = matte("DatNung", "995843")
    fired_clay = matte("NapDat", "754131")
    trim = matte("MenDat", "BB805C")
    glaze = matte("MenXanh", "66867B")
    cream = matte("MenKem", "DFCAA4")
    rice = matte("ComTrang", "FFF1CB")

    pot = lathe("ThanNoi", [
        (0.35, 0.00), (0.43, 0.05), (0.57, 0.17), (0.68, 0.34),
        (0.67, 0.48), (0.60, 0.60), (0.51, 0.67), (0.55, 0.70),
    ], clay)
    rim = lathe("VienNoi", [(0.52, 0.656), (0.56, 0.67), (0.56, 0.70), (0.53, 0.712)], trim)
    lid = lathe("NapNoi", [(0.54, 0.71), (0.56, 0.74), (0.43, 0.79), (0.20, 0.82), (0.10, 0.83)], fired_clay)
    knob = lathe("NumNap", [(0.069, 0.822), (0.064, 0.86), (0.106, 0.88), (0.087, 0.925)], trim, sides=10)
    export_props(asset_dir / "noi-dat.glb", [pot, rim, lid, knob])

    bowl = lathe("BatMen", [
        (0.16, 0.00), (0.21, 0.04), (0.22, 0.07), (0.32, 0.105),
        (0.39, 0.225), (0.41, 0.285), (0.374, 0.285), (0.35, 0.22), (0.19, 0.10),
    ], glaze)
    bowl_rim = lathe("VienBat", [(0.398, 0.255), (0.414, 0.282), (0.407, 0.299), (0.37, 0.299)], cream)
    rice_mound = lathe("Com", [(0.27, 0.22), (0.34, 0.278), (0.31, 0.327), (0.23, 0.367), (0.09, 0.39)], rice)
    export_props(asset_dir / "bat-com.glb", [bowl, bowl_rim, rice_mound])


if __name__ == "__main__":
    main()
