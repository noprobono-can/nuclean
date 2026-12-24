# Blend kütüphanesindeki tüm varlıkları pazarlama kampüs sahnesine dizer ve GLB dışa aktarır.
import json
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND = os.path.join(ROOT, "assets", "twin", "smr_twin_assets.blend")
CAMPUS_BLEND = os.path.join(ROOT, "assets", "twin", "smr_twin_campus.blend")
GLB = os.path.join(ROOT, "assets", "twin", "smr_twin_scene.glb")
META = os.path.join(ROOT, "assets", "twin", "smr_twin_scene.json")

ZONES = [
    {"id": "ni", "prefix": "ni_", "label": "Nükleer ada"},
    {"id": "htgr", "prefix": "htgr_", "label": "HTGR adası"},
    {"id": "micro", "prefix": "micro_", "label": "Mikro saha"},
    {"id": "tb", "prefix": "tb__", "label": "Türbin adası"},
    {"id": "cool", "prefix": "cool_", "label": "Soğutma"},
    {"id": "bop", "prefix": "bop_", "label": "Yardımcı tesisler"},
    {"id": "swyd", "prefix": "swyd__", "label": "Şalt sahası"},
    {"id": "isfsi", "prefix": "isfsi__", "label": "ISFSI"},
]


def material(name, color, rough=0.7, metal=0.04):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1)
    bsdf.inputs["Roughness"].default_value = rough
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metal
    return mat


def mesh_from_bm(name, bm):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def add_cube(name, size, loc, mat, col):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    obj = bpy.data.objects.new(name, mesh_from_bm(name, bm))
    obj.scale = size
    obj.location = loc
    if mat:
        obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_plane(name, size, loc, mat, col):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    obj = bpy.data.objects.new(name, mesh_from_bm(name, bm))
    obj.scale = (size[0], size[1], 1)
    obj.location = loc
    if mat:
        obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_cyl(name, radius, depth, loc, mat, col, segs=16):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=depth)
    obj = bpy.data.objects.new(name, mesh_from_bm(name, bm))
    obj.location = loc
    if mat:
        obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def collection_center(col):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for obj in col.objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            p = obj.matrix_world @ Vector(corner)
            mins.x, mins.y, mins.z = min(mins.x, p.x), min(mins.y, p.y), min(mins.z, p.z)
            maxs.x, maxs.y, maxs.z = max(maxs.x, p.x), max(maxs.y, p.y), max(maxs.z, p.z)
    return (mins + maxs) * 0.5


def place(src_name, loc, rot_z, prefix, dest, scale=1.0):
    src = bpy.data.collections[src_name]
    center = collection_center(src)
    rot = Matrix.Rotation(rot_z, 4, "Z")
    scl = Matrix.Scale(scale, 4)
    for obj in src.objects:
        if obj.type != "MESH":
            continue
        dup = obj.copy()
        dup.data = obj.data.copy()
        mw = obj.matrix_world.copy()
        mw.translation = mw.translation - Vector((center.x, center.y, 0.0))
        dup.matrix_world = Matrix.Translation(Vector(loc)) @ rot @ scl @ mw
        dup.name = prefix + "__" + obj.name
        dest.objects.link(dup)


def fence(prefix, x0, y0, x1, y1, mat, col, height=2.4):
    posts = []
    def edge(ax, ay, bx, by):
        length = math.hypot(bx - ax, by - ay)
        n = max(2, int(length / 4.0))
        for i in range(n + 1):
            t = i / n
            posts.append((ax + (bx - ax) * t, ay + (by - ay) * t))
        mx, my = (ax + bx) * 0.5, (ay + by) * 0.5
        rail = add_cube(prefix + "_rail_%d" % len(posts), (length, 0.06, 0.06), (mx, my, height * 0.72), mat, col)
        rail.rotation_euler[2] = math.atan2(by - ay, bx - ax)
        rail2 = add_cube(prefix + "_railb_%d" % len(posts), (length, 0.06, 0.06), (mx, my, height * 0.38), mat, col)
        rail2.rotation_euler[2] = math.atan2(by - ay, bx - ax)
    edge(x0, y0, x1, y0)
    edge(x1, y0, x1, y1)
    edge(x1, y1, x0, y1)
    edge(x0, y1, x0, y0)
    for i, (x, y) in enumerate(posts):
        add_cyl(prefix + "_post_%d" % i, 0.07, height, (x, y, height / 2.0), mat, col, 8)


def lamp(name, x, y, mat, col):
    add_cyl(name + "_p", 0.08, 7.2, (x, y, 3.6), mat, col, 8)
    add_cube(name + "_h", (0.7, 0.28, 0.16), (x + 0.25, y, 7.15), mat, col)


def build_site(col):
    grass = material("grass", (0.23, 0.34, 0.20), 0.94, 0.0)
    grass_d = material("grass_d", (0.18, 0.28, 0.16), 0.95, 0.0)
    asphalt = material("asphalt", (0.16, 0.17, 0.18), 0.86, 0.04)
    concrete = material("concrete", (0.52, 0.53, 0.51), 0.88, 0.03)
    gravel = material("site_gravel", (0.46, 0.44, 0.38), 0.93, 0.02)
    water = material("water", (0.10, 0.28, 0.36), 0.08, 0.35)
    steel = material("site_steel", (0.55, 0.58, 0.60), 0.4, 0.45)
    soil = material("soil", (0.28, 0.24, 0.18), 0.96, 0.0)

    add_plane("site__terrain", (1400, 1100), (0, 0, -0.04), grass, col)
    add_plane("site__terrain_far", (1800, 1500), (0, 0, -0.14), grass_d, col)
    add_cube("site__pad", (248, 214, 0.16), (0, -4, 0.02), gravel, col)
    add_cube("site__soil_n", (260, 18, 0.08), (0, 112, -0.01), soil, col)

    add_cube("site__road_main", (230, 8.5, 0.08), (0, -52, 0.12), asphalt, col)
    add_cube("site__road_spine", (8.5, 168, 0.08), (46, 8, 0.12), asphalt, col)
    add_cube("site__road_west", (8.0, 150, 0.08), (-78, 4, 0.12), asphalt, col)
    add_cube("site__road_north", (170, 7.5, 0.08), (-4, 62, 0.12), asphalt, col)
    add_cube("site__road_gate", (8.0, 42, 0.08), (0, -92, 0.12), asphalt, col)
    add_cube("site__line_main", (220, 0.18, 0.02), (0, -52, 0.17), concrete, col)
    add_cube("site__line_spine", (0.18, 150, 0.02), (46, 8, 0.17), concrete, col)
    add_cube("site__park", (28, 16, 0.07), (-28, -78, 0.11), asphalt, col)
    add_cube("site__walk", (3.2, 36, 0.06), (0, -78, 0.13), concrete, col)

    add_cube("site__htgr_pad", (42, 28, 0.14), (-96, 26, 0.1), concrete, col)
    add_cube("site__micro_pad", (36, 24, 0.14), (98, 26, 0.1), concrete, col)
    add_cube("site__cool_pad", (78, 32, 0.12), (-18, 80, 0.1), gravel, col)
    add_cube("site__canal", (54, 8, 0.2), (-18, 68, 0.08), water, col)

    fence("site__pa", -58, -8, 58, 58, steel, col, 2.6)
    fence("site__oca", -118, -112, 118, 108, steel, col, 2.2)

    for i, (x, y) in enumerate((
        (-40, -52), (0, -52), (40, -52), (46, -20), (46, 20), (46, 50),
        (-78, -20), (-78, 20), (-20, 62), (20, 62), (0, -88),
    )):
        lamp("site__lamp_%d" % i, x, y, steel, col)

    add_cube("site__gate_l", (0.35, 0.35, 3.4), (-4.2, -108, 1.7), steel, col)
    add_cube("site__gate_r", (0.35, 0.35, 3.4), (4.2, -108, 1.7), steel, col)
    add_cube("site__gate_beam", (8.8, 0.22, 0.22), (0, -108, 3.3), steel, col)


def plant_trees(dest):
    spots = []
    for i in range(36):
        a = (i / 36.0) * math.tau
        spots.append((math.cos(a) * 156, math.sin(a) * 136 - 4, 1.25 + (i % 4) * 0.12, a))
    for i in range(28):
        a = (i / 28.0) * math.tau
        spots.append((math.cos(a) * 188, math.sin(a) * 164 - 4, 1.45 + (i % 3) * 0.14, a + 0.2))
    for i in range(22):
        spots.append((-148 + i * 5.2, 124, 1.3 + (i % 4) * 0.08, i * 0.4))
        spots.append((-148 + i * 5.2, -136, 1.28 + (i % 3) * 0.1, i * 0.3))
        spots.append((-168, -120 + i * 10.5, 1.35, i * 0.5))
        spots.append((168, -120 + i * 10.5, 1.32, i * 0.35))
    for i, (x, y, s, rot) in enumerate(spots):
        place("tree", (x, y, 0), rot, "tree_%d" % i, dest, s)


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    campus = bpy.data.collections.new("campus")
    bpy.context.scene.collection.children.link(campus)
    site = bpy.data.collections.new("site")
    bpy.context.scene.collection.children.link(site)
    build_site(site)

    place("reactor_hall", (0, 22, 0), 0, "ni_hall", campus)
    hall_top = 6.55
    idx = 0
    for row, y in enumerate((10.5, 33.5)):
        for col_i, x in enumerate((-22.0, 0.0, 22.0)):
            place("containment", (x, y, hall_top), 0, "ni_rx%d" % idx, campus)
            idx += 1
    place("containment_flat", (-104, 26, 0), 0, "htgr_a", campus)
    place("containment_flat", (-88, 26, 0), 0, "htgr_b", campus)
    place("containment_micro", (92, 26, 0), 0, "micro_a", campus)
    place("containment_micro", (104, 26, 0), 0, "micro_b", campus)
    place("turbine_hall", (0, -28, 0), 0, "tb", campus)
    place("cooling_tower", (-36, 80, 0), 0, "cool_a", campus)
    place("cooling_tower", (-8, 80, 0), 0, "cool_b", campus, 0.94)
    place("dry_cooler", (52, 80, 0), 0, "cool_dry", campus)
    place("control", (64, 18, 0), 0, "bop_control", campus)
    place("fuel", (-68, 14, 0), 0, "bop_fuel", campus)
    place("radwaste", (-68, -16, 0), 0, "bop_rw", campus)
    place("electrical", (64, -22, 0), 0, "bop_el", campus)
    place("admin", (-36, -72, 0), 0, "bop_admin", campus)
    place("warehouse", (8, -72, 0), 0, "bop_wh", campus)
    place("security", (0, -96, 0), 0, "bop_sec", campus)
    place("switchyard", (78, -78, 0), 0, "swyd", campus)
    place("isfsi", (-88, -78, 0), 0, "isfsi", campus)
    plant_trees(campus)

    for col in list(bpy.data.collections):
        if col.name not in ("campus", "site"):
            for obj in list(col.objects):
                obj.hide_set(True)
                obj.hide_render = True

    bpy.ops.object.select_all(action="DESELECT")
    for col in (campus, site):
        for obj in col.objects:
            obj.hide_set(False)
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    bpy.ops.export_scene.gltf(
        filepath=GLB,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_texcoords=True,
        export_normals=True,
        export_cameras=False,
        export_lights=False,
    )
    with open(META, "w", encoding="utf-8") as f:
        json.dump({"zones": ZONES, "assets": ZONES}, f, ensure_ascii=False, indent=2)
    bpy.ops.wm.save_as_mainfile(filepath=CAMPUS_BLEND)
    print("exported", GLB, "campus objects", len(campus.objects) + len(site.objects))


if __name__ == "__main__":
    main()
