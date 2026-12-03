"""Build the fictional VAC garden hoe graphic for an isolated art preview.

blender --background --python-exit-code 1 --python build_garden_hoe.py -- OUTPUT.glb
Coordinates are stylized game-art proportions, not a functional tool design.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "WarmWood": "A66E44",
    "WoodShade": "865638",
    "WoodCap": "BA8553",
    "CanvasBand": "AD9067",
    "SlateFace": "879A99",
    "SlateRim": "687C7F",
}


class Geometry:
    def __init__(self):
        self.points, self.faces, self.materials = [], [], []

    def add(self, points, faces, swatches):
        start = len(self.points)
        self.points.extend(Vector(point) for point in points)
        self.faces.extend(tuple(start + i for i in face) for face in faces)
        self.materials.extend([swatches] * len(faces) if isinstance(swatches, str) else swatches)

    def profile(self, rows, sides=12):
        vertices, faces, keys = [], [tuple(reversed(range(sides)))], [rows[0][-1]]
        for i, (origin, radius, _) in enumerate(rows):
            a = Vector(rows[max(0, i-1)][0])
            b = Vector(rows[min(len(rows)-1, i+1)][0])
            tangent = (b-a).normalized()
            u = Vector((0, 0, 1)).cross(tangent).normalized()
            v = tangent.cross(u)
            for k in range(sides):
                angle = k*math.tau/sides
                vertices.append(Vector(origin) + radius*(u*math.cos(angle)+v*math.sin(angle)*.85))
        for i, (_, _, key) in enumerate(rows[:-1]):
            for k in range(sides):
                a, b = i*sides+k, i*sides+(k+1)%sides
                faces.append((a,b,b+sides,a+sides))
                keys.append("WoodShade" if key=="WarmWood" and (k in (3, 9) or (k==10 and i in (2, 5))) else key)
        faces.append(tuple(range(len(vertices)-sides, len(vertices))))
        keys.append(rows[-1][-1])
        self.add(vertices, faces, keys)

    def slate_panel(self):
        # The silhouette is a softened tile/paddle; top and bottom edges are visibly dull.
        outline = [
            (-.216,.041),(-.201,.013),(-.174,.000),(.169,.010),(.198,.023),(.213,.045),
            (.191,.207),(.172,.235),(.147,.244),(-.155,.231),(-.179,.221),(-.191,.196),
        ]
        n = len(outline)
        vertices = []
        layers = ((.88,-.033), (1.,-.025), (1.,.029), (.89,.049))
        for scale, depth in layers:
            for x,y in outline:
                ax, ay = x*scale, .12+(y-.12)*scale
                vertices.append((ax, ay, depth + .23*(.12-ay) + .08*ax))
        faces = [tuple(reversed(range(n)))]
        keys = ["SlateRim"]
        for i in range(len(layers)-1):
            for k in range(n):
                a,b = i*n+k,i*n+(k+1)%n
                faces.append((a,b,b+n,a+n))
                keys.append("SlateFace" if i==2 and k in (1,2,3,4,8,9) else "SlateRim")
        faces.append(tuple(range(len(vertices)-n,len(vertices))))
        keys.append("SlateFace")
        self.add(vertices, faces, keys)

    def object(self):
        low = [min(point[i] for point in self.points) for i in range(3)]
        high = [max(point[i] for point in self.points) for i in range(3)]
        cx, cz = (low[0]+high[0])/2, (low[2]+high[2])/2
        # Convert the illustrative +Y-up/+Z-front guide into Blender coordinates.
        verts = [(p.x-cx, -(p.z-cz), p.y-low[1]) for p in self.points]
        mesh = bpy.data.meshes.new("GardenHoe")
        mesh.from_pydata(verts, [], self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid garden hoe mesh")
        mesh.update()
        obj = bpy.data.objects.new("GardenHoe", mesh)
        bpy.context.collection.objects.link(obj)
        slots = {}
        for key in dict.fromkeys(self.materials):
            code = PALETTE[key]
            srgb = [int(code[i:i+2],16)/255 for i in (0,2,4)]
            rgb = [c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in srgb]
            mat = bpy.data.materials.new(key)
            mat.diffuse_color = (*rgb,1)
            mat.use_nodes = True
            shader = mat.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = .90
            slots[key] = len(mesh.materials)
            mesh.materials.append(mat)
        for face,key in zip(mesh.polygons,self.materials,strict=True):
            face.material_index = slots[key]
        return obj


def make():
    model = Geometry()
    model.slate_panel()
    model.profile((
        ((-.018,.138,-.010),.050,"SlateRim"),
        ((-.011,.191,-.038),.060,"SlateRim"),
        ((.011,.244,-.068),.055,"SlateRim"),
        ((.036,.292,-.083),.048,"CanvasBand"),
        ((.054,.341,-.102),.047,"CanvasBand"),
        ((.065,.372,-.113),.039,"WarmWood"),
        ((.101,.472,-.146),.034,"WarmWood"),
        ((.158,.621,-.190),.031,"WarmWood"),
        ((.220,.784,-.225),.033,"WarmWood"),
        ((.277,.937,-.253),.036,"WarmWood"),
        ((.311,1.035,-.271),.041,"WarmWood"),
        ((.320,1.061,-.275),.041,"WoodCap"),
        ((.328,1.075,-.279),.034,"WoodCap"),
        ((.332,1.081,-.281),.024,"WoodCap"),
    ))
    return model.object()


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args) != 1 or Path(args[0]).suffix.lower() != ".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target = Path(args[0]).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB",
                                      use_selection=True, export_yup=True,
                                      export_cameras=False, export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Garden hoe GLB export failed: {target}")
    print(f"VAC_GARDEN_HOE_EXPORT {target}", flush=True)


if __name__ == "__main__":
    main()
