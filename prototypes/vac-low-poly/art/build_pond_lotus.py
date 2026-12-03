"""Build one standalone low-poly lotus and leaf for VAC P2.

blender --background --python-exit-code 1 --python build_pond_lotus.py -- OUTPUT.glb
The leaf is grounded in Godot Y-up. There is no submerged stem or scene wiring.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


COLORS = {
    "Leaf": "#4B784F",
    "LeafLight": "#5D8A56",
    "LeafEdge": "#3E6848",
    "Vein": "#739760",
    "Petal": "#D48B9D",
    "PetalLight": "#E8AABA",
    "PetalShade": "#B96988",
    "Centre": "#DFB25D",
    "CentreLight": "#E8C679",
}


class Geometry:
    def __init__(self):
        self.vertices, self.faces, self.keys = [], [], []

    def add(self, points, faces, material):
        start = len(self.vertices)
        self.vertices.extend(Vector(p) for p in points)
        self.faces.extend(tuple(start + i for i in face) for face in faces)
        self.keys.extend([material] * len(faces) if isinstance(material, str) else material)

    def leaf(self):
        # Leaf perimeter traces around an open cleft towards the front-right.
        n = 21
        notch = -1.19
        first = notch + .27
        extent = math.tau - .54
        outline = []
        for i in range(n):
            a = first + i*extent/(n-1)
            f = 1 + .026*math.sin(5*a+.25) + .018*math.cos(3*a-.44)
            outline.append((.247*f*math.cos(a), .211*f*math.sin(a)))
        outline += [(.022,-.056), (.033,-.061)]
        front = [(x,y,.012+.004*math.cos(i*.78)) for i,(x,y) in enumerate(outline)]
        inner = [(.69*x,.69*y,.018+.003*math.cos(i*.58)) for i,(x,y) in enumerate(outline)]
        foot = [(.968*x,.968*y,0.) for x,y in outline]
        counter = len(outline)
        top = 3 * counter
        # Match the radial top: explicit downward fan preserves the concave cleft.
        # A concave n-gon could have its edge-crossing triangulation fill the cleft.
        floor = top + 1
        faces = [(floor, 2*counter+(i+1)%counter, 2*counter+i) for i in range(counter)]
        keys = ["LeafEdge"] * counter
        for i in range(counter):
            j = (i+1)%counter
            faces.extend(((i,j,j+counter,i+counter),
                          (i+counter,j+counter,top),
                          (i+2*counter,j+2*counter,j,i)))
            key = "LeafLight" if i in (2,3,7,8,11,14,17) else "Leaf"
            keys.extend((key,key,"LeafEdge"))
        self.add(front + inner + foot + [(0.,0.,.024), (0.,0.,0.)], faces, keys)
        # Low relief veins: broad enough to read without making the leaf busy.
        for i,a in enumerate((-.43,.31,1.18,2.12,2.86,3.70,4.36)):
            path=[]
            for t in (.12,.38,.65,.84):
                angle = a + (.08 if i%2 else -.06)*t
                path.append(Vector((.239*t*math.cos(angle),.201*t*math.sin(angle),
                                    .025-.009*t+.003*math.cos(a))))
            verts=[]
            for k,v in enumerate(path):
                w = (.0032,.0042,.0032,.00095)[k]
                verts.extend((v+Vector((-math.sin(a)*w,math.cos(a)*w,0)),
                              v+Vector((math.sin(a)*w,-math.cos(a)*w,0))))
            self.add(verts,[(j+1,j,j+2,j+3) for j in (0,2,4)],"Vein")

    def petal(self, idx, origin):
        angle = idx * math.tau/5 + .13
        spin = Vector((math.cos(angle),math.sin(angle),0))
        across = Vector((-math.sin(angle),math.cos(angle),0))
        widths = (.010,.046,.050,.041,.024,.004)
        offsets = (.031,.068,.094,.113,.131,.144)
        elevations = (.059,.087,.109,.130,.151,.166)
        # Every petal is a curved, cushioned section drawn toward a distinct tip.
        points, faces, keys = [], [], []
        lean = (.000,.004,-.003,.005,-.006)[idx]
        n = 5
        for surface in (1,-1):
            for row,(w,r,z) in enumerate(zip(widths,offsets,elevations,strict=True)):
                for i in range(n):
                    side = (i-2)/2
                    shallow = .013*(1-side*side) if row not in (0,len(widths)-1) else .001
                    position = (origin + spin*r + across*(side*w + lean*row/(len(widths)-1))
                                + Vector((0,0,z+shallow+surface*(.006 if row!=len(widths)-1 else .003))))
                    points.append(position)
        count = len(widths)*n
        for j in range(len(widths)-1):
            for i in range(n-1):
                a=j*n+i
                ring=(a,a+n,a+n+1,a+1)
                faces.extend((ring,tuple(x+count for x in reversed(ring))))
                keys.extend(("PetalLight" if i in (1,2) and j>=2 else "Petal",
                             "PetalShade"))
        edge = list(range(n)) + [row*n+n-1 for row in range(1,len(widths))]
        edge += [count-1-k for k in range(1,n)]
        edge += [row*n for row in range(len(widths)-2,0,-1)]
        for a,b in zip(edge,edge[1:]+edge[:1]):
            faces.append((a,b,b+count,a+count))
            keys.append("Petal" if a//n>=3 else "PetalShade")
        self.add(points,faces,keys)

    def crown(self, origin):
        # Warm flat seed head; top facets and small lifted points are real geometry.
        radial=12
        rows=((.037,.019),(.042,.087),(.044,.122),(.036,.137))
        vertices=[]
        for radius, z in rows:
            for i in range(radial):
                a=i*math.tau/radial
                vertices.append((origin.x+radius*math.cos(a),origin.y+radius*math.sin(a),z))
        cap=len(vertices)
        vertices.append((origin.x,origin.y,.145))
        faces=[tuple(reversed(range(radial)))]
        keys=["Centre"]
        for k in range(len(rows)-1):
            for i in range(radial):
                a,b=k*radial+i,k*radial+(i+1)%radial
                faces.append((a,b,b+radial,a+radial))
                keys.append("Centre")
        for i in range(radial):
            a=(len(rows)-1)*radial
            faces.append((a+i,a+(i+1)%radial,cap))
            keys.append("Centre" if i%3==0 else "CentreLight")
        self.add(vertices,faces,keys)
        # Tiny raised seed dots, never detached from the solid pad.
        for i in range(6):
            a=i*math.tau/6
            cx,cy=origin.x+.020*math.cos(a),origin.y+.020*math.sin(a)
            points=[(cx+.0055*math.cos(j*math.tau/6),cy+.0055*math.sin(j*math.tau/6),.139)
                    for j in range(6)]+[(cx,cy,.149)]
            self.add(points,[(j,(j+1)%6,6) for j in range(6)],"Centre")

    def object(self):
        minx,maxx=min(p.x for p in self.vertices),max(p.x for p in self.vertices)
        miny,maxy=min(p.y for p in self.vertices),max(p.y for p in self.vertices)
        pivot=Vector(((minx+maxx)/2,(miny+maxy)/2,min(p.z for p in self.vertices)))
        mesh=bpy.data.meshes.new("PondLotus")
        mesh.from_pydata([p-pivot for p in self.vertices],[],self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid pond lotus geometry")
        mesh.update()
        obj=bpy.data.objects.new("PondLotus",mesh)
        bpy.context.collection.objects.link(obj)
        ids={}
        for key in dict.fromkeys(self.keys):
            code=COLORS[key][1:]
            srgb=[int(code[i:i+2],16)/255 for i in (0,2,4)]
            rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb]
            mat=bpy.data.materials.new(key)
            mat.diffuse_color=(*rgb,1)
            mat.use_nodes=True
            shader=mat.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value=mat.diffuse_color
            shader.inputs["Roughness"].default_value=.87
            ids[key]=len(mesh.materials)
            mesh.materials.append(mat)
        for face,key in zip(mesh.polygons,self.keys,strict=True):
            face.material_index=ids[key]
        return obj


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target=Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g=Geometry()
    g.leaf()
    centre=Vector((-.047,.055,0))
    for i in range(5):
        g.petal(i,centre)
    g.crown(centre)
    obj=g.object()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",use_selection=True,
                                    export_yup=True,export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Pond lotus GLB export failed: {target}")
    print(f"VAC_POND_LOTUS_EXPORT {target}",flush=True)


if __name__=="__main__":
    main()
