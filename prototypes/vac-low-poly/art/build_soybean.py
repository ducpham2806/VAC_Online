"""Build a standalone mature Đậu Tương for VAC P2 CROP_07.

blender -b --python-exit-code 1 --python build_soybean.py -- OUTPUT.glb

A compact rooted stem with four true trifoliate sprays and two hanging
groups of golden-tan unopened pods. Art only: no seeds, soil or runtime.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME="Soybean"
UP=Vector((0.,0.,1.))
X=Vector((1.,0.,0.))
PALETTE={
    "SoyStem":"677B4A", "SoyStemLight":"82905A", "SoyPetiole":"768953",
    "SoyLeaf":"507A4D", "SoyLeafSun":"648B55", "SoyLeafShade":"426A46",
    "SoyRib":"85A269", "SoyPodStalk":"9B955A",
    "SoyPodTan":"C49C59", "SoyPodLight":"D1AE6D", "SoyPodShade":"AB8348",
}
# Height of branch origin, bends and endpoints given in Godot convention.
SPRAYS=(
    (.235,(-.102,.309,-.015),(-.197,.366,.032),1.),
    (.358,(.101,.422,-.042),(.188,.472,-.007),.97),
    (.500,(-.084,.559,-.086),(-.171,.617,-.058),.90),
    (.607,(.076,.671,.007),(.134,.718,.048),.87),
)
POD_GROUPS=(
    (.410,(-.081,.405,.074),(-.128,.413,.119)),
    (.568,(.080,.553,.081),(.122,.546,.144)),
)


def point(x,y,z):
    return Vector((x,-z,y))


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
                if (k+row)%2:
                    tri(a,b,d,t1)
                    tri(b,c,d,t2)
                else:
                    tri(a,b,c,t1)
                    tri(a,c,d,t2)
            tri(rings[-1][k],rings[-1][k2],top,cap2)

    def round_ring(p,u,v,r,n,aspect=1.):
        return [vertex(p+r*(math.cos(math.tau*k/n)*u+aspect*math.sin(math.tau*k/n)*v))
                for k in range(n)]

    def stem(h):
        return point(.009*h/.74,h,-.022*h/.74)

    data=((0.,.020),(.027,.020),(.106,.017),(.195,.016),(.256,.017),(.362,.014),
          (.416,.014),(.502,.012),(.568,.011),(.620,.011),(.680,.010),(.711,.0065))
    rings=[round_ring(stem(h),X,Vector((0.,1.,0.)),r,7) for h,r in data]
    shape(rings,vertex(stem(0.)),vertex(stem(.731)),
          lambda j,k,s:"SoyStemLight" if (k+j)%6 in (1,2) else "SoyStem","SoyStem","SoyStemLight")

    def strut(path,radii,tone):
        axis=(path[-1]-path[0]).normalized()
        ref=UP if abs(axis.dot(UP))<.92 else X
        rings=[]
        for k,(p,r) in enumerate(zip(path,radii,strict=True)):
            side_axis=(path[min(k+1,len(path)-1)]-path[max(0,k-1)]).normalized()
            u=(ref-side_axis*ref.dot(side_axis)).normalized()
            rings.append(round_ring(p,u,side_axis.cross(u),r,6))
        shape(rings,vertex(path[0]),vertex(path[-1]),lambda j,k,s:tone,tone,tone)

    cross=((-1,0),(-.52,-.49),(0,-.71),(.52,-.49),(1,0),(.115,.84),(0,1.06),(-.115,.84))
    for n,(h,bend,tip,scale) in enumerate(SPRAYS):
        centre,elbow,hub=stem(h),point(*bend),point(*tip)
        reach=hub-elbow
        axis=reach.normalized()
        strut((centre,elbow,hub+axis*.012),(.011,.008,.007),"SoyPetiole")
        heading=math.atan2(reach.y,reach.x)
        for k,(turn,length,rise,width) in enumerate(((0.,.183,.059,.047),
                   (.93,.145,.013,.037),(-.99,.153,.041,.041))):
            tw=heading+turn
            az=Vector((math.cos(tw),math.sin(tw),0.))
            sideways=UP.cross(az)
            base=hub-axis*(.014+.003*k)+sideways*((k-1)*.002)
            end=base+az*(length*scale)+UP*(rise*scale)
            p=((0.,.005,.002),(.20,.008,.0021),(.43,width*.85*scale,.005),(.63,width*scale,.0061),(.84,width*.56*scale,.004))
            rings=[]
            tangent=(end-base).normalized()
            normal=tangent.cross(sideways)
            for row,(t,w,d) in enumerate(p):
                c=base.lerp(end,t)+normal*(.012*math.sin(math.pi*t))
                rings.append([vertex(c+sideways*(x*w)+normal*(y*d)) for x,y in cross])
            def pigment(row,k,second):
                if row==0:
                    return "SoyPetiole"
                if k in (5,6):
                    return "SoyRib"
                if k<=3:
                    return "SoyLeafShade"
                return "SoyLeafSun" if (row+k+n+int(second))%4==0 else "SoyLeaf"
            shape(rings,vertex(base),vertex(end),pigment,"SoyPetiole","SoyLeaf")

    pod_profile=((0.,.005),(.12,.011),(.25,.018),(.36,.0185),(.46,.0147),
                 (.57,.018),(.67,.0188),(.77,.0158),(.87,.0148),(.95,.008))
    for n,(h,bend,tip) in enumerate(POD_GROUPS):
        centre,elbow,hub=stem(h),point(*bend),point(*tip)
        away=(hub-elbow).normalized()
        strut((centre,elbow,hub+away*.010),(.0078,.0065,.0054),"SoyPodStalk")
        for p,(f,length,lean) in enumerate(((.12,.118,-.027),(.53,.145,.011),(.89,.126,.026))):
            anchor=elbow.lerp(hub,f)
            side=X if n else -X
            front=Vector((0.,-1.,0.))
            end=anchor-UP*length+side*lean+front*(.016+.007*p)
            curve=side*.011+front*(.010 if p==1 else .004)
            path=[anchor.lerp(end,t)+curve*math.sin(math.pi*t) for t,r in pod_profile]
            path.append(end)
            rings=[]
            for j,(_,r) in enumerate(pod_profile):
                tangent=(path[j+1]-path[max(0,j-1)]).normalized()
                u=(side-tangent*side.dot(tangent)).normalized()
                v=tangent.cross(u)
                rings.append(round_ring(path[j],u,v,r*(.90+.04*p),8,.66))
            def pod_skin(row,k,second):
                if k in (1,5,6):
                    return "SoyPodShade"
                if k in (2,3) and (row+p+int(second))%3!=0:
                    return "SoyPodLight"
                return "SoyPodTan"
            shape(rings,vertex(anchor+UP*.001),vertex(end),pod_skin,"SoyPodShade","SoyPodTan")

    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid soybean bush topology")
    mesh.update()
    obj=bpy.data.objects.new(NAME,mesh)
    bpy.context.collection.objects.link(obj)
    indices={}
    for tone in dict.fromkeys(tones):
        indices[tone]=len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly,tone in zip(mesh.polygons,tones,strict=True):
        poly.material_index=indices[tone]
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
        raise RuntimeError(f"Soybean GLB export failed: {output}")
    print(f"VAC_SOYBEAN_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
