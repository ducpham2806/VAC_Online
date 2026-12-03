"""Build a static VAC P2 honey-bamboo fence scenery candidate.

blender --background --python-exit-code 1 --python build_bamboo_fence.py -- OUTPUT.glb
The long axis is X, Godot +Z is the tied front, and Y=0 is the ground.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "BambooPost": "B48150",
    "BambooHoney": "C29158",
    "BambooRail": "BE8A53",
    "BambooNode": "9D6F45",
    "PaleEnd": "D5AD72",
    "Recess": "806247",
    "RopeTie": "9A805B",
}


class Mesh:
    def __init__(self):
        self.verts, self.faces, self.keys = [], [], []

    def tube(self, rings, sides):
        """rings are world-space closed cross sections with the same winding."""
        offset = len(self.verts)
        self.verts.extend(p for points, _ in rings for p in points)
        self.faces.append(tuple(offset+i for i in reversed(range(sides))))
        self.keys.append(rings[0][-1])
        for row, (_, key) in enumerate(rings[:-1]):
            for k in range(sides):
                a, b = offset+row*sides+k, offset+row*sides+(k+1)%sides
                self.faces.append((a,b,b+sides,a+sides))
                self.keys.append(key)
        self.faces.append(tuple(offset+sides*(len(rings)-1)+i for i in range(sides)))
        self.keys.append(rings[-1][-1])

    def post(self, index):
        x = (index-2.5)*.65
        h = (.662,.690,.669,.701,.678,.687)[index]
        sway = (-.011,.014,.004,-.012,.010,.009)[index]
        material = "BambooHoney" if index in (1,3,4) else "BambooPost"
        node = h*(.47+(.026*(index%3)))
        # A honey-coloured lip and its little recessed inner cap show a cut stalk.
        profile = [
            (.000,.059,material),(.027,.060,material),
            (node-.013,.055,"BambooNode"),(node,.061,"BambooNode"),
            (node+.016,.055,material),(h-.022,.051,material),
            (h,.051,"PaleEnd"),(h,.031,"Recess"),(h-.019,.026,"Recess"),
        ]
        rings = []
        for y,r,key in profile:
            rings.append(([
                (x+y/h*sway+r*math.cos(k*math.tau/8), y,
                 .007*math.sin(index*.8)-r*math.sin(k*math.tau/8)*.91)
                for k in range(8)
            ],key))
        self.tube(rings,8)

    def rail(self, index):
        y = (.311,.504)[index]
        z = .044 + index*.010
        material = "BambooRail" if not index else "BambooHoney"
        n1, n2 = ((-.98,.66),(-.67,.99))[index]
        profile = [
            (-1.679,.75,"PaleEnd"),(-1.66,1.,material),
            (n1-.017,1.,"BambooNode"),(n1,1.10,"BambooNode"),(n1+.018,1.,material),
            (n2-.017,.98,"BambooNode"),(n2,1.08,"BambooNode"),(n2+.016,.98,material),
            (1.66,.96,"PaleEnd"),(1.679,.74,"PaleEnd"),
        ]
        rings=[]
        for x,scale,key in profile:
            rise = .014*math.sin((x+.4)*1.12 + index*.65)
            rings.append(([
                (x,y+rise+.044*scale*math.cos(k*math.tau/8),
                 z+.046*scale*math.sin(k*math.tau/8))
                for k in range(8)
            ],key))
        self.tube(rings,8)

    def ties(self):
        for idx in range(6):
            x = (idx-2.5)*.65
            for row, base in enumerate((.311,.504)):
                y = base+.014*math.sin((x+.4)*1.12+row*.65)
                z = .044+row*.010
                # Braided cord reads on the outward face, with tucked edges.
                slant = .004*(idx%3)
                path = [(x-.027,y-.046,z+.020),(x-.016,y-.025,z+.048),
                        (x+.014+slant,y+.025,z+.053),(x+.027+slant,y+.046,z+.020)]
                rings=[]
                for k, centre in enumerate(path):
                    a,b = Vector(path[max(0,k-1)]),Vector(path[min(len(path)-1,k+1)])
                    t = (b-a).normalized()
                    u = t.cross(Vector((0,0,1))).normalized()
                    v = t.cross(u)
                    r = .0102 if k in (1,2) else .008
                    rings.append(([Vector(centre)+r*(u*math.cos(i*math.tau/4)+v*math.sin(i*math.tau/4))
                                   for i in range(4)],"RopeTie"))
                self.tube(rings,4)

    def object(self):
        mins = [min(p[i] for p in self.verts) for i in range(3)]
        maxs = [max(p[i] for p in self.verts) for i in range(3)]
        cx, cz = (mins[0]+maxs[0])/2, (mins[2]+maxs[2])/2
        # Guide X/Y/Z is the glTF coordinate convention; Blender uses Z-up.
        verts = [(p[0]-cx,-(p[2]-cz),p[1]-mins[1]) for p in self.verts]
        mesh = bpy.data.meshes.new("BambooFence")
        mesh.from_pydata(verts,[],self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid bamboo fence geometry")
        mesh.update()
        obj = bpy.data.objects.new("BambooFence",mesh)
        bpy.context.collection.objects.link(obj)
        indices = {}
        for key in dict.fromkeys(self.keys):
            c = [int(PALETTE[key][k:k+2],16)/255 for k in (0,2,4)]
            rgb = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c]
            m = bpy.data.materials.new(key)
            m.diffuse_color = (*rgb,1)
            m.use_nodes = True
            shader = m.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value = m.diffuse_color
            shader.inputs["Roughness"].default_value = .90
            indices[key] = len(mesh.materials)
            mesh.materials.append(m)
        for face,key in zip(mesh.polygons,self.keys,strict=True):
            face.material_index = indices[key]
        return obj


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target = Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    geom = Mesh()
    for i in range(6):
        geom.post(i)
    for i in range(2):
        geom.rail(i)
    geom.ties()
    obj = geom.object()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",
                                      use_selection=True,export_yup=True,
                                      export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Bamboo fence GLB export failed: {target}")
    print(f"VAC_BAMBOO_FENCE_EXPORT {target}",flush=True)


if __name__ == "__main__":
    main()
