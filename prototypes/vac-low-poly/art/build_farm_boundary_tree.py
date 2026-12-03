"""Build one original, static VAC boundary tree with warm matte leaves.

blender --background --python-exit-code 1 --python build_farm_boundary_tree.py -- OUTPUT.glb
The geometry is authored +Y up and mapped to Blender Z-up on export.
No fruit, animation, collider, or scene mount.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "Bark": "755139",
    "BarkShade": "624530",
    "BarkLight": "896044",
    "LeafDeep": "4F6846",
    "LeafOlive": "657C4D",
    "LeafGreen": "6D874F",
    "LeafWarm": "819653",
}


class Tree:
    def __init__(self):
        self.vertices, self.faces, self.materials = [],[],[]

    def add(self, points, faces, material):
        start=len(self.vertices)
        self.vertices.extend(Vector(p) for p in points)
        self.faces.extend(tuple(start+i for i in f) for f in faces)
        self.materials.extend([material]*len(faces) if isinstance(material,str) else material)

    def wood(self, path, radii, *, sides=8):
        vertices,faces=[],[tuple(reversed(range(sides)))]
        keys=["BarkShade"]
        for i,c in enumerate(path):
            tangent=(Vector(path[min(i+1,len(path)-1)])-Vector(path[max(0,i-1)])).normalized()
            if i==0 and c[1]==0:
                tangent=Vector((0,1,0))
            axis=Vector((0,0,1)).cross(tangent).normalized()
            up=tangent.cross(axis)
            for k in range(sides):
                a=k*math.tau/sides
                f=1+.07*math.cos(3*a+.7)
                vertices.append(Vector(c)+radii[i]*f*(axis*math.cos(a)+up*math.sin(a)*.94))
        for i in range(len(path)-1):
            for k in range(sides):
                a,b=i*sides+k,i*sides+(k+1)%sides
                faces.append((a,b,b+sides,a+sides))
                keys.append("BarkShade" if k in (2,3) else ("BarkLight" if k==6 else "Bark"))
        faces.append(tuple(range(len(vertices)-sides,len(vertices))))
        keys.append("Bark")
        self.add(vertices,faces,keys)

    def foliage(self, c, size, phase, color, lean=0.0):
        # Broad levelled pads and intentionally skewed facets; no separate sparks/beads.
        sides=10
        levels=5
        vertices=[]
        x,y,z=c
        rx,ry,rz=size
        vertices.append((x-.06*rx,y-.91*ry,z))
        for ring in range(1,levels):
            latitude=-math.pi/2+ring*math.pi/levels
            axial=math.sin(latitude)
            span=math.cos(latitude)
            for i in range(sides):
                a=phase+i*math.tau/sides+.085*(ring%2)
                wav=1+.12*math.cos(3*a+.9)+.066*math.sin(5*a-ring)
                vertices.append((x+span*wav*rx*math.cos(a)+lean*axial,
                                 y+ry*(axial+.081*span*math.sin(3*a+phase)),
                                 z+span*wav*rz*math.sin(a)-.038*axial))
        vertices.append((x+lean,y+.93*ry,z-.038))
        faces,keys=[],[]
        top=len(vertices)-1
        for i in range(sides):
            j=(i+1)%sides
            # X/Z circumference runs opposite the +Y normal.
            faces.append((0,1+i,1+j))
            keys.append("LeafDeep")
            for ring in range(levels-2):
                a=1+ring*sides
                if (i+ring)%3:
                    faces.extend(((a+i,a+sides+j,a+j),(a+i,a+sides+i,a+sides+j)))
                else:
                    faces.extend(((a+i,a+sides+i,a+j),(a+j,a+sides+i,a+sides+j)))
                band=("LeafDeep" if ring==0 and i in (0,1,6,7) else
                      "LeafWarm" if ring==levels-3 and i in (2,3,7) else color)
                keys.extend((band,band))
            a=1+(levels-2)*sides
            faces.append((a+i,top,a+j))
            keys.append("LeafWarm" if color!="LeafDeep" and i in (1,2,4,7,8) else color)
        self.add(vertices,faces,keys)

    def object(self):
        lo=[min(p[i] for p in self.vertices) for i in range(3)]
        hi=[max(p[i] for p in self.vertices) for i in range(3)]
        cx,cz=(lo[0]+hi[0])/2,(lo[2]+hi[2])/2
        points=[(x-cx,-(z-cz),y-lo[1]) for x,y,z in self.vertices]
        mesh=bpy.data.meshes.new("FarmBoundaryTree")
        mesh.from_pydata(points,[],self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid boundary tree geometry")
        mesh.update()
        obj=bpy.data.objects.new("FarmBoundaryTree",mesh)
        bpy.context.collection.objects.link(obj)
        ids={}
        for key in dict.fromkeys(self.materials):
            hexcolor=PALETTE[key]
            srgb=[int(hexcolor[i:i+2],16)/255 for i in (0,2,4)]
            rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb]
            mat=bpy.data.materials.new(key)
            mat.diffuse_color=(*rgb,1)
            mat.use_nodes=True
            shader=mat.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value=mat.diffuse_color
            shader.inputs["Roughness"].default_value=.89
            ids[key]=len(mesh.materials)
            mesh.materials.append(mat)
        for face,key in zip(mesh.polygons,self.materials,strict=True):
            face.material_index=ids[key]
        return obj


def make_tree():
    t=Tree()
    t.wood(((.00,.00,.00),(.008,.116,.004),(.04,.46,.022),(.017,.92,.0),
            (.046,1.34,-.044),(.056,1.73,-.073),(.024,2.08,-.10)),
           (.215,.179,.144,.121,.109,.075,.043))
    for path,rad in (
        (((.012,.80,.009),(.239,1.03,.114),(.47,1.29,.225),(.55,1.76,.266)),(.081,.071,.063,.024)),
        (((.018,.90,-.018),(-.23,1.15,.074),(-.44,1.43,.124),(-.52,1.78,.095)),(.084,.078,.068,.027)),
        (((.026,1.05,-.042),(.080,1.29,-.253),(.18,1.52,-.462),(.212,1.89,-.535)),(.074,.067,.058,.025)),
        (((.048,1.17,-.015),(-.058,1.36,.308),(-.131,1.73,.47)),(.060,.052,.020)),
    ):
        t.wood(path,rad,sides=7)
    for x,z in ((.205,-.17),(-.23,-.09),(.06,.25)):
        t.wood(((x,.0,z),(x*.67,.075,z*.67),(x*.29,.231,z*.30)),
               (.055,.084,.061),sides=6)
    for c,size,a,key,lean in (
        ((.015,1.96,-.065),(.76,.66,.73),.16,"LeafGreen",.06),
        ((.518,1.71,.265),(.555,.529,.563),.10,"LeafOlive",.056),
        ((-.514,1.76,.10),(.615,.565,.608),.23,"LeafGreen",-.09),
        ((.246,1.87,-.505),(.655,.615,.58),.45,"LeafOlive",.04),
        ((-.147,1.765,.504),(.614,.521,.526),.18,"LeafDeep",-.06),
        ((-.448,1.675,-.431),(.555,.488,.563),.42,"LeafDeep",-.055),
        ((.329,2.074,.118),(.612,.524,.553),.03,"LeafWarm",.016),
    ):
        t.foliage(c,size,a,key,lean)
    return t.object()


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target=Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=make_tree()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",use_selection=True,
                                    export_yup=True,export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Boundary tree GLB export failed: {target}")
    print(f"VAC_BOUNDARY_TREE_EXPORT {target}",flush=True)


if __name__=="__main__":
    main()
