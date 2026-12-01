"""Generate the two low-poly rice-plot models for the P2 garden."""

from math import cos, pi, sin
from pathlib import Path

import bpy


def matte(name, rgb):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = 0.88
    return material


def make_plot(mature, materials):
    """Build one mesh with shared material surfaces for all 25 clumps."""
    vertices, faces, slots = [], [], []

    def add_patch(points, polygons, material):
        start = len(vertices)
        vertices.extend(points)
        faces.extend(tuple(start + index for index in polygon) for polygon in polygons)
        slots.extend([material] * len(polygons))

    for row in range(5):
        for column in range(5):
            x = (column - 2) * 0.61
            y = (row - 2) * 0.68
            rotation = (row * 0.73 + column * 0.51) % (2 * pi)
            height = (0.51 if mature else 0.34) + 0.025 * ((row + column) % 3)
            for blade in range(3):
                angle = rotation + 2 * pi * blade / 3
                direction = (cos(angle), sin(angle))
                across = (-direction[1], direction[0])
                points = []
                for reach, level, width in [(0.02, 0, 0.017), (0.06, 0.51, 0.041),
                                             (0.13, 0.83, 0.027), (0.21, 0.91, 0.001)]:
                    for side in (-1, 0, 1):
                        points.append((x + reach * direction[0] + side * width * across[0],
                                       y + reach * direction[1] + side * width * across[1],
                                       height * level + (0.01 if side == 0 and level > 0 else 0)))
                strips = [(base, base + 3, base + 4, base + 1)
                          for base in (0, 1, 3, 4, 6, 7)]
                add_patch(points, strips, 0)
            if mature:
                points = []
                for reach, level, radius in [(0.06, 0.83, 0.012), (0.10, 1.06, 0.039),
                                              (0.16, 1.09, 0.035), (0.20, 1.02, 0.012)]:
                    for side in range(6):
                        angle = side * pi / 3
                        points.append((x + reach * cos(rotation) + radius * cos(angle),
                                       y + reach * sin(rotation) + radius * sin(angle), height * level))
                shell = [(ring * 6 + side, ring * 6 + (side + 1) % 6,
                          (ring + 1) * 6 + (side + 1) % 6, (ring + 1) * 6 + side)
                         for ring in range(3) for side in range(6)]
                shell += [tuple(reversed(range(6))), tuple(range(18, 24))]
                add_patch(points, shell, 1)

    name = "LuaChin" if mature else "LuaDangLon"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for material in materials:
        mesh.materials.append(material)
    for polygon, slot in zip(mesh.polygons, slots):
        polygon.material_index = slot
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    asset_dir = Path(__file__).resolve().parents[2] / "vac-p2-godot" / "Godot-Thu-Trung-Hai-O" / "asset"
    stages = [
        ("lua-dang-lon", False, [matte("LaXanh", (0.14, 0.25, 0.062))]),
        ("lua-chin", True, [matte("LaGia", (0.26, 0.30, 0.074)), matte("BongLua", (0.72, 0.44, 0.083))]),
    ]
    for name, mature, materials in stages:
        plot = make_plot(mature, materials)
        plot.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(asset_dir / f"{name}.glb"), export_format="GLB", use_selection=True)
        bpy.data.objects.remove(plot, do_unlink=True)


if __name__ == "__main__":
    main()
