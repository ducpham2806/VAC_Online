"""Build mature standalone VAC P2 Dưa Chuột/Dưa Leo on a small trellis.

blender -b --python-exit-code 1 --python build_cucumber.py -- OUTPUT.glb

Original crop art for CROP_08. Closed fruits hang in front on real
peduncles. The bamboo, vines, and foliage are all manually editable
geometry; no ground slab, physics, or runtime placement is included.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME="Cucumber"
UP=Vector((0,0,1))
X=Vector((1,0,0))
PALETTE={
    "TrellisBamboo":"B48B54", "TrellisBambooNode":"967542",
    "CucumberVine":"61804B", "CucumberVineNode":"7F9957",
    "CucumberLeaf":"4E774C", "CucumberLeafSun":"60854D",
    "CucumberLeafShade":"416645", "CucumberRib":"7C985C",
    "CucumberPeduncle":"6C8949", "CucumberFruit":"43734A",
    "CucumberFruitStripe":"779A55", "CucumberFruitShade":"355E40",
}
MAIN=(
    (-.206,0.,-.016),(-.264,.110,-.042),(-.294,.250,-.096),
    (-.244,.386,-.049),(-.145,.515,-.102),(-.212,.646,-.136),
    (-.111,.773,-.100),(.035,.847,-.039),(.173,.879,-.086),
    (.291,.931,-.103),(.361,.991,-.105),
)
SIDE=(
    MAIN[4],(.022,.518,-.075),(.147,.543,-.109),
    (.219,.648,-.090),(.260,.774,-.111),
)
LEAVES=(
    (0,3,(-.470,.490,-.027),.126),
    (0,4,(-.297,.584,-.207),.123),
    (0,5,(-.424,.792,-.103),.128),
    (0,7,(-.025,.969,.021),.117),
    (0,9,(.447,1.059,-.191),.115),
    (1,2,(.439,.594,-.185),.115),
    (1,4,(.425,.879,.020),.132),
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
    shader.inputs["Roughness"].default_value=.95
    return mat


def make():
    verts,faces,tones=[],[],[]

    def vertex(v):
        verts.append(tuple(v))
        return len(verts)-1

    def tri(a,b,c,tone):
        faces.append((a,b,c))
        tones.append(tone)

    def close(rings,bottom,top,paint,cap1,cap2):
        n=len(rings[0])
        for k in range(n):
            after=(k+1)%n
            tri(bottom,rings[0][after],rings[0][k],cap1)
            for row in range(len(rings)-1):
                a,b=rings[row][k],rings[row][after]
                c,d=rings[row+1][after],rings[row+1][k]
                t1,t2=paint(row,k,False),paint(row,k,True)
                if (row+k)%2:
                    tri(a,b,d,t1)
                    tri(b,c,d,t2)
                else:
                    tri(a,b,c,t1)
                    tri(a,c,d,t2)
            tri(rings[-1][k],rings[-1][after],top,cap2)

    def tube(path,radii,n,paint,base,tip,ground=False):
        fixed=(path[-1]-path[0]).normalized()
        ref=X if abs(fixed.dot(X))<.85 else UP
        rings=[]
        for k,(p,r) in enumerate(zip(path,radii,strict=True)):
            t=UP if k==0 and ground else (path[min(k+1,len(path)-1)]-path[max(k-1,0)]).normalized()
            u=(ref-t*ref.dot(t)).normalized()
            v=t.cross(u)
            rings.append([vertex(p+r*(math.cos(math.tau*s/n)*u+math.sin(math.tau*s/n)*v))
                          for s in range(n)])
        close(rings,vertex(path[0]),vertex(path[-1]),paint,base,tip)

    # Three founded stakes and three across rails with integrated narrowed
    # joins/wood-ring pigment; all rails physically penetrate the stakes.
    for i,(foot,top) in enumerate((
        ((-.410,0.,-.106),(-.415,1.052,-.124)),
        ((.411,0.,-.105),(.415,1.046,-.133)),
        ((.188,0.,-.110),(-.105,1.005,-.121)),
    )):
        a,b=point(*foot),point(*top)
        profile=(0.,.21,.235,.461,.485,.711,.735,1.)
        r=.028 if i<2 else .021
        tube([a.lerp(b,t) for t in profile],[r*sc for sc in (.97,1.08,1.08,1.04,1.04,1.01,1.01,.87)],
             8,lambda j,k,s:"TrellisBambooNode" if j in (1,3,5) else "TrellisBamboo",
             "TrellisBambooNode","TrellisBambooNode",ground=True)
    for h in (.248,.522,.771):
        p,q=point(-.447,h,-.111),point(.447,h,-.116)
        tube([p.lerp(q,t) for t in (0.,.10,.125,.50,.81,.835,1.)],
             [.020,.021,.021,.019,.020,.020,.018],7,
             lambda j,k,s:"TrellisBambooNode" if j in (1,4) else "TrellisBamboo",
             "TrellisBambooNode","TrellisBambooNode")

    vine_paths=([point(*v) for v in MAIN],[point(*v) for v in SIDE])
    for v,path in enumerate(vine_paths):
        radius=[.0135-.0044*k/(len(path)-1) for k in range(len(path))]
        tube(path,radius,7,lambda j,k,s:"CucumberVineNode" if (j+k)%7==0 else "CucumberVine",
             "CucumberVine","CucumberVineNode",ground=v==0)

    cross=((-1,0),(-.56,-.54),(0,-.69),(.56,-.54),(1,0),(.15,.67),
           (.075,1.),(0,1.18),(-.075,1.),(-.15,.67))
    for i,(vine,j,destination,width) in enumerate(LEAVES):
        base,end=vine_paths[vine][j],point(*destination)
        tangent=(end-base).normalized()
        # Choose the upper-front surface normal from stage space, which
        # keeps the broad angular cucumber blades readable at +Z.
        facing=Vector((0.,-.88,.48))
        side=facing.cross(tangent).normalized()
        normal=tangent.cross(side)
        rings=[]
        for row,(t,w,d) in enumerate((
            (0.,.006,.0035),(.20,.009,.004),(.40,.017,.004),(.52,width,.007),
            (.66,.77*width,.007),(.79,.64*width,.0055),(.91,.42*width,.004),
        )):
            p=base.lerp(end,t)+normal*(.019*math.sin(math.pi*t))
            points=[]
            for k,(u,v) in enumerate(cross):
                shoulder=.043*abs(u)**1.27 if row==3 else (.012*abs(u) if row==4 else 0.)
                wave=.006*abs(u)*math.sin((row+k+i*.71)*2.4) if row>=3 else 0.
                points.append(vertex(p+side*(u*w)+normal*(v*d+wave)-tangent*shoulder))
            rings.append(points)

        def leaf_color(row,k,second):
            if row<=1:
                return "CucumberVine"
            if k in (6,7):
                return "CucumberRib"
            if k<=3:
                return "CucumberLeafShade"
            return "CucumberLeafSun" if (row+k+i+int(second))%4==0 else "CucumberLeaf"
        close(rings,vertex(base-tangent*.002),vertex(end),leaf_color,"CucumberVine","CucumberLeaf")

    for i,(v,k,crook,tip,length,radius) in enumerate((
        (0,6,(-.147,.755,.002),(-.172,.728,.101),.252,.048),
        (1,3,(.226,.668,.012),(.230,.649,.120),.219,.043),
    )):
        attach=vine_paths[v][k]; bent=point(*crook); stem_tip=point(*tip)
        tube((attach,bent,stem_tip),(.0085,.0085,.0068),6,
             lambda j,k,s:"CucumberPeduncle","CucumberPeduncle","CucumberPeduncle")
        curve=Vector((.035 if i==0 else -.019,-.036 if i==0 else -.023,0.))
        down=-UP
        profile=((0.,.31),(.07,.66),(.15,.88),(.25,.98),(.36,1.),(.47,.98),
                 (.59,.96),(.69,.92),(.79,.88),(.88,.77),(.96,.54))
        rings=[]
        for row,(t,r) in enumerate(profile):
            p=stem_tip+down*(t*length)+curve*(.53*t+.47*math.sin(t*math.pi*.7))
            axis=(down*length+curve*(.53+.47*math.pi*.7*math.cos(t*math.pi*.7))).normalized()
            u=(X-axis*X.dot(axis)).normalized()
            v=axis.cross(u)
            points=[]
            for facet in range(16):
                angle=math.tau*facet/16
                graft=1.+(.019 if facet in (2,6,10,14) else -.009)*math.sin(math.pi*t)
                points.append(vertex(p+radius*r*graft*(math.cos(angle)*u+.87*math.sin(angle)*v)))
            rings.append(points)
        end=stem_tip+down*length+curve*(.53+.47*math.sin(math.pi*.7))
        close(rings,vertex(stem_tip+UP*.006),vertex(end),
              lambda row,k,s:"CucumberFruitStripe" if k in (2,6,10,14) and row>=1 else (
                  "CucumberFruitShade" if k in (3,7,11,15) else "CucumberFruit"),
              "CucumberFruitShade","CucumberFruit")

    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid cucumber trellis topology")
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
        raise RuntimeError(f"Cucumber GLB export failed: {output}")
    print(f"VAC_CUCUMBER_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
