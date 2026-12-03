"""Build a VAC P2 static Bình Tưới model, centred at ground level.

blender --background --python-exit-code 1 --python build_watering_can.py -- OUTPUT_DIR
The spout points towards Blender -Y, which exports to Godot +Z.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


COLORS = {
    "Enamel": ("7A8C73", .83),
    "WarmMetal": ("A88960", .88),
    "Handle": ("617761", .87),
    "Rose": ("B59463", .82),
}


class Geometry:
    def __init__(self):
        self.vertices, self.faces, self.slots = [], [], []

    def append(self, points, faces, key):
        start = len(self.vertices)
        self.vertices.extend(Vector(point) for point in points)
        self.faces.extend(tuple(start + i for i in face) for face in faces)
        self.slots.extend([key] * len(faces) if isinstance(key, str) else key)

    def lathe(self, profile, count=16):
        """Single continuous wall, including inner fill well and closed floor."""
        points = []
        for xradius, yradius, y, z, _ in profile:
            for i in range(count):
                a = i * math.tau / count
                wobble = 1.0 + .010 * math.cos(3 * a)
                points.append((xradius * math.cos(a) * wobble,
                               y + yradius * math.sin(a) * wobble, z))
        faces = [tuple(reversed(range(count)))]
        slots = ["WarmMetal"]
        for row, preset in enumerate(profile[:-1]):
            for i in range(count):
                next_i = (i + 1) % count
                start = row * count
                faces.append((start + i, start + next_i, start + next_i + count, start + i + count))
                slots.append(preset[-1])
        faces.append(tuple(range(len(points) - count, len(points))))
        slots.append("Enamel")
        self.append(points, faces, slots)

    def tube(self, rings, key, *, count=10, end_cap=True):
        """Sweep an oval section along a coplanar YZ path."""
        points = []
        for i, (center, rx, rlocal) in enumerate(rings):
            before, after = rings[max(0, i - 1)][0], rings[min(len(rings) - 1, i + 1)][0]
            tangent = (Vector(after) - Vector(before)).normalized()
            x = Vector((1, 0, 0))
            v = tangent.cross(x).normalized()
            for k in range(count):
                angle = k * math.tau / count
                points.append(Vector(center) + x * (rx * math.cos(angle)) + v * (rlocal * math.sin(angle)))
        faces = [tuple(reversed(range(count)))]
        for j in range(len(rings) - 1):
            for i in range(count):
                b, next_i = j * count, (i + 1) % count
                faces.append((b + i, b + next_i, b + next_i + count, b + i + count))
        if end_cap:
            faces.append(tuple(range(len(points) - count, len(points))))
        self.append(points, faces, key)

    def strainer_face(self, at, direction):
        # Six open slots plus a central opening in a shallow 3D brass strainer.
        # The tapers of the rose behind them create the completely static recess.
        n, count = Vector(direction).normalized(), 24
        u = Vector((1, 0, 0))
        v = n.cross(u).normalized()
        radii = (.010, .030, .048, .075)
        points = []
        for distance in (0.0, -.007):
            for radius in radii:
                for k in range(count):
                    a = k * math.tau / count
                    points.append(Vector(at) + n * distance + radius * (u * math.cos(a) + v * math.sin(a)))
        side = len(radii) * count
        faces = []
        edges = {}
        for ring in range(len(radii) - 1):
            for i in range(count):
                if ring == 1 and i % 4 in (1, 2):
                    continue
                a, b = ring * count + i, ring * count + (i + 1) % count
                inds = (a, a + count, b + count, b)
                faces.extend((inds, tuple(x + side for x in reversed(inds))))
                for current, next_i in zip(inds, inds[1:] + inds[:1]):
                    key = tuple(sorted((current, next_i)))
                    edges[key] = None if key in edges else (current, next_i)
        for edge in edges.values():
            if edge:
                a, b = edge
                faces.append((a, b, b + side, a + side)[::-1])
        self.append(points, faces, "Rose")

    def object(self):
        axis = [min(v[i] for v in self.vertices) for i in range(3)]
        high = [max(v[i] for v in self.vertices) for i in range(3)]
        pivot = Vector(((axis[0] + high[0]) / 2, (axis[1] + high[1]) / 2, axis[2]))
        mesh = bpy.data.meshes.new("BinhTuoi")
        mesh.from_pydata([p - pivot for p in self.vertices], [], self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid watering can geometry")
        mesh.update()
        obj = bpy.data.objects.new("BinhTuoi", mesh)
        bpy.context.collection.objects.link(obj)
        slots = {}
        for key in dict.fromkeys(self.slots):
            code, roughness = COLORS[key]
            srgb = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            rgb = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb]
            mat = bpy.data.materials.new(key)
            mat.diffuse_color = (*rgb, 1)
            mat.use_nodes = True
            shader = mat.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = roughness
            slots[key] = len(mesh.materials)
            mesh.materials.append(mat)
        for face, key in zip(mesh.polygons, self.slots, strict=True):
            face.material_index = slots[key]
        return obj


def model():
    g = Geometry()
    # Width and depth are slightly different; the rim opens downward into a dry
    # concavity with true inner surfaces. No disc caps the top of the mouth.
    g.lathe([
        (.156,.186,0,.0,"WarmMetal"), (.176,.200,0,.012,"WarmMetal"),
        (.186,.207,0,.034,"Enamel"), (.187,.207,0,.073,"Enamel"),
        (.180,.199,0,.272,"Enamel"), (.172,.189,0,.333,"Enamel"),
        (.148,.166,0,.371,"Enamel"), (.114,.124,-.010,.384,"WarmMetal"),
        (.109,.116,-.014,.410,"WarmMetal"), (.092,.098,-.014,.411,"WarmMetal"),
        (.083,.088,-.014,.398,"Enamel"), (.080,.086,-.014,.315,"Enamel"),
        (.074,.078,-.010,.248,"Enamel"), (.057,.065,-.006,.178,"Enamel"),
    ])

    # A welded loop shape with a genuinely open centre; rear-cast shadow does
    # not supply the aperture. Its attachment points overlap the two body seams.
    g.tube([
        ((0,.173,.323),.034,.018), ((0,.242,.344),.032,.019),
        ((0,.310,.338),.031,.018), ((0,.354,.291),.030,.018),
        ((0,.369,.212),.031,.019), ((0,.347,.130),.032,.018),
        ((0,.293,.100),.034,.017), ((0,.205,.098),.036,.018),
        ((0,.185,.108),.036,.017),
    ],"Handle",count=8)

    g.tube([
        ((0,-.146,.122),.073,.070), ((0,-.198,.138),.064,.063),
        ((0,-.263,.177),.049,.046), ((0,-.362,.245),.037,.034),
        ((0,-.449,.301),.028,.027), ((0,-.504,.324),.024,.024),
        ((0,-.554,.344),.023,.023),
    ],"Enamel",count=12)
    g.tube([
        ((0,-.163,.125),.077,.074), ((0,-.194,.136),.077,.073),
        ((0,-.209,.146),.067,.066),
    ],"WarmMetal",count=12)

    direction = Vector((0,-.947,.321)).normalized()
    tail = Vector((0,-.543,.34))
    face = tail + direction * .047
    profile = [(0.0,.024), (.014,.034), (.029,.062), (.041,.075), (.047,.075)]
    g.tube([(tail + direction * d,r,r) for d,r in profile],
           "Rose",count=24,end_cap=False)
    g.strainer_face(face,direction)
    return g.object()


def main():
    if "--" not in sys.argv or len(sys.argv[sys.argv.index("--") + 1:]) != 1:
        raise SystemExit("Usage after --: OUTPUT_DIR")
    target = Path(sys.argv[-1]).resolve()
    target.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = model()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    output = target / "watering_can.glb"
    result = bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB",
                                      use_selection=True, export_yup=True,
                                      export_cameras=False, export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Watering can GLB export failed: {output}")
    print(f"VAC_WATERING_CAN_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
