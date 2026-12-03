"""Vac P2 Cổng: two static mesh candidates, no collision or door state.

blender --background --python-exit-code 1 --python build_estate_gate.py -- OUTPUT_DIR
The shared pivot is ground centre. Blender -Y maps to Godot +Z (front).
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "Nen": ("766450", "9F8363"),
    "Gach": ("85604D", "A36A4D"),
    "GachNhat": ("987863", "BD8460"),
    "Vua": ("B19C78", "DDC298"),
    "Go": ("644D3A", "73523A"),
    "GoPhoi": ("876D52", "A7754C"),
    "Ngoi": ("875743", "AF5E42"),
    "NgoiNhat": ("9A6E54", "C77852"),
    "NgoiSam": ("684C3D", "894733"),
}


class Geometry:
    def __init__(self):
        self.vertices, self.faces, self.keys = [], [], []

    def prism(self, top, delta, key):
        points = [Vector(point) for point in top]
        delta = Vector(delta)
        if (points[1] - points[0]).cross(points[2] - points[0]).dot(delta) > 0:
            points.reverse()
        n, start = len(points), len(self.vertices)
        self.vertices.extend(points + [point + delta for point in points])
        faces = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]
        faces += [(i, i+n, (i+1)%n+n, (i+1)%n) for i in range(n)]
        self.faces.extend(tuple(start+i for i in face) for face in faces)
        self.keys.extend([key] * len(faces))

    def block(self, pos, dims, key, yaw=0):
        x,y,z = pos
        a,b,c = (n/2 for n in dims)
        co,si = math.cos(yaw), math.sin(yaw)
        pts = [(x+u*co-v*si,y+u*si+v*co,z+c) for u,v in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        self.prism(pts, (0,0,-2*c), key)

    def timber(self, start, end, across, thickness, key):
        a,b = Vector(start),Vector(end)
        n = (b-a).normalized()
        h = Vector((1,0,0) if abs(n.x)<.9 else (0,1,0))
        u = n.cross(h).normalized()*across/2
        v = n.cross(u).normalized()*thickness/2
        self.prism([b-u-v,b+u-v,b+u+v,b-u+v], a-b, key)

    def mesh(self, name, restored):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid gate geometry")
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        slots = {}
        for key in dict.fromkeys(self.keys):
            code = PALETTE[key][int(restored)]
            rgba = [int(code[i:i+2], 16)/255 for i in (0,2,4)]
            rgba = [u/12.92 if u<=.04045 else ((u+.055)/1.055)**2.4 for u in rgba]+[1]
            mat = bpy.data.materials.new(("Moi_" if restored else "Cu_")+key)
            mat.diffuse_color = rgba
            mat.use_nodes = True
            shader = mat.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value = rgba
            shader.inputs["Roughness"].default_value = .89
            slots[key] = len(mesh.materials)
            mesh.materials.append(mat)
        for poly, key in zip(mesh.polygons, self.keys, strict=True):
            poly.material_index = slots[key]
        return obj


def posts(g, restored):
    # Two separate plinths: no sill, leaf, bars, or ground cover across the passage.
    for side in (-1,1):
        x = side*1.211
        g.block((x,0,.063),(.746,1.39,.126),"Nen")
        g.block((x,0,.147),(.606,.81,.042),"Gach")
        g.block((x,0,.254),(.486,.675,.176),"GachNhat")
        for row in range(8):
            z = .42+.143*row
            g.block((x,0,z),(.462,.56,.136),"Gach" if row%3 else "GachNhat")
            off = side*(.036 if row%2 else -.060)
            for sign in (-1,1):
                if restored or (side == -1 and row not in (1,5)) or (side == 1 and row in (0,4,6)):
                    g.block((x+off,sign*.284,z),(.012,.013,.130),"Nen")
        if restored:
            for sign in (-1,1):
                g.block((x,sign*.286,1.025),(.285,.021,.92),"Vua")
                g.block((x,sign*.300,.555),(.33,.044,.052),"GachNhat")
        else:
            lo = (.66 if side == 1 else .83)
            y = -.297
            g.prism([(x-.168,y,lo),(x+.14,y,lo+.104),(x+.12,y,1.51),(x-.155,y,1.43)],
                    (0,.025,0),"Vua")
        g.block((x,0,1.587),(.535,.633,.108),"Gach")
        g.block((x,0,1.682),(.598,.712,.092),"GachNhat")
        g.block((x,0,1.799),(.466,.49,.164),"Go")
    g.block((0,0,1.930),(2.77,.37,.223),"Go")
    if restored:
        g.block((0,-.195,1.965),(1.64,.046,.112),"GoPhoi")
        g.block((0,0,2.074),(2.86,.48,.098),"Vua")
    else:
        g.timber((-1.43,-.27,2.081),(.56,-.27,2.055),.085,.100,"GoPhoi")
        g.timber((.60,-.27,2.05),(1.10,-.28,1.913),.075,.084,"Go")
        for x,y,z,w,d,h,yaw,key in (
            (1.36,-.40,.126,.237,.20,.13,.45,"Gach"),
            (1.11,-.48,.126,.177,.22,.09,-.34,"NgoiSam"),
            (1.41,-.19,.126,.191,.14,.154,.12,"Vua"),
            (-1.29,-.47,.126,.247,.20,.105,-.27,"GachNhat"),
            (-1.45,-.385,.126,.155,.107,.075,.58,"Ngoi"),
        ):
            g.block((x,y,z+h/2),(w,d,h),key,yaw)


def roof(g, restored):
    def height(x, t):
        # Subtle upturn at the roof sides in both assets.
        return 2.095 + .525*t + .085*max(0, (abs(x)-1.21)/.34)

    slope = .638
    width = 3.12/7
    for side in (-1,1):
        for col in range(7):
            x = -1.56 + width*col
            for r in range(4):
                missing = not restored and ((side==-1 and (
                    (col in (4,5) and r in (1,2)) or (col == 6 and r in (0,1,2))
                )) or (side==1 and col==5 and r==2))
                if missing:
                    continue
                a,b = r/4,(r+1)/4
                end = x+width-.011
                y0,y1 = side*slope*(1-a),side*slope*(1-b)
                key = ("Ngoi","NgoiNhat","Ngoi","NgoiSam")[(col*3+r-(side==1))%4]
                g.prism([(x,y0,height(x,a)+.025), (end,y0,height(end,a)+.025),
                         (end,y1,height(end,b)), (x,y1,height(x,b))], (0,0,-.065), key)
        for col in range(8):
            x = min(1.552,-1.55+col*width)
            if not restored and side==-1 and col>=5:
                if col in (5,6):
                    g.timber((x,-.597,height(x,0)-.081),(x,-.067,height(x,.885)-.076),.059,.081,"Go")
                continue
            g.timber((x,side*.634,height(x,0)+.018),(x,0,height(x,1)+.014),.045,.046,"NgoiSam")
        # Broken fascia leaves a cut edge in front on the +X side.
        for start,end in ((-1.55,-1.21),(-1.21,.75 if not restored and side==-1 else 1.21),
                          (1.21,1.55)):
            if not restored and side==-1 and start>1:
                continue
            g.timber((start,side*.625,height(start,0)-.025),
                     (end,side*.625,height(end,0)-.025), .079,.095,"NgoiSam" if restored else "Go")
    for i in range(9):
        x = -1.565 + i*3.13/9
        end = x+3.13/9-.008
        if not restored and i == 7:
            continue
        g.timber((x,0,height(x,1)+.032),(end,0,height(end,1)+.032),.105,.112,
                 "NgoiSam" if i%2 else "NgoiNhat")
    for side in (-1,1):
        x = side*1.23
        if restored or side<0:
            g.prism([(x,-.528,2.073),(x,.528,2.073),(x,0,2.572)],
                    (-side*.048,0,0),"Vua")
        else:
            g.prism([(x,-.033,2.081),(x,.528,2.081),(x,0,2.572),(x,-.132,2.30)],
                    (-side*.048,0,0),"Gach")


def main():
    if "--" not in sys.argv or len(sys.argv[sys.argv.index("--")+1:])!=1:
        raise SystemExit("Usage after --: OUTPUT_DIR")
    target = Path(sys.argv[-1]).resolve()
    target.mkdir(parents=True, exist_ok=True)
    for restored, state, label in ((False,"ruined","Cong_TruocSua"),(True,"repaired","Cong_SauSua")):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        g = Geometry()
        posts(g, restored)
        roof(g, restored)
        obj = g.mesh(label, restored)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        output = target / f"gate_{state}.glb"
        result = bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB",
                                          use_selection=True, export_yup=True,
                                          export_cameras=False, export_lights=False)
        if "FINISHED" not in result or not output.is_file():
            raise RuntimeError(f"Gate export failed: {output}")
        print(f"VAC_GATE_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
