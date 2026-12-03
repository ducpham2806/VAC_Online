"""Build the standalone mature Rau Muống Nước for VAC P2 CROP_02.

blender -b --python-exit-code 1 --python build_water_spinach.py -- OUTPUT.glb

Three segmented aquatic runners bear nine upright petioles and narrow
arrow-shaped leaves. This is model art only; no substrate, water plane,
crop placement, yield, or other runtime behavior.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME="WaterSpinach"
UP=Vector((0.,0.,1.))
PALETTE={
    "AquaticRunnerA":"638D53", "AquaticRunnerB":"6B9457", "AquaticRunnerC":"5A8650",
    "AquaticRunnerNode":"81A261", "AquaticPetiole":"6D9B5F", "AquaticRib":"8DAC69",
    "AquaticLeaf":"4F8251", "AquaticLeafSun":"619356", "AquaticLeafShade":"47774B",
    "AquaticLeafBack":"426B46",
}
RUNNERS=((.26,.355), (2.50,.366), (4.60,.350))
NODES=(0.,.09,.20,.30,.34,.37,.48,.56,.60,.69,.77,.80,.91,.98)
NODE_KEYS=(.34,.56,.77)
CROSS=((-1,0),(-.51,-.52),(0,-.71),(.51,-.52),(1,0),(.49,.30),
       (.098,.91),(0,1.18),(-.098,.91),(-.49,.29))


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

    def runner(index,t):
        a,reach=RUNNERS[index]
        phase=a+.48*t+.11*math.sin(t*math.pi)
        radial=.0033+reach*t
        z=.045*math.sin(math.pi*t*.85)+.112*t**5
        return Vector((radial*math.cos(phase),radial*math.sin(phase),z))

    def slender_runner(index):
        a,_=RUNNERS[index]
        name="AquaticRunner"+"ABC"[index]
        frames=[runner(index,t) for t in NODES]
        frames.append(runner(index,1.0)+Vector((0.,0.,.014)))
        rings=[]
        for k,t in enumerate(NODES):
            p=frames[k]
            axis=UP if k==0 else (frames[k+1]-frames[k-1]).normalized()
            ref=Vector((-math.sin(a),math.cos(a),0.))
            u=(ref-axis*axis.dot(ref)).normalized()
            v=axis.cross(u)
            flare=1.25 if t in NODE_KEYS else 1.
            radius=(.0115-.0044*t)*flare*(.54 if t>.97 else 1.)
            rings.append([vertex(p+radius*(u*math.cos(math.tau*j/7)+v*math.sin(math.tau*j/7)))
                          for j in range(7)])
        shape(rings,vertex(frames[0]),vertex(frames[-1]),
              lambda row,k,s:"AquaticRunnerNode" if NODES[row] in NODE_KEYS or NODES[row+1] in NODE_KEYS else name,
              name,name)

    def foliage(index,rank,t):
        a,_=RUNNERS[index]
        start=runner(index,t)
        heading=a+.34+(-1.01,.80,.23)[rank]
        if rank==2:
            heading+=(0.,1.05,.72)[index]
        along=Vector((math.cos(heading),math.sin(heading),0.))
        side=UP.cross(along)
        h=(.302,.232,.169)[rank]+(.019,-.008,.010)[index]
        neck=start+along*(.043+.012*rank)+UP*h
        reach=(.194,.235,.221)[rank]*(.96+.035*index)
        blade_orient=along*.975+UP*(.21 if rank!=0 else .38)
        crest=(.005 if rank==1 else .013)
        path=[
            start,
            start.lerp(neck,.28)+side*.003,
            start.lerp(neck,.72)+side*.006,
            neck,
            neck+blade_orient*(reach*.26)+UP*crest,
            neck+blade_orient*(reach*.43)+UP*(crest*.96),
            neck+blade_orient*(reach*.67)+UP*(crest*.64),
            neck+blade_orient*(reach*.88)+UP*(crest*.24),
            neck+blade_orient*reach-UP*(.011+.007*rank),
        ]
        leaf_width=(.056,.060,.053)[rank]*(.96+.03*(index%2))
        rows=(.0045,.0048,.0049,.007,.98*leaf_width,.74*leaf_width,.51*leaf_width,.26*leaf_width)
        depth=(.003,.003,.003,.0036,.0048,.0050,.0043,.0026)
        rings=[]
        for j,(p,w,d) in enumerate(zip(path[:-1],rows,depth,strict=True)):
            tangent=(path[j+1]-path[max(0,j-1)]).normalized()
            u=(side-tangent*side.dot(tangent)).normalized()
            up=tangent.cross(u)
            ring=[]
            for k,(q,z) in enumerate(CROSS):
                # Basal shoulders sweep back along the physical blade,
                # leaving a pointed sagittate outline rather than a spoon.
                reverse=(.058 if j==4 else (.014 if j==5 else 0.))*abs(q)**1.65
                taper=(.70 if j>=6 else 1.) if 0.<abs(q)<.12 else 1.
                flex=.0038*math.sin((k+index+rank*.71+j)*2.1)*abs(q) if j>=4 else 0.
                ring.append(vertex(p+u*(q*w*taper)+up*(z*d+flex)-tangent*reverse))
            rings.append(ring)

        def palette(row,k,second):
            if row<3:
                return "AquaticPetiole"
            if k in (6,7):
                return "AquaticRib"
            if k<=3:
                return "AquaticLeafBack" if (row+k)%4 else "AquaticLeafShade"
            select=(row+k+rank*2+index+int(second))%8
            if select in (1,6):
                return "AquaticLeafSun"
            return "AquaticLeafShade" if select==0 else "AquaticLeaf"

        shape(rings,vertex(start-.0015*UP),vertex(path[-1]),palette,"AquaticPetiole","AquaticLeaf")

    for i in range(3):
        slender_runner(i)
        for j,t in enumerate(NODE_KEYS):
            foliage(i,j,t)
    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid water spinach plant topology")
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
        raise RuntimeError(f"Water spinach GLB export failed: {output}")
    print(f"VAC_WATER_SPINACH_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
