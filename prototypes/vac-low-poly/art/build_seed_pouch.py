"""Build a closed, tied cloth seed pouch for VAC P2 (Blender 4.3.2).

blender --background --python-exit-code 1 --python build_seed_pouch.py -- OUTPUT.glb
The knot faces Blender -Y, which exports to Godot +Z.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "Cloth": "B0925D",
    "ClothFold": "A18556",
    "ClothEdge": "C3A673",
    "Hemp": "D2AD70",
    "HempShade": "AB844A",
}


class Geometry:
    def __init__(self):
        self.points = []
        self.faces = []
        self.keys = []

    def add(self, points, faces, slots):
        start = len(self.points)
        self.points.extend(Vector(point) for point in points)
        self.faces.extend(tuple(start + i for i in face) for face in faces)
        self.keys.extend([slots] * len(faces) if isinstance(slots, str) else slots)

    def tube(self, spine, radius, material, *, side_count=6):
        """Stopped-end faceted cord; orient each ring to the spine tangent."""
        points, faces = [], []
        for index, centre in enumerate(spine):
            tangent = (Vector(spine[min(index+1, len(spine)-1)])
                       - Vector(spine[max(index-1, 0)])).normalized()
            guide = Vector((0, 1, 0)) if abs(tangent.y) < .91 else Vector((1, 0, 0))
            u = tangent.cross(guide).normalized()
            v = tangent.cross(u)
            for side in range(side_count):
                a = side * math.tau / side_count
                points.append(Vector(centre) + radius*(u*math.cos(a) + v*math.sin(a)))
        faces.append(tuple(reversed(range(side_count))))
        for row in range(len(spine)-1):
            base = row * side_count
            for side in range(side_count):
                nxt = (side+1) % side_count
                faces.append((base+side, base+nxt, base+side_count+nxt, base+side_count+side))
        faces.append(tuple(range(len(points)-side_count, len(points))))
        self.add(points, faces, material)

    def cloth(self):
        # Broad irregular base, weighted lower volume, gathered neck, short folded cuff.
        # (height, X radius, Y radius, X offset, Y offset, pleat intensity)
        rows = [
            (.000,.105,.082,.0,.0,.018),
            (.021,.150,.113,.006,.002,.026),
            (.059,.184,.137,.009,.005,.039),
            (.134,.194,.151,.006,.007,.048),
            (.220,.171,.140,-.004,.004,.067),
            (.303,.130,.111,-.009,.001,.090),
            (.359,.077,.066,-.004,-.002,.111),
            (.388,.068,.057,-.001,-.003,.081),
            (.410,.069,.057,.0,-.003,.104),
            (.447,.096,.079,.004,-.001,.141),
            (.471,.098,.077,.010,.004,.123),
            (.474,.067,.055,.012,.004,.171),
        ]
        n = 16
        points, faces, slots = [], [tuple(reversed(range(n)))], ["ClothFold"]
        for row, (z, rx, ry, dx, dy, f) in enumerate(rows):
            for i in range(n):
                a = i * math.tau / n
                kink = (1 + .035*math.sin(3*a+.4) + .034*math.cos(5*a+.3)
                        + f*math.cos(8*a) + f*.38*math.sin(4*a+.32))
                drape = 0 if row == 0 else min(.008, .17*z) * math.cos(3*a+.6)
                if row >= 9:
                    drape += .012*math.sin(3*a-.65) + .007*math.cos(8*a)
                points.append((dx+rx*kink*math.cos(a), dy+ry*kink*math.sin(a), z+drape))
        for row in range(len(rows)-1):
            for k in range(n):
                a, b = row*n+k, row*n+(k+1)%n
                faces.append((a,b,b+n,a+n))
                if row >= 10:
                    slots.append("ClothEdge" if k%4 in (0,1) else "Cloth")
                elif (k in (1,2,8,13) and row not in (7,8)) or (row>=5 and k%4==1):
                    slots.append("ClothFold")
                elif k in (4,5,10) and row<7:
                    slots.append("ClothEdge")
                else:
                    slots.append("Cloth")
        # Crown apices meet beneath a fold; the gathered top has no opening.
        cap = len(points)
        points.append((.010,.003,.461))
        base = n*(len(rows)-1)
        for k in range(n):
            faces.append((base+k,base+(k+1)%n,cap))
            slots.append("ClothFold" if k%3 == 0 else "Cloth")
        self.add(points, faces, slots)

    def tie(self):
        for z, phase, material in ((.385,.08,"HempShade"),(.404,.24,"Hemp")):
            wrap = []
            for i in range(18):
                a = -math.pi/2 + phase + (math.tau-.04)*i/17
                metric = 1 + .040*math.cos(4*a+.18)
                wrap.append((.071*metric*math.cos(a),-.003+.061*metric*math.sin(a),
                             z + .008*math.sin(a-.38) + .005*i/17))
            self.tube(wrap,.010,material)

        # Offset wrapped front knot, little bight and two separate curling ends.
        self.tube([(.014,-.058,.398),(.045,-.077,.412),(.073,-.080,.397),
                   (.060,-.092,.381),(.035,-.094,.389),(.033,-.074,.405)],
                  .013,"HempShade",side_count=7)
        self.tube([(.021,-.067,.386),(.035,-.094,.382),(.055,-.099,.403),
                   (.045,-.087,.417),(.031,-.080,.409)],
                  .012,"Hemp",side_count=7)
        self.tube([(.048,-.086,.403),(.071,-.106,.419),(.100,-.094,.426),
                   (.113,-.081,.414),(.098,-.081,.394),(.076,-.091,.389),
                   (.055,-.098,.398)],.009,"Hemp")
        self.tube([(.059,-.087,.395),(.086,-.107,.376),(.109,-.114,.348),
                   (.128,-.114,.323),(.147,-.119,.313)],.009,"Hemp")
        self.tube([(.039,-.090,.392),(.027,-.111,.367),(.014,-.123,.343),
                   (-.013,-.127,.331)],.008,"HempShade")

    def mesh(self):
        mins = [min(point[i] for point in self.points) for i in range(3)]
        maxs = [max(point[i] for point in self.points) for i in range(3)]
        pivot = Vector(((mins[0]+maxs[0])/2,(mins[1]+maxs[1])/2,mins[2]))
        mesh = bpy.data.meshes.new("SeedPouch")
        mesh.from_pydata([point-pivot for point in self.points],[],self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid seed pouch geometry")
        mesh.update()
        obj = bpy.data.objects.new("SeedPouch", mesh)
        bpy.context.collection.objects.link(obj)
        slots = {}
        for key in dict.fromkeys(self.keys):
            code = PALETTE[key]
            srgb = [int(code[i:i+2],16)/255 for i in (0,2,4)]
            rgb = [c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in srgb]
            m = bpy.data.materials.new(key)
            m.diffuse_color = (*rgb,1)
            m.use_nodes = True
            shader = m.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value = m.diffuse_color
            shader.inputs["Roughness"].default_value = .91
            slots[key] = len(mesh.materials)
            mesh.materials.append(m)
        for polygon, key in zip(mesh.polygons,self.keys,strict=True):
            polygon.material_index = slots[key]
        return obj


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args) != 1 or Path(args[0]).suffix.lower() != ".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target = Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pouch = Geometry()
    pouch.cloth()
    pouch.tie()
    obj = pouch.mesh()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",
                                      use_selection=True,export_yup=True,
                                      export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Seed pouch GLB export failed: {target}")
    print(f"VAC_SEED_POUCH_EXPORT {target}",flush=True)


if __name__ == "__main__":
    main()
