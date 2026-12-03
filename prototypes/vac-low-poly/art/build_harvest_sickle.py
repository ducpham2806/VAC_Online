"""Build a fictional static VAC harvest icon prop, not a functional tool.

blender --background --python-exit-code 1 --python build_harvest_sickle.py -- OUTPUT.glb
The authored points are illustrative game units only. Broad face +Z in Godot.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "Timber": "9B6840",
    "TimberEnd": "76513A",
    "Binding": "AE8A55",
    "SlateFace": "819495",
    "SlateSoftEdge": "9CAA9F",
    "SlateSide": "637B7D",
}


class Geometry:
    def __init__(self):
        self.points, self.faces, self.keys = [], [], []

    def add(self, points, faces, slots):
        start = len(self.points)
        self.points.extend(Vector(p) for p in points)
        self.faces.extend(tuple(start + i for i in face) for face in faces)
        self.keys.extend([slots] * len(faces) if isinstance(slots, str) else slots)

    def circular_grip(self):
        # (Vertical placement, horizontal centre, volume, surface above ring).
        rows = (
            (.000,.022,.045,"TimberEnd"), (.012,.020,.060,"TimberEnd"),
            (.037,.017,.067,"Timber"), (.082,.013,.063,"Timber"),
            (.210,.019,.056,"Timber"), (.329,.031,.056,"Timber"),
            (.408,.043,.060,"TimberEnd"), (.419,.045,.067,"Binding"),
            (.466,.047,.064,"Binding"), (.480,.049,.057,"TimberEnd"),
            (.489,.050,.045,"TimberEnd"),
        )
        n = 12
        points, faces, keys = [], [tuple(reversed(range(n)))], ["TimberEnd"]
        for height, centre, size, _ in rows:
            for i in range(n):
                angle = math.tau * i / n
                points.append((centre + math.cos(angle)*size, height, -math.sin(angle)*size*.87))
        for row, (_,_,_,key) in enumerate(rows[:-1]):
            for i in range(n):
                a,b = row*n+i,row*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
                keys.append("TimberEnd" if key=="Timber" and i in (3,8) else key)
        faces.append(tuple(range(len(points)-n,len(points))))
        keys.append("TimberEnd")
        self.add(points, faces, keys)

    def graphic_crescent(self):
        # Stylized three-quarter arc. Width and depth stay substantial throughout
        # the end curl, then round off as a squishy visual cap, never a point.
        controls = [
            (.050,.443,.054), (.016,.538,.073), (-.060,.633,.082),
            (-.091,.743,.087), (-.061,.842,.083), (.019,.919,.073),
            (.140,.952,.066), (.260,.937,.061), (.358,.876,.054),
            (.412,.796,.050), (.416,.717,.048), (.386,.667,.045),
            (.360,.649,.031), (.346,.644,.013),
        ]
        c = [Vector(value) for value in controls]
        rings = []
        for i in range(len(c)-1):
            a,b,d,e = c[max(i-1,0)],c[i],c[i+1],c[min(i+2,len(c)-1)]
            for step in range(2):
                t = step/2
                rings.append(.5*((2*b)+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t*t*t))
        rings.append(c[-1])
        pairs = [(.79,1),(-.79,1),(-1,.56),(-1,-.56),
                 (-.79,-1),(.79,-1),(1,-.56),(1,.56)]
        points, faces, keys = [], [tuple(reversed(range(8)))], ["SlateSide"]
        for i, (x,y,half_width) in enumerate(rings):
            a,b = rings[max(i-1,0)],rings[min(i+1,len(rings)-1)]
            tangent = Vector((b.x-a.x,b.y-a.y)).normalized()
            normal = Vector((tangent.y,-tangent.x))
            thickness = .027 if i < len(rings)-2 else (.022 if i==len(rings)-2 else .016)
            for width, depth in pairs:
                points.append((x + normal.x*width*half_width,
                               y + normal.y*width*half_width, depth*thickness))
        for i in range(len(rings)-1):
            for k in range(8):
                x,y = i*8+k,i*8+(k+1)%8
                faces.append((x,y,y+8,x+8))
                keys.append("SlateFace" if k in (0,4) else
                            ("SlateSide" if k in (2,6) else "SlateSoftEdge"))
        faces.append(tuple(range(len(points)-8,len(points))))
        keys.append("SlateSoftEdge")
        self.add(points,[tuple(reversed(face)) for face in faces],keys)

    def object(self):
        mins = [min(p[i] for p in self.points) for i in range(3)]
        maxs = [max(p[i] for p in self.points) for i in range(3)]
        mid_x, mid_z = (mins[0]+maxs[0])/2,(mins[2]+maxs[2])/2
        # Map authored view coordinates to Blender's positive vertical Z.
        vertices = [(p.x-mid_x,-(p.z-mid_z),p.y-mins[1]) for p in self.points]
        mesh = bpy.data.meshes.new("HarvestSickle")
        mesh.from_pydata(vertices,[],self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid harvest prop mesh")
        mesh.update()
        obj = bpy.data.objects.new("HarvestSickle",mesh)
        bpy.context.collection.objects.link(obj)
        mapping = {}
        for key in dict.fromkeys(self.keys):
            code = PALETTE[key]
            srgb = [int(code[s:s+2],16)/255 for s in (0,2,4)]
            rgb = [c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in srgb]
            mat = bpy.data.materials.new(key)
            mat.diffuse_color = (*rgb,1)
            mat.use_nodes = True
            shader = mat.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = .90
            mapping[key] = len(mesh.materials)
            mesh.materials.append(mat)
        for polygon,key in zip(mesh.polygons,self.keys,strict=True):
            polygon.material_index = mapping[key]
        return obj


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target = Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    geom = Geometry()
    geom.circular_grip()
    geom.graphic_crescent()
    obj = geom.object()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",
                                      use_selection=True,export_yup=True,
                                      export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Harvest prop GLB export failed: {target}")
    print(f"VAC_HARVEST_PROP_EXPORT {target}",flush=True)


if __name__ == "__main__":
    main()
