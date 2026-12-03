"""Build the standalone VAC clay wood stove. Blender CLI: OUTPUT.glb [--blend FILE]."""
import argparse
import math
import sys
from pathlib import Path

import bpy


def clay(name, color):
    mat = bpy.data.materials.new(name)
    srgb = [int(color[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb]
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .89
    return mat


class Mesh:
    def __init__(self):
        self.verts, self.faces, self.slots = [], [], []

    def ring(self, points):
        start = len(self.verts)
        self.verts.extend(points)
        return tuple(range(start, len(self.verts)))

    def face(self, indices, slot):
        self.faces.append(indices)
        self.slots.append(slot)

    def join(self, a, b, slot):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            self.face((a[i], a[j], b[j], b[i]), slot)

    def build(self, name, palette, root):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        if mesh.validate():
            raise ValueError(f"Invalid {name} mesh")
        mesh.update()
        for mat in palette:
            mesh.materials.append(mat)
        for p, slot in zip(mesh.polygons, self.slots, strict=True):
            p.material_index = slot
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = root


def silhouette(rx, low, high, cut_x, cut_y):
    return [(-rx+cut_x, low), (rx-cut_x, low), (rx, low+cut_y),
            (rx, high-cut_y), (rx-cut_x, high), (-rx+cut_x, high),
            (-rx, high-cut_y), (-rx, low+cut_y)]


def section(mesh, depth, outline):
    # Author profiles in Godot front (+Z) and up (+Y), then map into Blender.
    return mesh.ring([(x, -depth, y) for x, y in outline])


def make_stove(root, earth, base_clay, edge, soot):
    plinth = Mesh()
    levels = []
    for inset, h in [(.035, 0), (0, .022), (0, .212), (.034, .24)]:
        outline = silhouette(1.4-inset, -.96+inset, .96-inset, .085, .085)
        levels.append(plinth.ring([(x-.01, z-.02, h) for x, z in outline]))
    plinth.face(levels[0][::-1], 0)
    for a, b in zip(levels, levels[1:]):
        plinth.join(a, b, 0)
    plinth.face(levels[-1], 0)
    plinth.build("StoveBase", [base_clay], root)

    body = Mesh()
    wall = silhouette(1.01, .165, .715, .10, .055)
    lip = silhouette(.975, .176, .702, .085, .05)
    # Sides and top end at the pierced facade; no polygon spans the doorway.
    back = section(body, -.81, lip)
    middle = section(body, -.76, wall)
    front = section(body, .755, wall)
    facade = section(body, .81, lip)
    body.face(back[::-1], 0)
    for a, b in [(back, middle), (middle, front), (front, facade)]:
        body.join(a, b, 0)
    mouth = silhouette(.35, .245, .59, .056, .065)
    opening = section(body, .81, mouth)
    body.join(facade, opening, 0)
    body.build("StoveBody", [earth], root)

    lining = Mesh()
    rim = section(lining, .81, mouth)
    throat = section(lining, .766, silhouette(.328, .254, .574, .050, .057))
    deep = section(lining, .175, silhouette(.296, .267, .548, .045, .051))
    lining.join(rim, throat, 0)
    lining.join(throat, deep, 1)
    lining.face(deep, 1)
    lining.build("Firebox", [edge, soot], root)


def make_firewood(root):
    wood = Mesh()
    for i, (x, front, angle) in enumerate([(-.138, .916, -.065), (.002, .872, .030), (.145, .899, .075)]):
        rings = []
        for j, (depth, radius) in enumerate([(front-.48, .043), (front-.12, .050), (front, .047)]):
            axis_x = x + (front-depth)*angle
            pts = []
            for k in range(8):
                phi = math.tau*k/8 + i*.33
                pts.append((axis_x + radius*math.cos(phi), -depth,
                            .305 + radius*math.sin(phi) + .009*j/2))
            rings.append(wood.ring(pts))
        wood.face(rings[0][::-1], 1)
        wood.join(rings[0], rings[1], 0)
        wood.join(rings[1], rings[2], 0)
        cut = wood.ring([(x + .78*(wood.verts[v][0]-x), -front-.001,
                          .314 + .78*(wood.verts[v][2]-.314)) for v in rings[2]])
        wood.join(rings[2], cut, 0)
        wood.face(cut, 1)
    wood.build("Firewood", [clay("DarkBark", "674534"), clay("SplitWood", "AC8054")], root)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("ClayWoodStove", None)
    bpy.context.collection.objects.link(root)
    make_stove(root, clay("BurnishedEarth", "A55F47"), clay("FoundationClay", "81543F"),
               clay("FiredLip", "86523F"), clay("KilnInterior", "503C35"))
    make_firewood(root)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_animations=False, export_cameras=False, export_lights=False)
    if "FINISHED" not in result:
        raise RuntimeError("Clay wood stove export failed")


if __name__ == "__main__":
    main()
