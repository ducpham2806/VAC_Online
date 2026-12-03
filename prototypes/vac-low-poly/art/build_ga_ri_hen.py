"""Build the original VAC P2 static Gà Ri (ANI_01) art candidate.

blender --background --python-exit-code 1 --python build_ga_ri_hen.py -- OUTPUT_DIR
Blender -Y is the beak direction and becomes Godot +Z. The exported pivot sits
at the centre of the horizontal bounds, with the feet at Y=0 in Godot.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Vector


PALETTE = {
    "LongVangMat": "B66B41",
    "LongLung": "AA5C39",
    "LongNguc": "D49859",
    "LongCanh": "9E5638",
    "MeLong": "C38351",
    "Duoi": "754937",
    "Mao": "B45442",
    "Tich": "A4493C",
    "Mo": "D29A4C",
    "Chan": "AD7D47",
    "Mat": "3B2B23",
    "AnhMat": "D3B98B",
}


class Hen:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.materials = []

    def add(self, vertices, faces, slot):
        start = len(self.vertices)
        self.vertices.extend(Vector(v) for v in vertices)
        self.faces.extend(tuple(start+i for i in face) for face in faces)
        self.materials.extend([slot]*len(faces) if isinstance(slot, str) else slot)

    def oval(self, center, radii, material, *, sides=10, rows=5, tilt=(0,0,0)):
        """Low-poly ellipsoid with triangle poles; scale coordinates before rotation."""
        center = Vector(center)
        basis = Euler(tilt).to_matrix()

        def point(x,y,z):
            return center+basis@Vector((x*radii[0],y*radii[1],z*radii[2]))

        vertices = [point(0,0,-1)]
        for row in range(1,rows):
            phi = -math.pi/2+row*math.pi/rows
            for i in range(sides):
                theta = i*math.tau/sides
                vertices.append(point(math.cos(phi)*math.cos(theta),
                                      math.cos(phi)*math.sin(theta),math.sin(phi)))
        vertices.append(point(0,0,1))
        top = len(vertices)-1
        faces = []
        for i in range(sides):
            j = (i+1)%sides
            faces.append((0,1+j,1+i))
            for row in range(rows-2):
                a = 1+row*sides
                faces.append((a+i,a+j,a+sides+j,a+sides+i))
            a = 1+(rows-2)*sides
            faces.append((a+i,a+j,top))
        if not isinstance(material,str):
            material = [material(sum((vertices[i] for i in f),Vector())/len(f)-center)
                        for f in faces]
        self.add(vertices, faces, material)

    def prism(self, top, delta, material):
        points = [Vector(p) for p in top]
        delta = Vector(delta)
        if (points[1]-points[0]).cross(points[2]-points[0]).dot(delta)>0:
            points.reverse()
        n = len(points)
        faces = [tuple(range(n)),tuple(reversed(range(n,2*n)))]
        faces += [(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        self.add(points+[p+delta for p in points],faces,material)

    def tapered(self, start, end, radius_a, radius_b, material, sides=6):
        a,b = Vector(start),Vector(end)
        direction = (b-a).normalized()
        helper = Vector((1,0,0) if abs(direction.x)<.9 else (0,1,0))
        u = direction.cross(helper).normalized()
        v = direction.cross(u)
        ring = [u*math.cos(i*math.tau/sides)+v*math.sin(i*math.tau/sides) for i in range(sides)]
        faces = [tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        faces += [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
        self.add([a+radius_a*p for p in ring]+[b+radius_b*p for p in ring],faces,material)

    def build(self):
        # Body colour breaks follow the plumage masses rather than added textures.
        self.oval((0,.025,.430),(.236,.313,.235),
                  lambda p: "LongNguc" if p.y<-.162 or p.z<-.120 else
                  ("LongLung" if p.z>.106 and p.y>.01 else "LongVangMat"),
                  sides=13,rows=8,tilt=(-.1,0,0))
        self.oval((0,-.184,.564),(.154,.146,.198),
                  lambda p: "LongNguc" if p.y<-.026 else "LongVangMat",
                  sides=11,rows=6,tilt=(-.23,0,0))
        self.oval((0,-.247,.721),(.120,.131,.114),"LongVangMat",sides=12,rows=6)
        # Short pointed mantle feathers, held close to the body.
        for side in (-1,1):
            self.oval((side*.177,.042,.483),(.075,.210,.121),"LongCanh",
                      sides=10,rows=5,tilt=(.19,side*.24,side*.11))
            for i in range(3):
                self.oval((side*(.219-.009*i),.091+.037*i,.483-.029*i),
                          (.028,.138,.036),"MeLong" if i!=1 else "LongLung",
                          sides=7,rows=4,tilt=(.25,side*.25,side*.07))
            self.oval((side*.073,.303,.543),(.051,.139,.055),"Duoi",
                      sides=7,rows=5,tilt=(.48,side*.13,-side*.12))
        self.oval((0,.301,.572),(.078,.144,.063),"LongLung",sides=8,rows=5,tilt=(.47,0,0))

        # Low serrated comb; a modest wattle, not a long rooster comb or tail.
        self.prism([(.019,y,z) for y,z in [(-.333,.785),(-.324,.836),(-.300,.850),
                    (-.286,.828),(-.257,.864),(-.239,.831),(-.216,.852),
                    (-.201,.832),(-.172,.837),(-.159,.785)]],(-.038,0,0),"Mao")
        self.oval((0,-.345,.664),(.037,.057,.050),"Tich",sides=7,rows=5,tilt=(.21,0,0))
        # Upper beak apex and a compact lower mandible, kept warm ochre.
        self.add([(-.048,-.343,.703),(.048,-.343,.703),(0,-.356,.755),
                  (0,-.433,.698)],[(0,3,2),(3,1,2),(1,0,2),(0,1,3)],"Mo")
        self.add([(-.042,-.352,.696),(.042,-.352,.696),(0,-.357,.672),
                  (0,-.425,.696)],[(0,2,3),(3,2,1),(1,2,0),(0,3,1)],"Mo")
        for side in (-1,1):
            self.oval((side*.098,-.305,.738),(.025,.036,.033),"MeLong",sides=8,rows=5)
            self.oval((side*.115,-.312,.745),(.015,.023,.021),"Mat",sides=8,rows=5)
            self.oval((side*.126,-.318,.753),(.006,.008,.007),"AnhMat",sides=6,rows=4)
            # Two planted feet; toe geometry supports the silhouette at ground level.
            x = side*.094
            self.tapered((x,.008,.025),(x,.032,.265),.023,.029,"Chan")
            self.oval((x,.007,.022),(.033,.054,.022),"Chan",sides=7,rows=4)
            for spread in (-1,0,1):
                self.tapered((x+spread*.012,-.014,.019),(x+spread*.044,-.078+abs(spread)*.012,.012),
                             .014,.009,"Chan",5)
            self.tapered((x,.028,.022),(x+side*.028,.091,.013),.014,.008,"Chan",5)

    def object(self):
        # Centre both horizontal axes, and translate ground contact exactly to Z=0.
        lower = [min(v[i] for v in self.vertices) for i in range(3)]
        upper = [max(v[i] for v in self.vertices) for i in range(3)]
        pivot = Vector(((lower[0]+upper[0])/2,(lower[1]+upper[1])/2,lower[2]))
        mesh = bpy.data.meshes.new("GaRi_Mai")
        mesh.from_pydata([v-pivot for v in self.vertices],[],self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid hen mesh")
        mesh.update()
        obj = bpy.data.objects.new("GaRi_Mai",mesh)
        bpy.context.collection.objects.link(obj)
        slots = {}
        for name in dict.fromkeys(self.materials):
            code = PALETTE[name]
            srgb = [int(code[i:i+2],16)/255 for i in (0,2,4)]
            rgb = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb]
            mat = bpy.data.materials.new(name)
            mat.diffuse_color = (*rgb,1)
            mat.use_nodes = True
            shader = mat.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = .86
            slots[name] = len(mesh.materials)
            mesh.materials.append(mat)
        for face,name in zip(mesh.polygons,self.materials,strict=True):
            face.material_index = slots[name]
        return obj


def main():
    if "--" not in sys.argv or len(sys.argv[sys.argv.index("--")+1:])!=1:
        raise SystemExit("Usage after --: OUTPUT_DIR")
    target = Path(sys.argv[-1]).resolve()
    target.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hen = Hen()
    hen.build()
    obj = hen.object()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    output = target / "ga_ri_hen.glb"
    result = bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",
                                      use_selection=True,export_yup=True,
                                      export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Hen export failed: {output}")
    print(f"VAC_GA_RI_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
