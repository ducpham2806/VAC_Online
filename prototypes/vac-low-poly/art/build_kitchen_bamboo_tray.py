"""Blender CLI: -b -P build_kitchen_bamboo_tray.py -- OUTPUT.glb [--blend FILE]."""
import argparse
import math
import sys
from pathlib import Path

import bpy


def bamboo(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    linear = [((c / 255 + .055) / 1.055) ** 2.4 for c in rgb]
    mat.diffuse_color = (*linear, 1)
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .88
    return mat


def attach(name, root, vertices, faces, materials, indices):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for material in materials:
        mesh.materials.append(material)
    for face, index in zip(mesh.polygons, indices):
        face.material_index = index
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = root


def build_body(root, base, rim):
    segments = 48
    # Cross section runs from underside to the rounded binding, then down the inside.
    profile = [(.253, 0), (.278, .003), (.301, .030), (.308, .039),
               (.310, .045), (.308, .050), (.304, .052), (.299, .050),
               (.297, .045), (.297, .041), (.276, .014), (.268, .011)]
    verts = [(r * math.cos(math.tau*i/segments), r * math.sin(math.tau*i/segments), h)
             for r, h in profile for i in range(segments)]
    faces = [tuple(reversed(range(segments)))]
    indices = [0]
    for row in range(len(profile) - 1):
        for i in range(segments):
            j = (i + 1) % segments
            a, b = row * segments, (row + 1) * segments
            faces.append((a+i, a+j, b+j, b+i))
            indices.append(int(2 <= row <= 8))
    faces.append(tuple(range(len(verts) - segments, len(verts))))
    indices.append(0)
    attach("TrayBody", root, verts, faces, [base, rim], indices)


def build_weave(root, warp, weft):
    pitch, half_width, radius = .032, .014, .277
    verts, faces, indices = [], [], []
    for axis in range(2):
        for band in range(-8, 9):
            center = band * pitch
            sides = (center - half_width, center + half_width)
            ends = [math.sqrt(radius**2 - side**2) for side in sides]
            # Constant height throughout each crossing. Ramp in the gap to the next band.
            stops = [(k*pitch + offset, k) for k in range(-9, 10)
                     for offset in (-half_width, half_width)]
            first = len(verts)
            for t, k in stops:
                for side, end in zip(sides, ends):
                    pos = max(-end, min(t, end))
                    height = .015 if (band + k + axis) % 2 else .013
                    # Blend into the sloping inner lip, keeping the cut ends buried.
                    dist = math.hypot(pos, side)
                    height += max(0, dist - .267) * .14
                    verts.append((pos, side, height) if axis == 0 else (side, pos, height))
            for i in range(len(stops)-1):
                a = first + 2*i
                if all(verts[a+j][:2] == verts[a+2+j][:2] for j in (0, 1)):
                    continue
                face = (a, a+2, a+3, a+1)
                # At the circular perimeter one side may already have ended.
                unique = []
                for v in face:
                    if all(verts[v][:2] != verts[u][:2] for u in unique):
                        unique.append(v)
                faces.append(tuple(unique if axis == 0 else reversed(unique)))
                indices.append(axis)
    attach("Weave", root, verts, faces, [warp, weft], indices)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("KitchenBambooTray", None)
    bpy.context.collection.objects.link(root)
    build_body(root, bamboo("BambooBacking", (141, 102, 60)), bamboo("BoundRim", (169, 119, 64)))
    build_weave(root, bamboo("SplitBambooWarp", (205, 169, 109)), bamboo("SplitBambooWeft", (179, 137, 80)))
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_cameras=False, export_lights=False, export_animations=False)
    if "FINISHED" not in result:
        raise RuntimeError("Kitchen bamboo tray export failed")


if __name__ == "__main__":
    main()
