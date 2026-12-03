"""Deterministic VAC P2 well models; Blender -Y front becomes Godot +Z.
blender --background --python-exit-code 1 --python build_estate_well.py -- OUTPUT_DIR
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


COLORS = {
    "DaNen": ("776855", "9B8467"), "Da": ("887866", "AE9578"),
    "DaNhat": ("9C8871", "C0AA8A"), "DaSam": ("655A4E", "846E56"),
    "Go": ("635446", "805236"), "GoPhoi": ("856F50", "AA7547"),
    "DatKho": ("514338", "514338"), "DayThung": ("BD985F", "BD985F"),
    "Nuoc": ("54847A", "54847A"), "NuocLay": ("668F7E", "668F7E"),
}


def matte(key, repaired):
    code = COLORS[key][int(repaired)]
    rgb = [int(code[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [c / 12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in rgb]
    mat = bpy.data.materials.new(("Moi_" if repaired else "Cu_") + key)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .73 if key.startswith("Nuoc") else .88
    return mat


class Geometry:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.keys = []

    def prism(self, top, delta, key):
        n = len(top)
        top = [Vector(point) for point in top]
        delta = Vector(delta)
        if (top[1]-top[0]).cross(top[2]-top[0]).dot(delta) > 0:
            top.reverse()
        offset = len(self.verts)
        self.verts.extend(top + [p+delta for p in top])
        faces = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]
        faces += [(i, i+n, n+(i+1)%n, (i+1)%n) for i in range(n)]
        self.faces.extend(tuple(offset+i for i in face) for face in faces)
        self.keys.extend([key] * len(faces))

    def member(self, start, end, width, thickness, key, round_sides=0):
        a, b = Vector(start), Vector(end)
        n = (b-a).normalized()
        u = n.cross(Vector((1, 0, 0) if abs(n.x)<.9 else (0, 1, 0))).normalized()
        v = n.cross(u)
        xy = [(-1,-1), (1,-1), (1,1), (-1,1)]
        if round_sides:
            xy = [(math.cos(i*math.tau/round_sides), math.sin(i*math.tau/round_sides))
                  for i in range(round_sides)]
        self.prism([b+u*x*width/2+v*y*thickness/2 for x,y in xy], a-b, key)

    def disc(self, z, radius, depth, key, n=12):
        self.member((0, 0, z-depth), (0, 0, z), 2*radius, 2*radius, key, n)

    def wedge(self, outer, inner, start, end, zl, zr, depth, key):
        self.prism([(r*math.cos(a), r*math.sin(a), z)
                    for r,a,z in [(outer,start,zl), (outer,end,zr), (inner,end,zr), (inner,start,zl)]],
                   (0,0,-depth), key)

    def block(self, x, y, z, w, d, h, tilt, key):
        c,s = math.cos(tilt), math.sin(tilt)
        self.prism([(x+u*c-v*s, y+u*s+v*c, z+h)
                    for u,v in [(-w/2,-d/2), (w/2,-d/2), (w/2,d/2), (-w/2,d/2)]],
                   (0,0,-h), key)

    def make_object(self, name, repaired):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid well geometry")
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        materials = {}
        for key in dict.fromkeys(self.keys):
            materials[key] = len(mesh.materials)
            mesh.materials.append(matte(key, repaired))
        for face, key in zip(mesh.polygons, self.keys, strict=True):
            face.material_index = materials[key]
        return obj


def stonework(m, repaired):
    # Shared plinth keeps ground contact and outer footprint identical.
    m.disc(.072, .79, .072, "DaNen")
    m.disc(.079, .645, .007, "DaSam")
    if repaired:
        # Opaque, muted and non-emissive; four shallow ripples are geometry.
        m.disc(.438, .475, .023, "Nuoc", 16)
        for a,b in ((.20,1.4), (2.05,2.76), (3.18,4.15), (4.60,5.65)):
            m.wedge(.38,.362,a,b,.440,.440,.0016,"NuocLay")
    else:
        m.disc(.13, .48, .051, "DatKho")
    step = math.tau / 12
    for row in range(4):
        for i in range(12):
            # Front (-Y) sectors actually missing, not merely tinted.
            if not repaired and ((row == 3 and i in (7,8,9,10))
                                 or (row == 2 and i in (8,9)) or (row == 1 and i == 9)):
                continue
            a = (i + .5*(row % 2) - .5) * step
            height = .232 + .132*row
            zl = zr = height
            chipped = not repaired and ((row == 3 and i in (6,11)) or (row == 2 and i in (7,10)))
            if chipped:
                zl,zr = (height-.04,height-.09) if i in (6,7) else (height-.09,height-.035)
            key = ("Da","DaNhat","Da","DaSam")[(i+row*3) % 4]
            m.wedge((.615,.600,.600,.653)[row], .436 if row<3 else .422,
                    a+.012, a+step-.012, zl,zr, .072 if chipped else .120, key)
    if not repaired:
        for fragment in ((.51,-.49,.072,.157,.182,.106,.37,"Da"),
                         (.32,-.60,.072,.164,.135,.081,-.33,"DaNhat"),
                         (.10,-.67,.072,.18,.11,.093,-.51,"Da"),
                         (-.25,-.62,.072,.131,.12,.11,.63,"DaSam"),
                         (-.46,-.48,.072,.094,.14,.074,.09,"DaNhat"),
                         (.14,-.24,.13,.18,.14,.101,.34,"DaSam")):
            m.block(*fragment)


def timber(m, repaired):
    y = .08
    if not repaired:
        m.member((-.62,y,.075), (-.57,y+.035,1.14), .145,.132,"Go")
        m.member((.62,y,.075), (.64,y,.74), .145,.132,"Go")
        m.member((-.59,y+.02,1.10), (-.21,y+.015,.99), .105,.113,"GoPhoi")
        m.member((.53,.00,.12), (.12,-.29,.52), .10,.09,"Go")
        m.member((-.56,y+.01,.86), (-.34,y+.014,1.03), .078,.061,"Go")
        return
    for x in (-.62,.62):
        m.member((x,y,.075), (x,y,1.52), .145,.132,"Go")
        m.member((x,y,1.245), (x*.65,y,1.51), .078,.068,"GoPhoi")
    m.member((-.715,y,1.47), (.715,y,1.47), .125,.128,"GoPhoi")
    m.member((-.695,y,1.19), (.71,y,1.19), .116,.116,"GoPhoi",8)
    m.member((-.146,y,1.19), (.146,y,1.19), .162,.162,"Go",8)
    for n in range(7):
        x = -.08+n*.026
        m.member((x,y,1.19), (x+.022,y,1.19), .174,.174,"DayThung",8)
    m.member((.02,y-.071,1.23), (.02,y-.071,.69), .028,.028,"DayThung",6)
    m.member((.699,y,1.19), (.699,y-.17,1.10), .062,.056,"Go")
    m.member((.697,y-.17,1.10), (.759,y-.17,1.10), .078,.078,"GoPhoi",8)


def main():
    if "--" not in sys.argv or len(sys.argv[sys.argv.index("--")+1:]) != 1:
        raise SystemExit("Usage after --: OUTPUT_DIR")
    output = Path(sys.argv[-1]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    for repaired, tag, name in ((False,"ruined","Gieng_TruocSua"), (True,"repaired","Gieng_SauSua")):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        m = Geometry()
        stonework(m, repaired)
        timber(m, repaired)
        obj = m.make_object(name, repaired)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        target = output / f"well_{tag}.glb"
        result = bpy.ops.export_scene.gltf(
            filepath=str(target), export_format="GLB", use_selection=True,
            export_yup=True, export_cameras=False, export_lights=False,
        )
        if "FINISHED" not in result or not target.is_file():
            raise RuntimeError(f"Well GLB export failed: {target}")
        print(f"VAC_WELL_EXPORT {target}", flush=True)


if __name__ == "__main__":
    main()
