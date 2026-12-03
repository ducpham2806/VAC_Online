"""Export the two static coop art candidates in overview-map units.

Usage: blender --background --python-exit-code 1 --python build_estate_coop.py -- OUTPUT_DIR
The origin sits at ground center. Blender -Y is the doorway (Godot +Z).
"""

import sys
from pathlib import Path

import bpy
from mathutils import Vector


PALETTE = {
    "Base": "978269", "Frame": "694331", "Bamboo": "BA8951",
    "BambooLight": "D3A66A", "Clay": "B46546", "ClayLight": "C67955",
    "ClayShade": "96523D", "WornWood": "776554", "WornClay": "986A53",
}
BOX_FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
SIGNS = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
         (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]


def matte(name, code):
    def linear(channel):
        value = int(channel, 16) / 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    material = bpy.data.materials.new(name)
    rgb = tuple(linear(code[i:i + 2]) for i in (0, 2, 4))
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = 0.88
    return material


class Geometry:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.slots = []

    def append(self, vertices, faces, material):
        offset = len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.extend(tuple(offset + i for i in face) for face in faces)
        self.slots.extend([material] * len(faces))

    def box(self, center, size, material):
        self.append(
            [tuple(c + sign * width / 2 for c, sign, width in zip(center, signs, size))
             for signs in SIGNS], BOX_FACES, material,
        )

    def beam(self, start, end, across, depth, material):
        start, end = Vector(start), Vector(end)
        z = (end - start).normalized()
        hint = Vector((1, 0, 0)) if abs(z.x) < 0.9 else Vector((0, 1, 0))
        x = (hint - z * z.dot(hint)).normalized()
        y = z.cross(x)
        center = (start + end) / 2
        self.append(
            [tuple(center + x * sx * across / 2 + y * sy * depth / 2
                   + z * sz * (end - start).length / 2) for sx, sy, sz in SIGNS],
            BOX_FACES, material,
        )

    def tile(self, x0, x1, near, far, side, material):
        def elevation(y):
            return 1.41 - 0.44 * y

        # A small ridge on the top facet reads as individually laid clay, not texture.
        ring = [(x0, -0.034), (x1, -0.034), (x1, 0.0),
                ((x0 + x1) / 2, 0.017), (x0, 0.0)]
        verts = [(x, side * y, elevation(y) + dz) for y in (near, far) for x, dz in ring]
        faces = [tuple(reversed(range(5))), tuple(range(5, 10))]
        faces.extend((i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5))
        if side == 1:
            faces = [tuple(reversed(f)) for f in faces]
        self.append(verts, faces, material)

    def make_object(self, name, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        active = [key for key in PALETTE if key in self.slots]
        for key in active:
            mesh.materials.append(materials[key])
        slot_ids = {key: i for i, key in enumerate(active)}
        for face, slot in zip(mesh.polygons, self.slots):
            face.material_index = slot_ids[slot]
        model = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(model)
        return model


def build(name, ruined, materials):
    g = Geometry()
    frame = "WornWood" if ruined else "Frame"
    g.box((0, 0, 0.055), (1.99, 1.44, 0.11), "Base")
    g.box((0, -0.76, 0.04), (0.66, 0.18, 0.08), "Base")
    g.box((0, 0, 0.15), (1.85, 1.29, 0.08), frame)
    for x in (-0.91, 0.91):
        for y in (-0.61, 0.61):
            g.box((x, y, 0.56), (0.11, 0.11, 0.9), frame)
        for z in (0.21, 0.56, 0.96):
            g.box((x, 0, z), (0.075, 1.25, 0.062), frame)
        for i in range(11):
            if ruined and x > 0 and i in (5, 6, 8):
                continue
            y = (i - 5) * 0.105
            if ruined and x > 0 and i in (4, 7):
                g.beam((x, y, 0.21), (x + 0.095, y + 0.025, 0.44), 0.052, 0.047, "WornWood")
            else:
                g.box((x, y, 0.59), (0.041, 0.050, 0.755),
                      "BambooLight" if not ruined and i % 3 == 0 else "Bamboo")
    for y in (-0.61, 0.61):
        g.box((0, y, 0.96), (1.94, 0.08, 0.085), frame)
    for x in (-0.91, 0.91):
        for sign in (-1, 1):
            g.beam((x, sign * 0.64, 1.04), (x, 0, 1.34), 0.06, 0.07, frame)
    for x in (-0.32, 0.32):
        g.box((x, -0.626, 0.56), (0.08, 0.095, 0.82), frame)
    for i in range(15):
        x = (i - 7) * 0.116
        if abs(x) > 0.34 and not (ruined and i in (10, 11, 12)):
            g.box((x, -0.615, 0.59), (0.048, 0.045, 0.76), "Bamboo")
        g.box((x, 0.61, 0.59), (0.056, 0.045, 0.76), "Bamboo")
    for x in (-0.62, 0.62):
        for z in (0.23, 0.58):
            g.box((x, -0.626, z), (0.58, 0.071, 0.057), frame)
    if ruined:
        g.beam((-0.23, -0.69, 0.20), (-0.11, -0.75, 0.76), 0.08, 0.06, frame)
        g.beam((-0.27, -0.69, 0.21), (0.23, -0.79, 0.42), 0.08, 0.055, "WornWood")
    else:
        for i in range(6):
            g.box(((i - 2.5) * 0.087, -0.666, 0.52), (0.058, 0.048, 0.65), "BambooLight")
        for z in (0.25, 0.78):
            g.box((0, -0.693, z), (0.568, 0.072, 0.072), "Frame")
        g.beam((-0.25, -0.701, 0.26), (0.25, -0.701, 0.76), 0.059, 0.038, "Frame")
        g.box((0.18, -0.738, 0.55), (0.119, 0.022, 0.035), "Frame")
    for side in (-1, 1):
        for x in (-1.09, -0.70, -0.26, 0.22, 0.66, 1.09):
            g.beam((x, 0, 1.372), (x, side * 0.779, 1.035), 0.07, 0.056, frame)
        for j in range(4):
            near, far = j * 0.19, (j + 1) * 0.19 + 0.032
            for i in range(10):
                if ruined and side == -1 and ((i in (6, 7, 8) and j >= 1) or (i == 9 and j == 2)):
                    continue
                if ruined and side == 1 and i in (2, 3) and j == 3:
                    continue
                clay = "WornClay" if ruined else ("Clay", "ClayShade", "ClayLight")[(i + j * 2) % 3]
                g.tile(-1.14 + i * 0.228, -1.14 + (i + 1) * 0.228 - 0.009, near, far, side, clay)
    for i in range(10):
        g.box((-1.026 + i * 0.228, 0, 1.426), (0.223, 0.116, 0.078),
              "WornClay" if ruined else ("ClayShade" if i % 3 == 0 else "Clay"))
    return g.make_object(name, materials)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(args) != 1:
        raise SystemExit("Pass one output directory after --")
    out = Path(args[0]).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials = {name: matte(name, code) for name, code in PALETTE.items()}
    for name, ruined in (("coop_ruined", True), ("coop_repaired", False)):
        model = build(name, ruined, materials)
        model.select_set(True)
        bpy.context.view_layer.objects.active = model
        bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"),
                                  export_format="GLB", use_selection=True)
        bpy.data.objects.remove(model, do_unlink=True)


if __name__ == "__main__":
    main()
