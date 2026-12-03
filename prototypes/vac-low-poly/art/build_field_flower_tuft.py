"""Build a standalone cream-flowered field-border tuft for VAC P2.

blender -b --python-exit-code 1 --python build_field_flower_tuft.py -- OUTPUT.glb

Three decorative wildflower silhouettes share a rooted base, without
declaring a crop species or changing a scene. Flowers, leaves, and
pointed petals are original solid geometry, not texture cards.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME = "FieldFlowerTuft"
PALETTE = {
    "FieldStem": "637847",
    "FieldStemLight": "77874D",
    "FieldLeaf": "607E50",
    "FieldLeafShade": "4E6C47",
    "PetalCream": "EADABA",
    "PetalWarm": "DECBA7",
    "FlowerHoney": "D4A14D",
    "FlowerHoneyShade": "BB8846",
}
# Each stem bends from the grounded common footprint to a cup centre.
# Coordinates here use the reviewed Godot convention X, Y-up, +Z front.
STEMS = (
    ((-.008,0.,.000),(-.039,.110,.008),(-.097,.239,.040),(-.154,.359,.045),(-.178,.394,.048)),
    ((.000,0.,-.006),(-.002,.126,-.035),(.005,.258,-.063),(.006,.405,-.106),(.006,.488,-.111)),
    ((.008,0.,.002),(.064,.108,.026),(.119,.235,.059),(.166,.353,.103),(.180,.426,.112)),
)
HEADS = (
    ((-.23,1.,.31),.98,.13),
    ((.05,1.,.23),1.08,.40),
    ((.23,1.,.34),.93,.28),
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
    verts,faces,tones = [],[],[]

    def vertex(v):
        verts.append(tuple(v))
        return len(verts)-1

    def tri(a,b,c,tone):
        faces.append((a,b,c))
        tones.append(tone)

    def shape(rings, root, tip, paint, cap1, cap2):
        n = len(rings[0])
        for k in range(n):
            k2=(k+1)%n
            tri(root,rings[0][k2],rings[0][k],cap1)
            for row in range(len(rings)-1):
                a,b = rings[row][k],rings[row][k2]
                c,d = rings[row+1][k2],rings[row+1][k]
                tone=paint(row,k)
                tri(a,b,c,tone)
                tri(a,c,d,tone)
            tri(rings[-1][k],rings[-1][k2],tip,cap2)

    def lathe_row(centre,u,v,radius,n,angle=0.):
        return [vertex(centre+radius*(u*math.cos(math.tau*k/n+angle)+v*math.sin(math.tau*k/n+angle)))
                for k in range(n)]

    def blade(base,tip,n,wide,thickness,lift,colors):
        tangent=(tip-base).normalized()
        u=n.cross(tangent).normalized()
        v=tangent.cross(u)
        rings=[]
        for t,w,d,h in ((0.,.16,.22,0.),(.42,1.,1.,1.),(.74,.63,.56,.87)):
            centre=base.lerp(tip,t)+h*lift*v
            rings.append([vertex(centre+u*wide*w*x+v*thickness*d*z)
                          for x,z in ((-1,0),(0,-.64),(1,0),(0,1))])
        shape(rings,vertex(base-.002*tangent),vertex(tip),
              lambda row,k: colors[0] if k>=2 else colors[1],colors[1],colors[0])

    for idx,(coordinates,(orientation,size,phase)) in enumerate(zip(STEMS,HEADS,strict=True)):
        path=[point(*p) for p in coordinates]
        x=Vector((1.,0.,0.))
        flat=Vector((0.,1.,0.))
        rings=[lathe_row(p,x,flat,r,7) for p,r in zip(path,(.011,.010,.008,.0065,.006),strict=True)]
        n=point(*orientation).normalized()
        centre=path[-1]
        shape(rings,vertex(path[0]),vertex(centre+.004*n),
              lambda row,k:"FieldStemLight" if k in (0,1,2) else "FieldStem",
              "FieldStem","FieldStemLight")

        # Two smaller jade leaves on different tiers of each stem.
        for leaf_index,(row,t,turn,length,rise) in enumerate(((1,.38,-.98,.118,.068),(2,.36,1.17,.102,.031))):
            base=path[row].lerp(path[row+1],t)
            dx=path[row+1]-path[row]
            heading=math.atan2(dx.y,dx.x)+turn+(idx-1)*.48
            direction=Vector((math.cos(heading),math.sin(heading),0.))
            tip=base+direction*length+Vector((0.,0.,rise))
            blade(base,tip,Vector((0.,0.,1.)),.0195-.002*leaf_index,.004,.010,
                  ("FieldLeaf","FieldLeafShade"))

        # The flaring closed lower cup shares the honey disk's shell,
        # covers the stem tip, and reaches into the cream petal bases.
        u=(x-n*x.dot(n)).normalized()
        v=n.cross(u)
        rings=[lathe_row(centre+n*h,u,v,r*size,12,phase)
               for h,r in ((-.019,.017),(-.011,.031),(-.003,.039),(.007,.036),(.012,.027))]
        shape(rings,vertex(centre-.024*n),vertex(centre+.015*n),
              lambda row,k: "FieldStemLight" if row==0 else (
                  "FlowerHoneyShade" if row==1 or (row==2 and k%4 in (0,1)) else "FlowerHoney"),
              "FieldStem","FlowerHoney")
        for k in range(6):
            a=math.tau*k/6+phase
            radial=math.cos(a)*u+math.sin(a)*v
            base=centre+radial*(.0235*size)-n*.004
            reach=(.102+(.003,.008,-.001,.003,-.004,.001)[k])*size
            tip=centre+radial*reach+n*(.009+(.004,.002,-.002,0.,.004,-.003)[(k+idx)%6])
            blade(base,tip,n,(.024+.001*(k%3))*size,.0055,.012+.001*(k%2),
                  ("PetalCream","PetalWarm"))

    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid field flower tuft topology")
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
        raise RuntimeError(f"Field flower tuft export failed: {output}")
    print(f"VAC_FIELD_FLOWER_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
