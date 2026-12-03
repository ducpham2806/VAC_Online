"""Build the flat kitchen clay roof. Blender -b -P SCRIPT -- OUTPUT.glb [--blend FILE]."""
import argparse
import math
import sys
from pathlib import Path

import bpy


def clay(name, lightening):
    material = bpy.data.materials.new(name)
    color = []
    for channel in (174, 87, 61):
        srgb = channel / 255
        srgb += (1 - srgb) * lightening
        color.append(((srgb + 0.055) / 1.055) ** 2.4)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = 0.91
    return material


def finish(obj, name, root, material, bevel_width):
    obj.name = obj.data.name = name
    obj.parent = root
    obj.data.materials.append(material)
    bevel = obj.modifiers.new("Soft fired edges", "BEVEL")
    bevel.width = bevel_width
    bevel.segments = 1
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(40)
    bpy.ops.object.modifier_apply(modifier=bevel.name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("KitchenClayRoof", None)
    bpy.context.collection.objects.link(root)
    palette = [clay("KitchenClay", 0), clay("KitchenClayLight", .04),
               clay("KitchenClayPale", .08)]

    # Blender Z is height. Blender -Y maps to Godot +Z after export.
    bpy.ops.mesh.primitive_cube_add(size=1)
    slab = bpy.context.object
    slab.dimensions = (4.92, 1.36, .13)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish(slab, "RoofSlab", root, palette[0], .012)

    # Undo the placement pitch on the source's world-space vertical offset.
    tiles = []
    for index in range(11):
        center = ((index - 5) * .43, .073 * math.sin(.2), .073 * math.cos(.2))
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.0345, depth=1.29,
                                            location=center, rotation=(math.pi / 2, 0, 0))
        obj = bpy.context.object
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        finish(obj, f"Tile{index + 1:02}", root, palette[index % 3], .003)
        tiles.append(obj)

    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    # Preserve individual tiles for editing, batch the exported geometry by clay shade.
    bpy.ops.object.select_all(action="DESELECT")
    for tile in tiles:
        tile.select_set(True)
    bpy.context.view_layer.objects.active = tiles[0]
    bpy.ops.object.join()
    ridges = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    ridges.name = ridges.data.name = "TileRidges"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_animations=False, export_cameras=False, export_lights=False)
    if "FINISHED" not in result:
        raise RuntimeError("Clay roof export failed")


if __name__ == "__main__":
    main()
