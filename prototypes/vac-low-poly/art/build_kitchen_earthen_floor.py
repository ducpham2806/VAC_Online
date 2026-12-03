"""Blender CLI: -b -P build_kitchen_earthen_floor.py -- OUTPUT.glb [--blend FILE]."""
import argparse
import math
from pathlib import Path
import sys

import bpy


def earth_material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    linear = tuple(((c / 255 + .055) / 1.055) ** 2.4 for c in rgb)
    mat.diffuse_color = (*linear, 1)
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .97
    return mat


def perimeter(inset, height):
    # Counterclockwise from above. Offset the diagonal corner flats along their normals.
    x, y = 2.85 - inset, 2.30 - inset
    corner = .035 - inset * (2 - math.sqrt(2))
    return [(a, b, height) for a, b in (
        (-x + corner, -y), (x - corner, -y), (x, -y + corner), (x, y - corner),
        (x - corner, y), (-x + corner, y), (-x, y - corner), (-x, -y + corner))]


def make_floor(root):
    rings = [perimeter(.022, -.745), perimeter(0, -.723), perimeter(0, -.10),
             perimeter(0, -.014), perimeter(.014, 0)]
    vertices = [point for ring in rings for point in ring]
    sides = len(rings[0])
    faces = [tuple(reversed(range(sides)))]
    material_indices = [0]
    for row in range(len(rings) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            lower, upper = row * sides, (row + 1) * sides
            faces.append((lower + i, lower + j, upper + j, upper + i))
            material_indices.append(int(row >= 2))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))
    material_indices.append(1)
    mesh = bpy.data.meshes.new("FloorBody")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(earth_material("EarthBase", (134, 67, 47)))
    mesh.materials.append(earth_material("Worktop", (174, 149, 99)))
    for polygon, index in zip(mesh.polygons, material_indices):
        polygon.material_index = index
    obj = bpy.data.objects.new("FloorBody", mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = root


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("KitchenEarthenFloor", None)
    bpy.context.collection.objects.link(root)
    make_floor(root)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_cameras=False, export_lights=False, export_animations=False)
    if "FINISHED" not in result:
        raise RuntimeError("Kitchen earthen floor export failed")


if __name__ == "__main__":
    main()
