"""Build the standalone mature Ngô Nếp visual for VAC P2 CROP_03.

blender -b --python-exit-code 1 --python build_waxy_corn.py -- OUTPUT.glb

Original grounded maize cane, foliage, staggered ivory ears and muted
tassel. Renderable world art only; no spawn, stages, yield or mounting.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME = "WaxyCorn"
UP = Vector((0.,0.,1.))
PALETTE = {
    "MaizeCane":"758748", "MaizeCaneLight":"91A45B",
    "MaizeLeaf":"678649", "MaizeLeafShade":"4F723E", "MaizeLeafRib":"82A052",
    "MaizeHusk":"829958", "MaizeHuskShade":"69834B",
    "WaxyKernelIvory":"E8DDAD", "WaxyKernelShade":"D9CC9C", "WaxyKernelLight":"EDE2B8",
    "MaizeTassel":"BA9B60", "MaizeTasselShade":"A88A55",
}
LEAVES = (
    (.315, .08, .392, .144, .048),
    (.465, 3.24, .405, .163, .054),
    (.636, 4.82, .363, .142, .051),
    (.816, 1.51, .354, .169, .048),
    (1.066, 2.48, .313, .154, .043),
    (1.225, 5.73, .271, .157, .039),
)


def point(x,y,z):
    return Vector((x,-z,y))


def matte(name):
    code=PALETTE[name]
    srgb=(int(code[i:i+2],16)/255 for i in (0,2,4))
    rgb=tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in srgb)
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*rgb,1.)
    mat.use_nodes=True
    shade=mat.node_tree.nodes["Principled BSDF"]
    shade.inputs["Base Color"].default_value=mat.diffuse_color
    shade.inputs["Roughness"].default_value=.96
    return mat


def make():
    verts,faces,tones=[],[],[]

    def vertex(v):
        verts.append(tuple(v))
        return len(verts)-1

    def tri(a,b,c,tone):
        faces.append((a,b,c))
        tones.append(tone)

    def shape(rings,bottom,top,swatch,cap1,cap2):
        n=len(rings[0])
        for k in range(n):
            k2=(k+1)%n
            tri(bottom,rings[0][k2],rings[0][k],cap1)
            for row in range(len(rings)-1):
                a,b=rings[row][k],rings[row][k2]
                c,d=rings[row+1][k2],rings[row+1][k]
                sw1,sw2=swatch(row,k,False),swatch(row,k,True)
                tri(a,b,c,sw1)
                tri(a,c,d,sw2)
            tri(rings[-1][k],rings[-1][k2],top,cap2)

    def ring(c,u,v,r,n,phase=0.):
        return [vertex(c+r*(u*math.cos(math.tau*k/n+phase)+v*math.sin(math.tau*k/n+phase)))
                for k in range(n)]

    def spine(h):
        t=h/1.486
        return point(.015*t,t*1.486,.021*t*t)

    profile=((0.,.027),(.06,.030),(.18,.028),(.292,.028),(.417,.026),(.545,.025),
             (.68,.025),(.80,.024),(.925,.023),(1.080,.021),(1.20,.019),
             (1.34,.017),(1.475,.013))
    x,y=Vector((1.,0.,0.)),Vector((0.,1.,0.))
    rings=[ring(spine(h),x,y,r,7) for h,r in profile]
    shape(rings,vertex(spine(0)),vertex(spine(1.486)),
          lambda row,k,s:"MaizeCaneLight" if k in (0,5,6) else "MaizeCane","MaizeCane","MaizeCaneLight")

    cross=((-1,0),(-.45,-.55),(0,-.70),(.52,-.60),(1,0),(.42,.37),(0,1),(-.42,.39))
    def ribbon(path,widths,depths,side,color,side_color,rib):
        rings=[]
        for i,p in enumerate(path[:-1]):
            t=(path[i+1]-path[max(0,i-1)]).normalized()
            u=(side-t*side.dot(t)).normalized()
            v=t.cross(u)
            rings.append([vertex(p+u*a*widths[i]+v*b*depths[i]) for a,b in cross])
        down=vertex(path[0]-.0015*(path[1]-path[0]).normalized())
        up=vertex(path[-1])
        shape(rings,down,up,
              lambda row,k,s: rib if k in (5,6) and (row>=1 or not s) else (side_color if k<3 else color),
              side_color,color)

    for h,heading,reach,rise,width in LEAVES:
        base=spine(h)
        step=Vector((math.cos(heading),math.sin(heading),0.))
        side=UP.cross(step)
        rows=((0.,0.),(.16,.49),(.35,.82),(.58,1.),(.77,.88),(.91,.60),(1.,.20))
        path=[base+step*(r*reach)+UP*(v*rise) + side*(.023*r*r*math.sin(3*heading))
              for r,v in rows]
        ribbon(path,[.005,.023,width*.85,width,width*.73,width*.34],
               [.002,.004,.006,.007,.005,.003],side,"MaizeLeaf","MaizeLeafShade","MaizeLeafRib")

    def ear(height,orientation,size):
        base=spine(height)
        axis=point(*orientation).normalized()
        front=point(0,0,1)
        front=(front-axis*front.dot(axis)).normalized()
        across=axis.cross(front)
        around=axis.cross(across)
        # Tiny periodic changes in radius form facets for kernel rows.
        profile=((.007,.014),(.030,.041),(.053,.050),(.077,.052),(.101,.053),(.125,.052),
                 (.149,.049),(.173,.045),(.197,.039),(.219,.027),(.233,.016))
        rings=[]
        for row,(h,r) in enumerate(profile):
            points=[]
            for k in range(12):
                angle=math.tau*k/12 + (.043 if row%2 else -.043)
                offset=.0022*math.cos(math.pi*(row+k))
                p=base+axis*(h*size)+(r+offset)*size*(math.cos(angle)*across+math.sin(angle)*around)
                points.append(vertex(p))
            rings.append(points)

        def kernel(row,k,second):
            tint=(row*5+k*3+int(second)*2)%13
            if tint in (0,7,11):
                return "WaxyKernelShade"
            if tint in (2,8,12):
                return "WaxyKernelLight"
            return "WaxyKernelIvory"

        shape(rings,vertex(base-axis*.005),vertex(base+axis*(.242*size)),kernel,
              "WaxyKernelShade","WaxyKernelIvory")

        for sign in (-1,1):
            # Green folded bracts wrap the lateral shoulders. Their tips
            # open away from the middle, exposing the pearly face at +Z.
            params=((.015,.010,-.008),(.044,.033,-.006),(.083,.046,-.005),
                    (.128,.052,-.008),(.174,.045,-.013),(.212,.041,-.014),(.253,.026,-.010))
            path=[base+size*(h*axis+sign*w*across+z*front) for h,w,z in params]
            ribbon(path,[size*w for w in (.005,.016,.026,.028,.021,.009)],
                   [.003,.005,.007,.006,.005,.003],front,"MaizeHusk","MaizeHuskShade","MaizeHusk")

    ear(.902,(.16,.91,.39),1.14)
    ear(.677,(-.43,.83,.34),.76)

    for i in range(5):
        angle=math.tau*i/5+.26
        ray=Vector((math.cos(angle),math.sin(angle),0.))
        start=spine(1.399+.010*i)
        height=(.204,.181,.213,.176,.197)[i]
        reach=(.083,.095,.059,.089,.074)[i]
        path=(start,start+ray*(reach*.32)+UP*(height*.54),
              start+ray*(reach*.73)+UP*(height*.82),start+ray*reach+UP*height)
        axis=(path[-1]-start).normalized()
        u=(x-axis*x.dot(axis)).normalized()
        v=axis.cross(u)
        rings=[ring(p,u,v,r,5) for p,r in zip(path,(.006,.010,.0068,.003),strict=True)]
        shape(rings,vertex(path[0]-axis*.002),vertex(path[-1]+axis*.008),
              lambda row,k,s:"MaizeTassel" if k in (0,1,2) else "MaizeTasselShade",
              "MaizeTasselShade","MaizeTassel")

    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid waxy corn topology")
    mesh.update()
    obj=bpy.data.objects.new(NAME,mesh)
    bpy.context.collection.objects.link(obj)
    mat_ids={}
    for tone in dict.fromkeys(tones):
        mat_ids[tone]=len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly,tone in zip(mesh.polygons,tones,strict=True):
        poly.material_index=mat_ids[tone]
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
        raise RuntimeError(f"Waxy corn GLB export failed: {output}")
    print(f"VAC_WAXY_CORN_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
