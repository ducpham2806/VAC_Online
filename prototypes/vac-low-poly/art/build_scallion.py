"""Build the VAC P2 standalone mature Hành Lá representation of CROP_04.

blender -b --python-exit-code 1 --python build_scallion.py -- OUTPUT.glb

Five slender, warm-ivory tiller sheaths each carry three narrow,
tubular green leaves. Ends are intact and sealed; no bulb, underground
roots, coriander, substrate, or crop state/runtime is authored here.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME="Scallion"
UP=Vector((0.,0.,1.))
PALETTE={
    "SheathIvory":"E3DCC0",
    "SheathWarm":"D1C8A7",
    "SheathTransition":"A9B380",
    "ScallionGreen":"608852",
    "ScallionGreenLight":"729653",
    "ScallionGreenDeep":"4C7647",
}
TILLERS=(
    (.35,.020,.150), (1.60,.022,.161), (2.86,.023,.145),
    (4.12,.021,.154), (5.38,.022,.162),
)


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
    n=7

    def vertex(v):
        verts.append(tuple(v))
        return len(verts)-1

    def tri(a,b,c,tone):
        faces.append((a,b,c))
        tones.append(tone)

    def tube(rings,bottom,tip,paint,foot_color,tip_color):
        for k in range(n):
            k2=(k+1)%n
            tri(bottom,rings[0][k2],rings[0][k],foot_color)
            for j in range(len(rings)-1):
                a,b=rings[j][k],rings[j][k2]
                c,d=rings[j+1][k2],rings[j+1][k]
                first,second=paint(j,k,False),paint(j,k,True)
                if (j+k)%2:
                    tri(a,b,d,first)
                    tri(b,c,d,second)
                else:
                    tri(a,b,c,first)
                    tri(a,c,d,second)
            tri(rings[-1][k],rings[-1][k2],tip,tip_color)

    def cross(c,axis,ref,r,aspect=1.):
        u=(ref-axis*axis.dot(ref)).normalized()
        v=axis.cross(u)
        return [vertex(c+(u*math.cos(math.tau*k/n)+v*aspect*math.sin(math.tau*k/n))*r)
                for k in range(n)]

    for i,(angle,root,h) in enumerate(TILLERS):
        az=Vector((math.cos(angle),math.sin(angle),0.))
        side=UP.cross(az)

        def sheath(t):
            return az*(root+.034*t*t)+side*(.004*t)+UP*(h*t)

        sheath_profile=((0.,.0157),(.10,.0167),(.32,.0164),(.58,.0159),
                        (.78,.0155),(.94,.0132))
        rings=[cross(sheath(t),UP,side,r,.90) for t,r in sheath_profile]
        tube(rings,vertex(sheath(0.)),vertex(sheath(1.)),
             lambda j,k,s: ("SheathTransition" if j==4 else (
                 "SheathWarm" if (k+i)%6 in (0,1) else "SheathIvory")),
             "SheathWarm","SheathTransition")

        for leaf in range(3):
            offset=(-.53,.58,.10)[leaf]+(.051 if i%2 else -.027)
            direction=Vector((math.cos(angle+offset),math.sin(angle+offset),0.))
            lateral=UP.cross(direction)
            attach=(.59,.70,.78)[leaf]
            start=sheath(attach)+lateral*(.003*(leaf-1))
            reach=(.278,.246,.105)[leaf]*(.963+.023*((i*2+leaf)%5))
            rise=(.464,.531,.598)[leaf]+(.012,-.023,.021,-.011,.005)[i]
            profile=((0.,0.,.0092),(.05,.17,.0111),(.13,.34,.0109),(.25,.50,.0098),
                     (.43,.65,.0087),(.62,.78,.0074),(.83,.90,.0054))
            path=[]
            for r,y,_ in profile:
                side_shift=(.020 if leaf%2 else -.016)*r*r
                path.append(start+direction*(reach*r)+UP*(rise*y)+lateral*side_shift)
            path.append(start+direction*reach+UP*rise+
                        lateral*(.020 if leaf%2 else -.016))
            rings=[]
            for j,(_,_,r) in enumerate(profile):
                t=(path[j+1]-path[max(0,j-1)]).normalized()
                rings.append(cross(path[j],t,lateral,r,.94))
            tube(rings,vertex(start-.003*UP),vertex(path[-1]),
                 lambda row,k,second: ("ScallionGreenLight" if k in (4,5) else (
                      "ScallionGreenDeep" if k in (0,1,6) else "ScallionGreen")),
                 "ScallionGreenDeep","ScallionGreen")

    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid scallion geometry")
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
        raise RuntimeError(f"Scallion GLB export failed: {output}")
    print(f"VAC_SCALLION_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
