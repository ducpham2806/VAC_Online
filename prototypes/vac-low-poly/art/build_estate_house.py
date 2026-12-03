"""Build the VAC P2 Nhà Chính repair pair, aligned to farm.gd's _house.

blender -b --python-exit-code 1 --python build_estate_house.py -- /path/to/output
Without an output argument uses a new temporary directory, never the live assets.
Blender -Y is the front; the glTF Y-up conversion maps this to Godot +Z.
"""

import argparse
import math
from pathlib import Path
import sys
import tempfile

import bpy
from mathutils import Vector


# World-space vertices in metres, one mesh/pivot per state.
PALETTE = {
    "plaster": ("E9CB94", "B5A178"),
    "masonry": ("C19D6B", "908269"),
    "wood": ("6C4431", "69503A"),
    "wood_light": ("A66F45", "897454"),
    "stone": ("836C55", "7E7466"),
    "shadow": ("412C24", "39332B"),
    "roof": ("AE573D", "855A45"),
    "roof_alt": ("B96344", "92664D"),
    "roof_dark": ("8F4534", "6A4D3B"),
    "roof_high": ("C3744A", "A47455"),
}


def material(name, code):
    srgb = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rgba = (*(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb), 1)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = 0.88
    return mat


class Model:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.keys = []

    def add(self, points, faces, key):
        start = len(self.verts)
        self.verts.extend(points)
        self.faces.extend(tuple(start + p for p in face) for face in faces)
        self.keys.extend([key] * len(faces))

    def prism(self, top, direction, key):
        n = len(top)
        points = [Vector(p) for p in top]
        direction = Vector(direction)
        # Winding of top must face away from the extrusion.
        if (points[1] - points[0]).cross(points[2] - points[0]).dot(direction) > 0:
            points.reverse()
        self.add(
            points + [p + direction for p in points],
            [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
            + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)],
            key,
        )

    def box(self, center, dimensions, key, yaw=0):
        x, y, z = center
        a, b, c = [d / 2 for d in dimensions]
        co, si = math.cos(yaw), math.sin(yaw)
        top = [(x + dx * co - dy * si, y + dx * si + dy * co, z + c)
               for dx, dy in [(-a, -b), (a, -b), (a, b), (-a, b)]]
        self.prism(top, (0, 0, -2 * c), key)

    def bar(self, a, b, width, depth, key):
        a, b = Vector(a), Vector(b)
        forward = (b - a).normalized()
        right = forward.cross(Vector((0, 0, 1)))
        if right.length < 0.001:
            right = forward.cross(Vector((0, 1, 0)))
        right = right.normalized() * (width / 2)
        up = right.cross(forward).normalized() * (depth / 2)
        self.prism([b - right - up, b + right - up, b + right + up, b - right + up], a - b, key)

    def object(self, name, worn):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        mesh.validate(verbose=True)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        index = {}
        for key in dict.fromkeys(self.keys):
            index[key] = len(obj.data.materials)
            obj.data.materials.append(material(f"{name}_{key}", PALETTE[key][int(worn)]))
        for polygon, key in zip(mesh.polygons, self.keys, strict=True):
            polygon.material_index = index[key]
        return obj


def walls(m, broken):
    m.box((0, 0, 0.07), (2.74, 1.98, 0.14), "stone")
    # Thin shell is deliberate: the damaged roof has a real opening, not a painted hole.
    for x in (-1.30, 1.30):
        m.box((x, 0, 0.78), (0.10, 1.92, 1.28), "plaster")
        m.prism([(x, -0.97, 1.42), (x, 0.97, 1.42), (x, 0, 1.93)],
                (-0.05 if x > 0 else 0.05, 0, 0), "plaster")
    m.box((0, 0.94, 0.78), (2.60, 0.10, 1.28), "plaster")
    # Façade: genuine side panes and doorway void, backed by simple dark recesses.
    for left, right, low, high in (
        (-1.35, -1.11, .14, 1.42), (-.65, -.37, .14, 1.42),
        (.37, .65, .14, 1.42), (1.11, 1.35, .14, 1.42),
        (-1.11, -.65, .14, .70), (.65, 1.11, .14, .70),
        (-1.11, -.65, 1.12, 1.42), (.65, 1.11, 1.12, 1.42),
        (-.37, .37, 1.16, 1.42),
    ):
        m.box(((left + right) / 2, -.94, (low + high) / 2),
              (right - left, .10, high - low), "plaster")
    m.box((0, -.93, .65), (.74, .06, 1.02), "shadow")
    for x in (-1.30, -.39, .39, 1.30):
        m.box((x, -1.00, .78), (.075, .075, 1.28), "wood")
    m.box((0, -1.003, 1.16), (.86, .078, .075), "wood")
    m.box((0, -1.004, 1.394), (2.76, .10, .085), "wood")
    m.box((0, -1.10, .072), (2.84, .36, .144), "stone")
    for x in (-.88, .88):
        m.box((x, -.936, .91), (.44, .06, .42), "shadow")
        for side in (-1, 1):
            m.box((x + side * .226, -1.003, .91), (.055, .065, .47), "wood_light")
            m.box((x, -1.006, .91 + side * .23), (.50, .066, .05), "wood_light")
        if not broken or x < 0:
            for shift in (-.12, 0, .12):
                m.box((x + shift, -.988, .91), (.029, .045, .42), "wood_light")
        else:
            m.bar((x - .18, -1.015, .78), (x + .12, -1.015, 1.04), .04, .037, "wood")
    for i in range(6 if not broken else 3):
        x = -.29 + i * .116
        m.box((x, -.982, .648 if not broken else .53),
              (.110, .05, .97 if not broken else .73 + i * .07), "wood_light" if i % 2 else "wood")
    if not broken:
        for x in (-.065, .065):
            m.box((x, -1.014, .64), (.031, .029, .13), "roof_dark")
    else:
        # Exposed masonry, skewed plank and broken terracotta/stone footprint.
        for x, z, w, h in ((-.24, 1.31, .36, .12), (1.21, .49, .20, .25), (-1.21, .36, .16, .13)):
            m.prism([(x - w / 2, -.994, z), (x + w / 2, -.994, z + .04),
                     (x + w * .23, -.994, z - h * .70), (x - w * .33, -.994, z - h)],
                    (0, .012, 0), "masonry")
        m.bar((.09, -.994, .36), (.34, -1.173, 1.00), .095, .045, "wood")
        for x, y, w, d, h, yaw, key in (
            (.98, -1.115, .28, .20, .10, .50, "roof"),
            (1.23, -1.12, .19, .17, .095, -.43, "stone"),
            (1.36, -1.0, .19, .15, .135, .33, "masonry"),
            (-1.16, -1.12, .25, .16, .102, -.26, "roof_dark"),
            (.76, -1.09, .12, .11, .073, .76, "stone"),
        ):
            m.box((x, y, .144 + h / 2), (w, d, h), key, yaw)


def roofing(m, broken):
    # Seven columns and four visible courses produce terracotta rhythm at map scale.
    # Both states restore to the same ridge/eave envelope; only front modules break.
    eave, ridge, length = 1.47, 2.015, 1.237
    x0, dx, rows = -1.58, 3.16 / 7, 4

    def z_at(t):
        return eave + (ridge - eave) * t

    for side in (-1, 1):
        for col in range(7):
            for row in range(rows):
                missing = broken and side == -1 and ((
                    col in (2, 3) and row in (1, 2)
                ) or (col == 4 and row == 2) or (col == 6 and row in (0, 1)))
                if missing:
                    continue
                a, b = row / rows, (row + 1) / rows
                x1 = x0 + col * dx
                y1, y2 = side * length * (1 - a), side * length * (1 - b)
                key = ("roof", "roof_alt", "roof", "roof_high")[(2 * col + row + int(side > 0)) % 4]
                m.prism([(x1, y1, z_at(a) + .02), (x1 + dx - .014, y1, z_at(a) + .02),
                         (x1 + dx - .014, y2, z_at(b)), (x1, y2, z_at(b))],
                        (0, 0, -.085), key)
        for col in range(8):
            if broken and side == -1 and col in (3, 4, 7):
                continue
            x = min(1.564, x0 + col * dx + .02)
            m.bar((x, side * length, eave + .015), (x, 0, ridge + .01), .042, .039, "roof_dark")
        if broken and side == -1:
            m.bar((-1.56, -length, 1.427), (1.07, -length, 1.427), .085, .092, "wood")
            # Exposed rafters cross the cavity; the space between them is open.
            for x in (-.21, .26):
                m.bar((x, -length * .80, z_at(.20) - .095),
                      (x, -length * .19, z_at(.81) - .095), .048, .075, "wood")
        else:
            m.bar((-1.59, side * length, 1.427), (1.59, side * length, 1.427), .085, .092, "roof_dark")
    for i in range(9):
        start = -1.59 + i * (3.18 / 9)
        end = start + 3.18 / 9 - .012
        height = 2.064 if not (broken and i == 5) else 2.025
        m.bar((start, 0, height), (end, 0, height), .115, .085,
              "roof_dark" if i % 3 == 0 else "roof_alt")


def build(output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    output.mkdir(parents=True, exist_ok=True)
    for broken, state, label in ((True, "ruined", "TruocSua"), (False, "repaired", "SauSua")):
        model = Model()
        walls(model, broken)
        roofing(model, broken)
        obj = model.object("NhaChinh_" + label, broken)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        destination = output / f"house_{state}.glb"
        result = bpy.ops.export_scene.gltf(
            filepath=str(destination), export_format="GLB", use_selection=True,
            export_yup=True, export_cameras=False, export_lights=False,
        )
        if "FINISHED" not in result or not destination.is_file():
            raise RuntimeError(f"GLB export failed: {destination}")
        bpy.data.objects.remove(obj, do_unlink=True)
        print(f"VAC_HOUSE_EXPORT {destination}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    build(args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix="vac-estate-house-")))
