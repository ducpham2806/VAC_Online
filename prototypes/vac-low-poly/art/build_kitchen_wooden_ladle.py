"""Blender CLI: -b -P build_kitchen_wooden_ladle.py -- OUTPUT.glb [--blend FILE]."""
import argparse
import math
from pathlib import Path
import sys

import bpy


def wood(name, rgb):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    color = tuple(((c / 255 + .055) / 1.055) ** 2.4 for c in rgb)
    material.diffuse_color = (*color, 1)
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .86
    return material


def shell(name, root, rings, wood_slots, band_slots):
    width = len(rings[0])
    verts = [point for ring in rings for point in ring]
    faces = [tuple(reversed(range(width)))]
    slots = [band_slots[0]]
    for row, slot in enumerate(band_slots):
        for i in range(width):
            j = (i+1) % width
            a, b = row*width, (row+1)*width
            faces.append((a+i, a+j, b+j, b+i))
            slots.append(slot)
    faces.append(tuple(range(len(verts)-width, len(verts))))
    slots.append(band_slots[-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for mat in wood_slots:
        mesh.materials.append(mat)
    for face, slot in zip(mesh.polygons, slots):
        face.material_index = slot
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = root


def bowl(root, heartwood, cutwood):
    # Revolve an oval shell from the underside, over the lip and down into the scoop.
    # The small flat at either end of the profile preserves a measurable bottom thickness.
    profile = [(.13, 0), (.40, .002), (.66, .006), (.84, .012),
               (.96, .020), (1, .0235), (.970, .025), (.910, .024),
               (.82, .018), (.66, .012), (.43, .007), (.18, .0045)]
    angles = [math.tau*i/24 for i in range(24)]
    rings = [[(.046*r*math.cos(t), .053*r*math.sin(t), y) for t in angles]
             for r, y in profile]
    shell("Bowl", root, rings, [heartwood, cutwood], [0]*5 + [1]*6)


def handle(root, heartwood):
    # Stations from the butt to the neck. Coordinates here use game Z and game height.
    stations = [(-.270, .044, .0070, .0040), (-.267, .044, .0115, .0060),
                (-.250, .043, .0120, .0062), (-.206, .040, .0096, .0056),
                (-.135, .033, .0082, .0050), (-.073, .024, .0076, .0045),
                (-.054, .020, .0090, .0045), (-.0465, .0175, .0075, .0023)]
    rings = []
    for z, y, rx, ry in stations:
        ring = [(rx*math.cos(t*math.tau/8), -z, y+ry*math.sin(t*math.tau/8))
                for t in range(8)]
        rings.append(ring)
    shell("Handle", root, rings, [heartwood], [0]*(len(stations)-1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("KitchenWoodenLadle", None)
    bpy.context.collection.objects.link(root)
    heartwood = wood("WarmLadleWood", (152, 104, 67))
    cutwood = wood("CarvedWood", (179, 132, 87))
    bowl(root, heartwood, cutwood)
    handle(root, heartwood)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_cameras=False, export_lights=False, export_animations=False)
    if "FINISHED" not in result:
        raise RuntimeError("Wooden ladle export failed")


if __name__ == "__main__":
    main()
