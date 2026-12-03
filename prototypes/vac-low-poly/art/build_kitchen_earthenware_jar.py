"""Blender CLI: -b -P build_kitchen_earthenware_jar.py -- OUTPUT.glb [--blend FILE]."""
import argparse
import math
import sys
from pathlib import Path

import bpy


SIDES = 20
DEPTH_RATIO = .47 / .49


def ceramic(name, color, roughness):
    srgb = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rgb = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = roughness
    return mat


def surface(name, profile, materials, root, close_start=False, close_end=False):
    """Ordered radial profile; slot on each ring colors its outgoing strip."""
    vertices = []
    faces = []
    slots = []
    for radius, height, _ in profile:
        for i in range(SIDES):
            angle = i * math.tau / SIDES
            vertices.append((radius * math.cos(angle), radius * DEPTH_RATIO * math.sin(angle), height))
    if close_start:
        faces.append(tuple(reversed(range(SIDES))))
        slots.append(profile[0][2])
    for row, (_, _, slot) in enumerate(profile[:-1]):
        for i in range(SIDES):
            a, b = row * SIDES + i, row * SIDES + (i + 1) % SIDES
            faces.append((a, b, b + SIDES, a + SIDES))
            slots.append(slot)
    if close_end:
        start = (len(profile) - 1) * SIDES
        faces.append(tuple(range(start, start + SIDES)))
        slots.append(profile[-1][2])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate():
        raise ValueError(f"Invalid mesh: {name}")
    mesh.update()
    for mat in materials:
        mesh.materials.append(mat)
    for face, index in zip(mesh.polygons, slots, strict=True):
        face.material_index = index
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = root


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("KitchenEarthenwareJar", None)
    bpy.context.collection.objects.link(root)
    earthen = ceramic("FiredKitchenClay", "A76849", .87)
    glaze = ceramic("UmberSlip", "724634", .76)
    edge = ceramic("RolledLip", "B77955", .84)
    lining = ceramic("UnglazedInterior", "966447", .91)
    # Raised foot, broad straight sides, a shoulder slip band and a rolled rim.
    surface("JarBody", [
        (.155, 0, 1), (.170, .008, 1), (.173, .031, 0),
        (.192, .051, 0), (.210, .099, 0), (.232, .230, 0),
        (.245, .393, 0), (.243, .441, 1), (.241, .470, 0),
        (.232, .503, 0), (.223, .536, 0), (.223, .548, 1),
        (.236, .552, 2), (.241, .564, 2), (.237, .574, 2),
        (.229, .580, 2), (.207, .580, 2), (.198, .572, 2)],
        [earthen, glaze, edge], root, close_start=True)
    # The two meshes meet at the SAME ring. Only the interior floor is capped.
    surface("JarInterior", [
        (.198, .572, 0), (.196, .557, 0), (.198, .534, 0),
        (.211, .492, 0), (.220, .440, 0), (.221, .388, 0),
        (.209, .232, 0), (.184, .111, 0), (.166, .080, 0),
        (.145, .064, 0)], [lining], root, close_end=True)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_animations=False, export_cameras=False, export_lights=False)
    if "FINISHED" not in result:
        raise RuntimeError("Jar export failed")


if __name__ == "__main__":
    main()
