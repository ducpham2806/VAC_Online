"""Blender CLI: -b -P build_kitchen_roof_frame.py -- OUTPUT.glb [--blend FILE]."""
import argparse
import math
import sys
from pathlib import Path

import bpy


def wood(name, color):
    material = bpy.data.materials.new(name)
    srgb = [int(color[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb]
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .88
    return material


def timber(name, position, size, mat, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("Planed corners", "BEVEL")
    mod.width = bevel
    mod.segments = 1
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def join(parts, name, root):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    obj = parts[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.name = obj.data.name = name
    obj.parent = root


def cylinder(x, y, radius, depth):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=radius, depth=depth,
                                        location=(x, y, 1.865), rotation=(math.pi/2, 0, 0))
    return bpy.context.object


def inset_pin(beam, x, material):
    # The front is at Blender Y=-.100 (Godot Z=+.100). A shallow socket
    # leaves an actual recessed seat around each end-grain pin.
    cutter = cylinder(x, -.098, .032, .030)
    bpy.context.view_layer.objects.active = beam
    mod = beam.modifiers.new("Pin socket", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    pin = cylinder(x, -.090, .0295, .016)
    pin.data.materials.append(material)
    return pin


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("KitchenRoofFrame", None)
    bpy.context.collection.objects.link(root)
    post = wood("AgedKitchenTimber", "76533C")
    rail = wood("PlanedCrossbeam", "855D40")
    pegs = wood("WoodenPinEndgrain", "BC9064")
    uprights = [timber("Post", (x, 0, .95), (.17, .17, 1.90), post, .008)
                for x in (-2.2, 2.2)]
    join(uprights, "Posts", root)
    beam = timber("Beam", (0, .02, 1.88), (4.70, .24, .21), rail, .010)
    pins = [inset_pin(beam, x, pegs) for x in (-2.2, 2.2)]
    join([beam, *pins], "Crossbeam", root)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_animations=False, export_cameras=False, export_lights=False)
    if "FINISHED" not in result:
        raise RuntimeError("Kitchen roof frame export failed")


if __name__ == "__main__":
    main()
