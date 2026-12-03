"""Blender CLI: -b -P build_kitchen_prep_table.py -- OUTPUT.glb [--blend FILE]."""
import argparse
import sys
from pathlib import Path

import bpy


def timber(name, color):
    material = bpy.data.materials.new(name)
    srgb = [int(color[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb]
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .88
    return material


class Joinery:
    """Batch wooden pieces into one mesh per functional part, using Blender Z up."""
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.materials = []

    def face(self, indices, index):
        self.faces.append(indices)
        self.materials.append(index)

    def beam(self, center, width, depth, bottom, top, slot, chamfer, foot_inset=0):
        x, y = center
        rings = []
        for height, inset in [(bottom, chamfer + foot_inset), (bottom + chamfer, foot_inset),
                              (top - chamfer, 0), (top, chamfer)]:
            rx, ry = width / 2 - inset, depth / 2 - inset
            c = chamfer
            outline = [(-rx+c,-ry), (rx-c,-ry), (rx,-ry+c), (rx,ry-c),
                       (rx-c,ry), (-rx+c,ry), (-rx,ry-c), (-rx,-ry+c)]
            start = len(self.vertices)
            self.vertices.extend((x+dx, y+dy, height) for dx, dy in outline)
            rings.append(tuple(range(start, start+8)))
        self.face(rings[0][::-1], slot)
        for a, b in zip(rings, rings[1:]):
            for i in range(8):
                j = (i+1) % 8
                self.face((a[i], a[j], b[j], b[i]), slot)
        self.face(rings[-1], slot)

    def finish(self, name, palette, parent):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        if mesh.validate():
            raise ValueError(f"Invalid {name}")
        mesh.update()
        for material in palette:
            mesh.materials.append(material)
        for poly, material in zip(mesh.polygons, self.materials, strict=True):
            poly.material_index = material
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("KitchenPrepTable", None)
    bpy.context.collection.objects.link(root)
    planks = Joinery()
    # Three flush boards. The dish contact point is well inside the middle one.
    gap = .005
    depth = (.930 - 2*gap)/3
    for i in range(3):
        planks.beam((0, (i-1)*(depth+gap)), 1.52, depth, .958, 1.055, i, .007)
    planks.finish("Tabletop", [timber("HoneyBamboo", "B59160"), timber("CutBamboo", "BE9B69"),
                               timber("WarmBamboo", "AE895A")], root)

    post = timber("OiledTimber", "705039")
    rail = timber("CrossGrain", "856144")
    legs, braces = Joinery(), Joinery()
    # Source end supports are 0.65 deep at Godot Z=-0.03 relative to the top.
    for x in (-.59, .59):
        for y in (-.228, .288):
            legs.beam((x, y), .14, .134, 0, .950, 0, .008, foot_inset=.008)
        braces.beam((x, .030), .136, .65, .895, .974, 0, .006)
        braces.beam((x, .030), .070, .516, .208, .278, 0, .005)
    for y in (-.228, .288):
        braces.beam((0, y), 1.18, .070, .895, .974, 0, .006)
    legs.finish("Legs", [post], root)
    braces.finish("Braces", [rail], root)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_animations=False, export_cameras=False, export_lights=False)
    if "FINISHED" not in result:
        raise RuntimeError("Kitchen prep table export failed")


if __name__ == "__main__":
    main()
