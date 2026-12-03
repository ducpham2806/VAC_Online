"""Build three living bamboo culms with lanceolate leaf sprays for VAC P2.

blender -b --python-exit-code 1 --python build_bamboo_grove.py -- OUTPUT.glb

An original standalone low-poly plant for the AR-60 world-art layer.
Stalk collars are molded into the culms; closed twig and leaf shells
penetrate their supporting branch. No fence, soil, fruit or gameplay.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME = "BambooGrove"
PALETTE = {
    "BambooCulmA": "69844D",
    "BambooCulmB": "758B50",
    "BambooCulmC": "5F7C49",
    "BambooCulmShade": "557143",
    "BambooNode": "96A561",
    "BambooNodeShade": "7E9456",
    "BambooTwig": "64784A",
    "BambooLeafLight": "789458",
    "BambooLeafMid": "5D8050",
    "BambooLeafShade": "4A7048",
    "BambooLeafFold": "648750",
}
CULMS = (
    ((-.103,.065),(-.215,.114),2.103,.051,(.34,.68,1.04,1.39,1.74)),
    ((.003,-.045),(.043,-.107),2.298,.048,(.39,.79,1.18,1.57,1.95)),
    ((.115,.047),(.211,.105),1.990,.046,(.32,.65,.98,1.29,1.61)),
)
# Cull index, stem height, and the two branch directions beyond the joint.
SPRAYS = (
    (0,1.058,(-.306,1.216,.186),(-.423,1.315,.245)),
    (0,1.574,(-.281,1.745,-.017),(-.405,1.850,-.204)),
    (1,1.424,(.135,1.576,-.206),(.265,1.690,-.347)),
    (1,1.904,(-.078,2.000,.013),(-.181,2.117,.144)),
    (2,1.127,(.299,1.285,.192),(.412,1.380,.282)),
    (2,1.590,(.294,1.708,-.078),(.360,1.804,-.237)),
)


def point(x,y,z):
    return Vector((x,-z,y))


def matte(name):
    code = PALETTE[name]
    srgb = (int(code[i:i+2],16)/255 for i in (0,2,4))
    rgb = tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in srgb)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1.)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .96
    return mat


def make():
    verts, faces, tones = [],[],[]

    def vertex(v):
        verts.append(tuple(v))
        return len(verts)-1

    def tri(a,b,c,tone):
        faces.append((a,b,c))
        tones.append(tone)

    def close(rings, base, tip, paint, cap, tip_color=None):
        n = len(rings[0])
        for k in range(n):
            successor = (k+1)%n
            tri(base,rings[0][successor],rings[0][k],cap)
            for row in range(len(rings)-1):
                a,b = rings[row][k],rings[row][successor]
                c,d = rings[row+1][successor],rings[row+1][k]
                shade = paint(row,k)
                tri(a,b,c,shade)
                tri(a,c,d,shade)
            tri(rings[-1][k],rings[-1][successor],tip,tip_color or cap)

    def stem_center(i,h):
        (x,z),(xx,zz),height,_,_ = CULMS[i]
        t = h/height
        return point(x+(xx-x)*t*t,h,z+(zz-z)*t)

    for idx,(_,_,height,radius,joints) in enumerate(CULMS):
        trunk = "BambooCulm"+"ABC"[idx]
        profile = [(0.,.91,False),(.027,1.,False)]
        for n in joints:
            profile.extend(((n-.015,1.,False),(n-.007,1.22,True),
                            (n+.008,1.22,True),(n+.017,1.,False)))
        profile.extend(((height-.09,.86,False),(height-.013,.65,False)))
        rings = []
        for h, collar, _ in profile:
            c = stem_center(idx,h)
            r = radius*(1.-.62*h/height)*collar
            rings.append([vertex(c+Vector((r*math.cos(math.tau*k/6),
                                           r*math.sin(math.tau*k/6),0.))) for k in range(6)])

        def pigment(row,k):
            if profile[row][2] or profile[row+1][2]:
                return "BambooNodeShade" if k in (0,5) else "BambooNode"
            return "BambooCulmShade" if k in (0,5) else trunk

        close(rings,vertex(stem_center(idx,0.)),vertex(stem_center(idx,height)),pigment,trunk)

    def branch_positions(joint,elbow,end):
        return [joint,elbow,end]

    def twig(path):
        axis_reference = Vector((0.,0.,1.))
        rings=[]
        for k,r in enumerate((.013,.010,.0042)):
            t = (path[min(k+1,2)]-path[max(k-1,0)]).normalized()
            u = (axis_reference-t*axis_reference.dot(t)).normalized()
            v = t.cross(u)
            rings.append([vertex(path[k] + r*(math.cos(math.tau*s/5)*u + math.sin(math.tau*s/5)*v))
                          for s in range(5)])
        close(rings,vertex(path[0]),vertex(path[-1]),lambda row,k:"BambooTwig","BambooTwig")

    def leaf(base, angle, length, rise, variant):
        axis = Vector((math.cos(angle),math.sin(angle),0.))
        tip = base + axis*length + Vector((0.,0.,rise))
        tangent = (tip-base).normalized()
        u = Vector((-axis.y,axis.x,0.))
        v = tangent.cross(u)
        points = (base,base.lerp(tip,.40)+v*.010,base.lerp(tip,.70)+v*.011)
        rings=[]
        for p,r,depth in zip(points,(.0018,.026,.014),(.0008,.006,.003),strict=True):
            rings.append([vertex(p+w*u*r+n*v*depth) for w,n in ((-1,0),(0,-.67),(1,0),(0,1))])
        # The root cap is slightly inboard and low, still inside the twig.
        cap = base-tangent*.003
        swatches = ("BambooLeafShade","BambooLeafMid","BambooLeafLight","BambooLeafFold")
        close(rings,vertex(cap),vertex(tip),lambda row,k: swatches[(k+variant)%4],
              "BambooLeafShade","BambooLeafMid")

    for idx,(column,height,mid,end) in enumerate(SPRAYS):
        path=branch_positions(stem_center(column,height),point(*mid),point(*end))
        twig(path)
        for j,(loc,turn,length,rise) in enumerate((
            (.43,-.69,.172,.094),(.59,.83,.188,.049),(.71,-.87,.189,.075),
            (.82,.55,.164,-.032),(.95,-.19,.129,.050),
        )):
            if idx%2:
                turn=-turn
            if loc < .5:
                base=path[0].lerp(path[1],loc*2)
                delta=path[1]-path[0]
            else:
                base=path[1].lerp(path[2],loc*2-1.)
                delta=path[2]-path[1]
            heading=math.atan2(delta.y,delta.x)+turn
            leaf(base,heading,length*(1.-.045*(idx%3)),rise,(idx+j)%2)

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid bamboo grove topology")
    mesh.update()
    obj=bpy.data.objects.new(NAME,mesh)
    bpy.context.collection.objects.link(obj)
    by_color={}
    for tone in dict.fromkeys(tones):
        by_color[tone]=len(mesh.materials)
        mesh.materials.append(matte(tone))
    for face,tone in zip(mesh.polygons,tones,strict=True):
        face.material_index=by_color[tone]
    return obj


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args) != 1 or Path(args[0]).suffix.lower() != ".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    output = Path(args[0]).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",
                                      use_selection=True,export_yup=True,
                                      export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Bamboo grove export failed: {output}")
    print(f"VAC_BAMBOO_GROVE_EXPORT {output}",flush=True)


if __name__ == "__main__":
    main()
