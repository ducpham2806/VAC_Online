"""Build the isolated five-board VAC P2 pond-edge scenery prop.

blender --background --python-exit-code 1 --python build_pond_dock.py -- OUTPUT.glb
The authoring guide is +Y up/+Z front. This model does not define traversal.
"""

import math
from pathlib import Path
import sys

import bpy


PALETTE = {
    "WoodHoney": "B88853",
    "WoodWarm": "AC784A",
    "WoodLight": "C1945E",
    "WoodBevel": "A16E46",
    "WoodSides": "8A5C3E",
    "WoodCut": "CA9C63",
    "Post": "81593D",
    "PostRim": "9E734B",
    "PostCut": "BF925E",
}


class Dock:
    def __init__(self):
        self.verts, self.faces, self.materials = [], [], []

    def stack(self, profile):
        """Each layer has bottom-to-top winding in the X/-Z plane."""
        n = len(profile[0][0])
        start = len(self.verts)
        self.verts.extend(point for ring, _ in profile for point in ring)
        self.faces.append(tuple(start+i for i in reversed(range(n))))
        self.materials.append(profile[0][1])
        for row,(_,key) in enumerate(profile[:-1]):
            for i in range(n):
                a,b = start+row*n+i,start+row*n+(i+1)%n
                self.faces.append((a,b,b+n,a+n))
                chosen = key[i % len(key)] if isinstance(key, tuple) else key
                self.materials.append(chosen)
        self.faces.append(tuple(start+(len(profile)-1)*n+i for i in range(n)))
        self.materials.append(profile[-1][1])

    def plank(self, i):
        x = (i-2)*.181
        widths = (.161,.165,.164,.166,.160)
        front = (.373,.378,.372,.377,.374)[i]
        back = (.369,.375,.372,.376,.372)[i]
        h = (.112,.116,.108,.118,.114)[i]
        bow = (.003,-.002,.001,.003,-.002)[i]
        corner = (.026,.022,.028,.021,.024)[i]
        color = ("WoodHoney","WoodWarm","WoodLight","WoodHoney","WoodWarm")[i]
        # Subtle chipped corners, broad flat tops, and chamfered edges.
        def ring(y, w, zscale, invert_cut=0.0):
            a = w/2
            f,b = front*zscale,back*zscale
            c = corner+invert_cut
            shape = [(a-c,f), (a,f-c),(a,-b+c),(a-c,-b),
                     (-a+c,-b),(-a,-b+c),(-a,f-c),(-a+c,f)]
            # Raise the complete board shell; keep its own thickness and leave posts grounded.
            return [(x+dx + bow*(z/f), y+.100, z) for dx,z in shape]

        sides = ("WoodBevel","WoodSides","WoodBevel","WoodCut",
                 "WoodBevel","WoodSides","WoodBevel","WoodCut")
        self.stack([
            (ring(0.0,widths[i]-.021,.966),"WoodSides"),
            (ring(.017,widths[i],1.0),sides),
            (ring(h-.015,widths[i],1.0),("WoodBevel",color,"WoodBevel","WoodCut")),
            (ring(h,widths[i]-.023,.962,.003),color),
        ])

    def post(self, index):
        x = .326+(-.005 if index==0 else .006)
        z = (-.274,.269)[index]
        top = (.224,.237)[index]
        rings=[]
        for y,r,material in [
            (.000,.050,"WoodSides"),(.014,.059,"Post"),
            (.179,.056,"Post"),(top-.012,.057,"PostRim"),
            (top,.047,"PostCut"),(top,.025,"PostRim"),(top-.005,.023,"PostCut"),
        ]:
            points = []
            for k in range(10):
                a = math.tau*k/10+.12*index
                wobble = 1+.023*math.sin(3*a+.6)
                points.append((x+r*wobble*math.cos(a), y,
                               z-.97*r*wobble*math.sin(a)))
            rings.append((points,material))
        self.stack(rings)

    def object(self):
        lo = [min(p[i] for p in self.verts) for i in range(3)]
        hi = [max(p[i] for p in self.verts) for i in range(3)]
        cx,cz = (lo[0]+hi[0])/2,(lo[2]+hi[2])/2
        vertices = [(x-cx,-(z-cz),y-lo[1]) for x,y,z in self.verts]
        mesh = bpy.data.meshes.new("PondDock")
        mesh.from_pydata(vertices,[],self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid pond dock geometry")
        mesh.update()
        obj = bpy.data.objects.new("PondDock",mesh)
        bpy.context.collection.objects.link(obj)
        slots={}
        for key in dict.fromkeys(self.materials):
            code = PALETTE[key]
            srgb = [int(code[i:i+2],16)/255 for i in (0,2,4)]
            rgb = [c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in srgb]
            material=bpy.data.materials.new(key)
            material.diffuse_color=(*rgb,1)
            material.use_nodes=True
            shader=material.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value=material.diffuse_color
            shader.inputs["Roughness"].default_value=.9
            slots[key]=len(mesh.materials)
            mesh.materials.append(material)
        for face,key in zip(mesh.polygons,self.materials,strict=True):
            face.material_index=slots[key]
        return obj


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target = Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model=Dock()
    for i in range(5):
        model.plank(i)
    for i in range(2):
        model.post(i)
    obj=model.object()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",
                                    use_selection=True,export_yup=True,
                                    export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Pond dock GLB export failed: {target}")
    print(f"VAC_POND_DOCK_EXPORT {target}",flush=True)


if __name__ == "__main__":
    main()
