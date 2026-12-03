"""Blender CLI: -b -P build_fish_soup_bowl.py -- OUTPUT.glb [--source bat-com.glb] [--blend FILE]."""
import argparse
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy


SOURCE_SHA = "fd7643388a25580fc65807e1a6d7b94ad6b6419357ac5b327d59ae8998f956cf"
SURFACE = .276


def matte(name, color, roughness=.82):
    material = bpy.data.materials.new(name)
    srgb = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rgb = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb]
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = roughness
    return material


class Geometry:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.indices = []

    def row(self, points):
        start = len(self.vertices)
        self.vertices.extend(points)
        return tuple(range(start, len(self.vertices)))

    def face(self, vertices, material=0):
        self.faces.append(vertices)
        self.indices.append(material)

    def bridge(self, a, b, material=0):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            self.face((a[i], a[j], b[j], b[i]), material)

    def object(self, name, materials, root):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        if mesh.validate():
            raise ValueError(f"Invalid {name} mesh")
        mesh.update()
        for material in materials:
            mesh.materials.append(material)
        for face, material in zip(mesh.polygons, self.indices, strict=True):
            face.material_index = material
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = root


def open_rim(rim):
    # The rice prop's rim is a capped lathe. Keep its 12-sided exterior and
    # form a shallow inner lip instead of covering the soup with the old caps.
    edit = bmesh.new()
    edit.from_mesh(rim.data)
    for height in (.255, .299):
        caps = [f for f in edit.faces if all(abs(v.co.z - height) < 1e-5 for v in f.verts)]
        if not caps:
            raise ValueError("Unexpected source rim")
        bmesh.ops.delete(edit, geom=caps, context="FACES")
    edit.to_mesh(rim.data)
    edit.free()
    geo = Geometry()
    rings = []
    for radius, height in [(.370, .299), (.361, .295), (.361, .277), (.365, .270)]:
        rings.append(geo.row([(radius * math.cos(i * math.tau / 12),
                               radius * math.sin(i * math.tau / 12), height) for i in range(12)]))
    for a, b in zip(rings, rings[1:]):
        geo.bridge(a, b)
    geo.object("InsideLip", [rim.data.materials[0]], rim)


def soup(root):
    geo = Geometry()
    # Match the twelve-sided bowl wall. A slight meniscus catches the rim light.
    rings = []
    for radius, height in [(.352, .259), (.365, .277), (.348, SURFACE)]:
        rings.append(geo.row([(radius * math.cos(i * math.tau / 12),
                               radius * math.sin(i * math.tau / 12), height) for i in range(12)]))
    geo.face(rings[0][::-1])
    for a, b in zip(rings, rings[1:]):
        geo.bridge(a, b)
    geo.face(rings[-1])
    geo.object("Broth", [matte("GoldenBroth", "CCAD64", .62)], root)


def pose(x, y, angle, u, v, h):
    return (x + u * math.cos(angle) - v * math.sin(angle),
            y + u * math.sin(angle) + v * math.cos(angle), SURFACE + h)


def vegetables(root):
    geo = Geometry()
    for x, y, angle, size in [(-.19, .09, 2.35, 1), (-.12, .12, .65, 1.02),
                               (.115, .15, .55, .82), (-.21, -.11, -2.5, .70)]:
        strips = []
        # Thick pale stalk opens into a folded, slightly scalloped mustard leaf.
        for u, width, crown in [(-.117, .018, .006), (-.071, .024, .014),
                                 (-.034, .041, .026), (.005, .059, .032),
                                 (.042, .048, .028), (.069, .050, .036), (.110, .008, .020)]:
            pts = [pose(x, y, angle, u * size, v * size, z * size)
                   for v, z in [(-width, crown - .012), (-.005, crown),
                                (.005, crown + .002), (width, crown - .015)]]
            strips.append(geo.row(pts))
        for k, (a, b) in enumerate(zip(strips, strips[1:])):
            for j in range(3):
                material = 2 if k < 2 or j == 1 else (0 if j == 0 else 1)
                geo.face((a[j], b[j], b[j + 1], a[j + 1]), material)
        perimeter = [r[0] for r in strips] + list(strips[-1][1:]) + [r[-1] for r in reversed(strips[:-1])] + list(reversed(strips[0][1:-1]))
        lower = geo.row([(geo.vertices[i][0], geo.vertices[i][1], SURFACE - .007) for i in perimeter])
        geo.bridge(lower, perimeter)
        geo.face(lower[::-1])
    geo.object("Greens", [matte("MustardLeaf", "417D46"), matte("LeafFold", "609553"),
                          matte("MustardStem", "ACBD72")], root)


def fish_steaks(root):
    geo = Geometry()
    # Each cross-cut has an olive skin band, pale flesh, and a central vertebra.
    for x, y, angle, size in [(.080, -.096, -.46, 1), (.175, .045, .59, .76)]:
        rings = []
        for radius, height in [(1, -.008), (1, .032), (.90, .039), (.23, .043), (.13, .042)]:
            pts = []
            for i in range(14):
                t = i * math.tau / 14
                u = .127 * math.cos(t)
                v = .073 * math.sin(t) * (1 + .24 * math.cos(t))
                pts.append(pose(x, y, angle, u * radius * size, v * radius * size,
                                (height + .065 * u * radius) * size))
            rings.append(geo.row(pts))
        geo.face(rings[0][::-1])
        for band, (a, b) in enumerate(zip(rings, rings[1:])):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                mat = 0 if band <= 1 else (2 if band == 3 or i in (3, 9) else 1)
                geo.face((a[i], a[j], b[j], b[i]), mat)
        geo.face(rings[-1], 3)
    geo.object("Fish", [matte("PerchSkin", "65786B"), matte("PoachedFish", "E9D4AC"),
                        matte("FleshFold", "C7AC8F"), matte("Vertebra", "F3E2CA")], root)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    default = Path(__file__).resolve().parents[2] / "vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/bat-com.glb"
    source = (args.source or default).resolve()
    if source == args.output.resolve() or hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA:
        parser.error("Use the verified bat-com.glb as source and a separate output path.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    bpy.data.objects.remove(bpy.data.objects["Com"], do_unlink=True)
    root = bpy.data.objects.new("FishSoupBowl", None)
    bpy.context.collection.objects.link(root)
    bowl = bpy.data.objects["BatMen"]
    bowl.name = "Bowl"
    bowl.parent = root
    rim = bpy.data.objects["VienBat"]
    rim.name = "BowlRim"
    rim.parent = bowl
    open_rim(rim)
    soup(root)
    vegetables(root)
    fish_steaks(root)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_animations=False, export_cameras=False, export_lights=False)
    if "FINISHED" not in result:
        raise RuntimeError("Fish soup bowl export failed")


if __name__ == "__main__":
    main()
