"""Build standalone mature Khoai Lang Mật foliage for VAC P2 CROP_06.

blender -b --python-exit-code 1 --python build_sweet_potato.py -- OUTPUT.glb

Four low creeping vines with grounded bases and twelve pointed heart
leaves. The model includes no soil, exposed tuber, or gameplay placement.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME="SweetPotato"
UP=Vector((0.,0.,1.))
PALETTE={
    "SweetVineA":"61784D", "SweetVineB":"6C8050", "SweetVineC":"576F4A",
    "SweetVineD":"69804F", "SweetVineNode":"8B8857",
    "SweetPetiole":"7F8454", "SweetRib":"829556", "SweetLeaf":"577D4D",
    "SweetLeafSun":"668954", "SweetLeafShade":"4C734A", "SweetLeafBack":"476748",
}
VINES=((.13,.413),(1.74,.409),(3.25,.403),(4.82,.411))
NODES=(0.,.09,.21,.26,.31,.42,.52,.57,.69,.77,.82,.94,.985)
ATTACH=(.26,.52,.77)
CROSS=((-1,0),(-.58,-.53),(0,-.67),(.58,-.53),(1,0),(.64,.29),
       (.20,.55),(.09,.88),(0,1.12),(-.09,.88),(-.20,.55),(-.64,.29))


def matte(name):
    code=PALETTE[name]
    srgb=(int(code[i:i+2],16)/255 for i in (0,2,4))
    rgb=tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb)
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*rgb,1.)
    mat.use_nodes=True
    shader=mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value=mat.diffuse_color
    shader.inputs["Roughness"].default_value=.96
    return mat


def make():
    verts,faces,tones=[],[],[]

    def vertex(v):
        verts.append(tuple(v))
        return len(verts)-1

    def tri(a,b,c,tone):
        faces.append((a,b,c))
        tones.append(tone)

    def shape(rings,bottom,top,paint,cap1,cap2):
        n=len(rings[0])
        for k in range(n):
            k2=(k+1)%n
            tri(bottom,rings[0][k2],rings[0][k],cap1)
            for row in range(len(rings)-1):
                a,b=rings[row][k],rings[row][k2]
                c,d=rings[row+1][k2],rings[row+1][k]
                t1,t2=paint(row,k,False),paint(row,k,True)
                if (row+k)%2:
                    tri(a,b,d,t1)
                    tri(b,c,d,t2)
                else:
                    tri(a,b,c,t1)
                    tri(a,c,d,t2)
            tri(rings[-1][k],rings[-1][k2],top,cap2)

    def vine(index,t):
        a,reach=VINES[index]
        curve=a+.30*t+(.13 if index%2 else -.16)*math.sin(t*math.pi)
        r=.0035+reach*t
        height=.041*math.sin(math.pi*t*.87)+.079*t**7+.007*min(1.,t/.09)
        return Vector((r*math.cos(curve),r*math.sin(curve),height))

    def build_vine(index):
        a,_=VINES[index]
        paint="SweetVine"+"ABCD"[index]
        frames=[vine(index,t) for t in NODES]+[vine(index,1.01)+UP*.008]
        rings=[]
        for k,t in enumerate(NODES):
            axis=UP if k==0 else (frames[k+1]-frames[k-1]).normalized()
            ref=Vector((-math.sin(a),math.cos(a),0.))
            u=(ref-axis*axis.dot(ref)).normalized()
            v=axis.cross(u)
            rad=(.013-.0057*t)*(1.23 if t in ATTACH else 1.)*(.60 if t>.98 else 1.)
            rings.append([vertex(frames[k]+rad*(u*math.cos(math.tau*j/6)+v*math.sin(math.tau*j/6)))
                          for j in range(6)])
        shape(rings,vertex(frames[0]),vertex(frames[-1]),
              lambda row,k,s:"SweetVineNode" if NODES[row] in ATTACH or NODES[row+1] in ATTACH else paint,
              paint,paint)

    def leaf(index,rank,t):
        angle,_=VINES[index]
        shoot=angle+(.81,-.61,.30)[rank]+(.08 if index%2 else -.06)
        az=Vector((math.cos(shoot),math.sin(shoot),0.))
        sideways=UP.cross(az)
        start=vine(index,t)
        h=(.203,.172,.131)[rank]+(.017,-.009,.008,-.004)[index]
        neck=start+az*(.033+.007*rank)+UP*h
        reach=(.203,.239,.211)[rank]*(.995+.024*(index%3))
        axis=az*.955+UP*(.23 if rank==0 else .14)
        drift=sideways*(.014 if index%2 else -.011)
        path=[
            start,start.lerp(neck,.32)+sideways*.003,
            start.lerp(neck,.71)+sideways*.005,neck,
            neck+axis*(reach*.235)+UP*.012,
            neck+axis*(reach*.410)+UP*.019+drift*.23,
            neck+axis*(reach*.617)+UP*.017+drift*.50,
            neck+axis*(reach*.833)+UP*.008+drift*.80,
            neck+axis*reach-UP*.004+drift,
        ]
        w=(.092,.104,.093)[rank]*(1.+.043*(index%3))
        rows=(.005,.0055,.0057,.009,.91*w,w,.76*w,.46*w)
        depth=(.003,.0034,.0035,.004,.0056,.0060,.005,.0034)
        rings=[]
        for j,(p,width,thick) in enumerate(zip(path[:-1],rows,depth,strict=True)):
            tangent=(path[j+1]-path[max(0,j-1)]).normalized()
            u=(sideways-tangent*sideways.dot(tangent)).normalized()
            normal=tangent.cross(u)
            ring=[]
            for k,(q,z) in enumerate(CROSS):
                backward=(.078 if j==4 else (.020 if j==5 else 0.))*abs(q)**1.44
                narrow=max(.46,1.-.16*(j-4)) if 0.<abs(q)<.11 and j>=4 else 1.
                curl=.0031*math.sin((k+index+rank*.71+j)*2.04)*abs(q) if j>=4 else 0.
                ring.append(vertex(p+u*(q*width*narrow)+normal*(z*thick+curl)-tangent*backward))
            rings.append(ring)

        def paint(row,k,second):
            if row<3:
                return "SweetPetiole"
            if k in (7,8):
                return "SweetRib"
            if k<=3:
                return "SweetLeafBack" if (row+k)%4 else "SweetLeafShade"
            pattern=(row+k+2*rank+index+int(second))%9
            if pattern in (1,6):
                return "SweetLeafSun"
            return "SweetLeafShade" if pattern in (0,7) else "SweetLeaf"

        shape(rings,vertex(start-.0015*UP),vertex(path[-1]),paint,"SweetPetiole","SweetLeaf")

    for i in range(4):
        build_vine(i)
        for rank,t in enumerate(ATTACH):
            leaf(i,rank,t)

    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid sweet potato plant topology")
    mesh.update()
    obj=bpy.data.objects.new(NAME,mesh)
    bpy.context.collection.objects.link(obj)
    ids={}
    for tone in dict.fromkeys(tones):
        ids[tone]=len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly,tone in zip(mesh.polygons,tones,strict=True):
        poly.material_index=ids[tone]
    return obj


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    output=Path(args[0]).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",
                                      use_selection=True,export_yup=True,
                                      export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Sweet potato foliage GLB export failed: {output}")
    print(f"VAC_SWEET_POTATO_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
