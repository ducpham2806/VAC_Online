"""Build VAC's three-leaf static landscape accent. No planter or soil base.

blender --background --python-exit-code 1 --python build_leaf_clump.py -- OUTPUT.glb
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "BladeA": "618850",
    "BladeB": "789659",
    "BladeC": "507A50",
    "LeafBack": "53794C",
    "Vein": "8EA76A",
    "Stems": "5D7947",
}

# Heading, swing, terminal height, maximum half-width and terminal reach.
GROWTH = (
    (-1.52, -.12, .349, .062, .199),
    (.42, .10, .398, .057, .183),
    (2.67, -.09, .365, .066, .212),
)
RAKES = (0., .16, .34, .54, .72, .87, 1.)
WIDTHS = (.13, .60, .96, 1., .77, .40, .028)


class Leaves:
    def __init__(self):
        self.points, self.faces, self.keys = [], [], []

    def add(self, points, faces, key):
        start = len(self.points)
        self.points.extend(Vector(p) for p in points)
        self.faces.extend(tuple(start+i for i in face) for face in faces)
        self.keys.extend([key]*len(faces) if isinstance(key,str) else key)

    def petiole(self, heading, blade_root, first_row):
        outward=Vector((math.cos(heading),math.sin(heading),0))
        branch=outward*.006+Vector((0,0,.028))
        # The branch follows the leaf centreline between its first actual
        # mesh rows, passing inside the root and ending within the shell.
        centers=[branch,branch.lerp(blade_root,.78),
                 blade_root.lerp(first_row,.085),blade_root.lerp(first_row,.46)]
        radii=(.010,.0075,.005,.0014)
        sides=6
        verts, faces=[],[tuple(reversed(range(sides)))]
        for i,center in enumerate(centers):
            d=(centers[min(i+1,len(centers)-1)]-centers[max(i-1,0)]).normalized()
            u=Vector((0,1,0)).cross(d).normalized()
            v=d.cross(u)
            if i==0:
                u=Vector((1,0,0))
                v=Vector((0,1,0))
            for k in range(sides):
                a=k*math.tau/sides
                verts.append(center+radii[i]*(u*math.cos(a)+v*math.sin(a)))
        for i in range(len(centers)-1):
            for k in range(sides):
                a,b=i*sides+k,i*sides+(k+1)%sides
                faces.append((a,b,b+sides,a+sides))
        faces.append(tuple(range(len(verts)-sides,len(verts))))
        self.add(verts,faces,"Stems")

    def tuft(self):
        # The shared base is plant tissue, not a tray, soil, or a fourth leaf.
        sides=7
        verts=[(r*math.cos(i*math.tau/sides),r*math.sin(i*math.tau/sides),z)
               for z,r in ((0.,.012),(.039,.014)) for i in range(sides)]
        faces=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        for i in range(sides):
            j=(i+1)%sides
            faces.append((i,j,j+sides,i+sides))
        self.add(verts,faces,"Stems")

    def blade(self, index):
        heading,swing,height,wide,reach=GROWTH[index]
        base=.092+.008*index
        n=5
        rows=len(RAKES)
        outward=Vector((math.cos(heading),math.sin(heading),0))
        side=Vector((-math.sin(heading),math.cos(heading),0))

        def point(t,w,s,lift):
            # Rising arc with a distinct centre rib and softly turned edges.
            distance=.025+(reach-.025)*(t**1.03)
            bend=swing*.29*t*t
            centre=outward*distance+side*bend
            vertical=base+(height-base)*(t**.74)
            vertical+=.029*math.sin(math.pi*t)*(1-.75*s*s)
            vertical+=.009*math.sin(math.pi*t*1.03)*s*(-1 if index==1 else 1)
            return centre+side*(s*w*wide)+Vector((0,0,vertical+lift))

        self.petiole(heading,point(0.,WIDTHS[0],0.,0.),point(RAKES[1],WIDTHS[1],0.,0.))
        verts=[]
        for face in (1,-1):
            for t,w in zip(RAKES,WIDTHS,strict=True):
                d=.0033 if 0<t<1 else .0019
                verts.extend(point(t,w,k*.5-1,face*d) for k in range(n))
        face_count=n*rows
        faces,keys=[],[]
        color="Blade"+"ABC"[index]
        for j in range(rows-1):
            for k in range(n-1):
                a=j*n+k
                face=(a,a+n,a+n+1,a+1)
                faces.extend((face,tuple(i+face_count for i in reversed(face))))
                keys.extend((color,"LeafBack"))
        perimeter=list(range(n))+[j*n+n-1 for j in range(1,rows)]
        perimeter.extend(face_count-1-i for i in range(1,n))
        perimeter.extend(j*n for j in range(rows-2,0,-1))
        for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
            faces.append((a,b,b+face_count,a+face_count))
            keys.append(color)
        self.add(verts,faces,keys)

        # A very narrow centre vein made from the same leaf surface rows.
        v=[]
        for j in range(6):
            t,w=RAKES[j],WIDTHS[j]
            half=(.0025,.0030,.0030,.0025,.0019,.0009)[j]
            for s in (-1,1):
                v.append(point(t,w,0,.0039)+side*(s*half))
        self.add(v,[(i,i+2,i+3,i+1) for i in range(0,10,2)],"Vein")

    def object(self):
        lo=[min(p[i] for p in self.points) for i in range(3)]
        hi=[max(p[i] for p in self.points) for i in range(3)]
        pivot=Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]))
        mesh=bpy.data.meshes.new("LeafClump")
        mesh.from_pydata([p-pivot for p in self.points],[],self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid leaf clump geometry")
        mesh.update()
        obj=bpy.data.objects.new("LeafClump",mesh)
        bpy.context.collection.objects.link(obj)
        slots={}
        for key in dict.fromkeys(self.keys):
            code=PALETTE[key]
            srgb=[int(code[i:i+2],16)/255 for i in (0,2,4)]
            rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb]
            m=bpy.data.materials.new(key)
            m.diffuse_color=(*rgb,1)
            m.use_nodes=True
            shader=m.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value=m.diffuse_color
            shader.inputs["Roughness"].default_value=.89
            slots[key]=len(mesh.materials)
            mesh.materials.append(m)
        for face,key in zip(mesh.polygons,self.keys,strict=True):
            face.material_index=slots[key]
        return obj


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target=Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model=Leaves()
    model.tuft()
    for i in range(3):
        model.blade(i)
    obj=model.object()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",use_selection=True,
                                    export_yup=True,export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Leaf clump GLB export failed: {target}")
    print(f"VAC_LEAF_CLUMP_EXPORT {target}",flush=True)


if __name__=="__main__":
    main()
