"""Generate the original low-poly Cá Rô Đồng prop for the P2 pond."""

from math import cos, pi, sin
from pathlib import Path

import bpy


def matte(name, rgb):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = 0.85
    return material


def make_fish():
    vertices, faces, materials = [], [], []

    def patch(points, polygons, slot):
        base = len(vertices)
        vertices.extend(points)
        faces.extend(tuple(base + index for index in polygon) for polygon in polygons)
        materials.extend([slot] * len(polygons))

    rings = [(-0.39, .053, .050), (-0.24, .115, .088), (0.0, .169, .124),
             (0.23, .128, .094), (0.39, .057, .046), (0.43, .033, .030)]
    for x, width, height in rings:
        for side in range(10):
            angle = side * pi / 5
            vertices.append((x, width * cos(angle), height * sin(angle)))
    faces.append(tuple(reversed(range(10))))
    materials.append(0)
    for row in range(len(rings) - 1):
        for side in range(10):
            start = row * 10 + side
            end = row * 10 + (side + 1) % 10
            faces.append((start, end, end + 10, start + 10))
            materials.append(1 if side >= 5 else 0)
    faces.append(tuple(range(50, 60)))
    materials.append(1)

    # Raised dorsal, forked tail and paired side fins make the species silhouette.
    patch([(-.34, .012, .049), (-.64, .018, .14), (-.57, .025, .014),
           (-.65, .018, -.13), (-.35, -.012, -.05), (-.52, -.018, 0)],
          [(0, 1, 2, 5), (5, 2, 3, 4), (0, 5, 4)], 2)
    patch([(-.27, 0, .077), (-.19, 0, .155), (-.10, 0, .207), (0, 0, .187),
           (.12, 0, .158), (.20, 0, .085), (.01, 0, .096)],
          [(0, 1, 2, 6), (6, 2, 3, 4), (6, 4, 5)], 2)
    for side in (-1, 1):
        patch([(.11, side * .11, -.025), (-.14, side * .207, -.067),
               (-.01, side * .158, -.084), (.15, side * .106, -.071)],
              [(0, 1, 2), (0, 2, 3)], 2)
        center = (.269, side * .103, .044)
        patch([(center[0] + .028 * cos(i * pi / 4), center[1], center[2] + .025 * sin(i * pi / 4))
               for i in range(8)], [tuple(range(8))], 3)

    mesh = bpy.data.meshes.new("CaRoDong")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for material in [matte("VayReu", (.24, .30, .116)), matte("BungKem", (.48, .43, .24)),
                     matte("VayNau", (.17, .205, .076)), matte("MatCa", (.033, .025, .018))]:
        mesh.materials.append(material)
    for face, slot in zip(mesh.polygons, materials):
        face.material_index = slot
    fish = bpy.data.objects.new("CaRoDong", mesh)
    bpy.context.collection.objects.link(fish)
    fish.select_set(True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_fish()
    assets = Path(__file__).resolve().parents[2] / "vac-p2-godot" / "Godot-Thu-Trung-Hai-O" / "asset"
    bpy.ops.export_scene.gltf(filepath=str(assets / "ca-ro-dong.glb"), export_format="GLB", use_selection=True)


if __name__ == "__main__":
    main()
