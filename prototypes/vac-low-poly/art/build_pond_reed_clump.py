"""Build a freestanding five-blade VAC P2 pond-edge grass tuft.

blender -b --python-exit-code 1 --python build_pond_reed_clump.py -- OUTPUT.glb

Five folded, tapered grass forms share a grounded visual tuft. The asset
does not contain soil, broad lotus leaves, a flower, or scene placement.
"""

import math
from pathlib import Path
import sys

import bpy


NAME = "PondReedClump"
# Each blade's rows are (Godot X, Godot Y, Godot Z, half-width), foot to
# shoulder to narrowing neck. The final entry is its pointed tip.
BLADES = (
    ("A", .50, (
        (-.004,0.,-.003,.009),(-.010,.072,-.021,.015),(-.016,.182,-.027,.020),
        (-.030,.324,-.042,.018),(-.037,.442,-.061,.011),(-.043,.512,-.079,.005),
        (-.046,.542,-.092,0.))),
    ("B", -.62, (
        (-.011,0.,.001,.009),(-.035,.074,.007,.016),(-.063,.186,.015,.024),
        (-.095,.310,.030,.021),(-.129,.398,.042,.013),(-.167,.419,.056,.006),
        (-.198,.396,.064,0.))),
    ("C", .68, (
        (.001,0.,-.0025,.009),(.033,.084,.009,.016),(.070,.204,.019,.025),
        (.113,.322,.031,.023),(.148,.392,.040,.014),(.177,.424,.045,.006),
        (.198,.419,.066,0.))),
    ("D", .16, (
        (-.002,0.,.0005,.009),(.008,.069,.030,.017),(.013,.155,.059,.022),
        (.026,.255,.083,.019),(.034,.324,.111,.012),(.045,.357,.140,.005),
        (.054,.365,.162,0.))),
    ("E", -.37, (
        (.005,0.,-.009,.009),(.017,.075,-.018,.016),(.028,.178,-.045,.022),
        (.040,.279,-.072,.019),(.056,.371,-.102,.012),(.067,.437,-.130,.005),
        (.082,.466,-.151,0.))),
)
CROSS = (
    (-1.,0.),(-.5,-.49),(0.,-.76),(.5,-.52),
    (1.,0.),(.46,.47),(0.,1.),(-.46,.50),
)
PALETTE = {
    "ReedBladeA": "71884F",
    "ReedBladeB": "74884A",
    "ReedBladeC": "668455",
    "ReedBladeD": "7A904F",
    "ReedBladeE": "68804D",
    "ReedFold": "577248",
    "ReedTip": "809453",
    "ReedFoot": "5F7545",
}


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
    vertices, faces, tones = [],[],[]
    n = len(CROSS)

    def point(x,y,z):
        vertices.append((x,-z,y))
        return len(vertices)-1

    def tri(a,b,c,tone):
        faces.append((a,b,c))
        tones.append(tone)

    for key, start_angle, profile in BLADES:
        blade = "ReedBlade"+key
        rings = []
        for row,(x,y,z,width) in enumerate(profile[:-1]):
            angle = start_angle + .09*row*math.sin(start_angle+.60)
            co,si = math.cos(angle),math.sin(angle)
            depth = .0015 + .13*width
            rings.append([point(x + u*width*co - v*depth*si,y,
                                z - u*width*si - v*depth*co) for u,v in CROSS])
        x0,y0,z0,_ = profile[0]
        x1,y1,z1,_ = profile[-1]
        bottom, pointed = point(x0,y0,z0),point(x1,y1,z1)
        for k in range(n):
            after = (k+1)%n
            tri(bottom,rings[0][after],rings[0][k],"ReedFoot")
            for row in range(len(rings)-1):
                a,b = rings[row][k],rings[row][after]
                c,d = rings[row+1][after],rings[row+1][k]
                hue1 = "ReedFoot" if row == 0 else ("ReedFold" if k in (0,1,7) else blade)
                hue2 = "ReedTip" if row == 4 and k in (3,4,5) else hue1
                tri(a,b,c,hue1)
                tri(a,c,d,hue2)
            tri(rings[-1][k],rings[-1][after],pointed,"ReedTip" if k >= 4 else blade)

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid pond reed clump topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME,mesh)
    bpy.context.collection.objects.link(obj)
    indices = {}
    for tone in dict.fromkeys(tones):
        indices[tone] = len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly,tone in zip(mesh.polygons,tones,strict=True):
        poly.material_index = indices[tone]
    return obj


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args) != 1 or Path(args[0]).suffix.lower() != ".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    output = Path(args[0]).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",
                                        use_selection=True,export_yup=True,
                                        export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Pond reed GLB export failed: {output}")
    print(f"VAC_POND_REED_EXPORT {output}",flush=True)


if __name__ == "__main__":
    main()
