"""Blender CLI: -b -P build_kitchen_firewood_bundle.py -- OUTPUT.glb [--blend FILE]."""
import argparse
import math
from pathlib import Path
import sys

import bpy


def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    color = tuple(((c / 255 + .055) / 1.055) ** 2.4 for c in rgb)
    mat.diffuse_color = (*color, 1)
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .91
    return mat


class Geometry:
    """Assemble game-space contours in a single Blender mesh."""
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.slots = []

    def ring(self, points):
        start = len(self.vertices)
        self.vertices.extend((x, -z, y) for x, y, z in points)
        return list(range(start, len(self.vertices)))

    def face(self, indices, slot):
        self.faces.append(indices)
        self.slots.append(slot)

    def bridge(self, back, front, slots):
        for i, a in enumerate(back):
            j = (i + 1) % len(back)
            self.face((a, back[j], front[j], front[i]), slots[i])

    def finish(self, root, name, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        for mat in materials:
            mesh.materials.append(mat)
        for face, slot in zip(mesh.polygons, self.slots):
            face.material_index = slot
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = root


def logs(root):
    geo = Geometry()
    # Seven-sided billet: three bark facets and broad, planar split faces.
    profile = [(-.057, -.026), (-.035, -.045), (.036, -.045), (.060, -.018),
               (.057, .017), (.018, .053), (-.050, .031)]
    placements = [(-.122, .050, -.225, .232, 0), (0, .050, -.240, .236, 0),
                  (.122, .050, -.228, .240, 0), (-.063, .140, -.233, .224, .08),
                  (.063, .144, -.222, .231, -.07)]
    for x, y, back, front, angle in placements:
        rings = []
        for z, scale in [(back, .95), (back+.003, 1), (front-.003, 1), (front, .95)]:
            points = [(x+scale*(u*math.cos(angle)-v*math.sin(angle)),
                       y+scale*(u*math.sin(angle)+v*math.cos(angle)), z)
                      for u, v in profile]
            rings.append(geo.ring(points))
        geo.face(tuple(reversed(rings[0])), 2)
        geo.bridge(rings[0], rings[1], [2]*7)
        geo.bridge(rings[1], rings[2], [0, 0, 0, 0, 1, 1, 1])
        geo.bridge(rings[2], rings[3], [2]*7)
        geo.face(rings[3], 2)
    geo.finish(root, "Logs", [material("Bark", (100, 72, 51)),
                              material("SplitWood", (156, 112, 73)),
                              material("CutEnd", (201, 160, 110))])


def bindings(root):
    geo = Geometry()
    # Convex sling around both tiers; octagonal cord section, with a flat bearing underside.
    contour = [(-.161, .005), (.161, .005), (.187, .029), (.186, .070),
               (.114, .167), (.080, .198), (-.051, .198), (-.117, .176),
               (-.184, .085), (-.186, .026)]
    for z in (-.115, .115):
        rings = []
        for i, (x, y) in enumerate(contour):
            before = contour[i-1]
            after = contour[(i+1) % len(contour)]
            # Angle bisector of the adjacent outward unit normals.
            a = math.atan2(y-before[1], x-before[0]) - math.pi/2
            b = math.atan2(after[1]-y, after[0]-x) - math.pi/2
            normal = math.atan2(math.sin(a)+math.sin(b), math.cos(a)+math.cos(b))
            points = []
            for j in range(8):
                t = math.tau*j/8
                points.append((x+.006*math.cos(t)*math.cos(normal),
                               max(0, y+.006*math.cos(t)*math.sin(normal)),
                               z+.008*math.sin(t)))
            rings.append(geo.ring(points))
        for i, ring in enumerate(rings):
            geo.bridge(rings[(i+1) % len(rings)], ring, [0]*8)
    geo.finish(root, "Bindings", [material("HempCord", (208, 177, 112))])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("KitchenFirewoodBundle", None)
    bpy.context.collection.objects.link(root)
    logs(root)
    bindings(root)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_animations=False, export_lights=False, export_cameras=False)
    if "FINISHED" not in result:
        raise RuntimeError("Firewood bundle export failed")


if __name__ == "__main__":
    main()
