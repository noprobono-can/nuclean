# Blender 5.2 — SMR saha dijital ikizi, dış görünüş planlama varlıkları
import math
import os

import bmesh
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets", "twin")
BLEND_OUT = os.path.join(ROOT, "assets", "twin", "smr_twin_assets.blend")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def material(name, color, rough=0.62, metal=0.06):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1)
    bsdf.inputs["Roughness"].default_value = rough
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metal
    return mat


def link(obj, col):
    col.objects.link(obj)
    return obj


def new_obj(name, mesh, mat, col, loc=(0, 0, 0)):
    obj = bpy.data.objects.new(name, mesh)
    if mat:
        obj.data.materials.append(mat)
    obj.location = loc
    return link(obj, col)


def mesh_from_bm(name, bm):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def add_cube(name, size, loc, mat, col):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    mesh = mesh_from_bm(name, bm)
    obj = new_obj(name, mesh, mat, col, loc)
    obj.scale = size
    return obj


def add_cyl(name, r1, r2, depth, loc, mat, col, segs=32):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r1, radius2=r2, depth=depth
    )
    return new_obj(name, mesh_from_bm(name, bm), mat, col, loc)


def add_uv_sphere(name, radius, loc, mat, col, segs=28, rings=16, half=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    if half:
        kill = [v for v in bm.verts if v.co.z < -0.001]
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
    return new_obj(name, mesh_from_bm(name, bm), mat, col, loc)


def add_lathe(name, profile, loc, mat, col, segs=48):
    bm = bmesh.new()
    rings = []
    for radius, z in profile:
        ring = []
        for i in range(segs):
            a = (i / segs) * math.tau
            ring.append(bm.verts.new((math.cos(a) * radius, math.sin(a) * radius, z)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(len(rings) - 1):
        for j in range(segs):
            j2 = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, mesh_from_bm(name, bm), mat, col, loc)


def collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def flat_roof(prefix, w, d, z, mat, col, parapet_mat):
    add_cube(prefix + "_roof", (w + 0.2, d + 0.2, 0.28), (0, 0, z + 0.14), mat, col)
    add_cube(prefix + "_par_n", (w + 0.55, 0.22, 0.7), (0, d / 2.0 + 0.12, z + 0.5), parapet_mat, col)
    add_cube(prefix + "_par_s", (w + 0.55, 0.22, 0.7), (0, -d / 2.0 - 0.12, z + 0.5), parapet_mat, col)
    add_cube(prefix + "_par_e", (0.22, d + 0.55, 0.7), (w / 2.0 + 0.12, 0, z + 0.5), parapet_mat, col)
    add_cube(prefix + "_par_w", (0.22, d + 0.55, 0.7), (-w / 2.0 - 0.12, 0, z + 0.5), parapet_mat, col)


def windows_box(prefix, w, d, h, glass, frame, col, floors=None):
    floors = floors or max(1, int((h - 1.6) / 3.1))
    cols_x = max(2, int(w / 3.6))
    cols_y = max(2, int(d / 3.6))
    for r in range(floors):
        z = 1.55 + r * 3.05
        if z + 0.8 > h - 0.4:
            continue
        for c in range(cols_x):
            x = -w / 2.0 + (c + 0.5) * (w / cols_x)
            add_cube("%s_ff_%d_%d" % (prefix, r, c), (1.35, 0.08, 1.55), (x, d / 2.0 + 0.03, z), frame, col)
            add_cube("%s_fg_%d_%d" % (prefix, r, c), (1.15, 0.05, 1.35), (x, d / 2.0 + 0.07, z), glass, col)
            add_cube("%s_bf_%d_%d" % (prefix, r, c), (1.35, 0.08, 1.55), (x, -d / 2.0 - 0.03, z), frame, col)
            add_cube("%s_bg_%d_%d" % (prefix, r, c), (1.15, 0.05, 1.35), (x, -d / 2.0 - 0.07, z), glass, col)
        for c in range(cols_y):
            y = -d / 2.0 + (c + 0.5) * (d / cols_y)
            add_cube("%s_rf_%d_%d" % (prefix, r, c), (0.08, 1.35, 1.55), (w / 2.0 + 0.03, y, z), frame, col)
            add_cube("%s_rg_%d_%d" % (prefix, r, c), (0.05, 1.15, 1.35), (w / 2.0 + 0.07, y, z), glass, col)
            add_cube("%s_lf_%d_%d" % (prefix, r, c), (0.08, 1.35, 1.55), (-w / 2.0 - 0.03, y, z), frame, col)
            add_cube("%s_lg_%d_%d" % (prefix, r, c), (0.05, 1.15, 1.35), (-w / 2.0 - 0.07, y, z), glass, col)


def roof_plant(prefix, w, d, z, mat, col):
    add_cube(prefix + "_hvac", (min(4.2, w * 0.22), min(2.4, d * 0.22), 1.3), (-w * 0.18, d * 0.12, z + 0.95), mat, col)
    add_cube(prefix + "_hvac2", (min(3.2, w * 0.16), min(2.0, d * 0.18), 1.05), (w * 0.2, -d * 0.1, z + 0.82), mat, col)


def build_containment(col, mats, flat=False, micro=False):
    r = 3.1 if micro else 6.2
    h = 6.4 if micro else (17.6 if flat else 13.2)
    pad = r * 2.7
    add_cube("pad", (pad, pad, 0.28), (0, 0, 0.14), mats["pad"], col)
    add_cyl("skirt", r * 1.28, r * 1.36, 1.7, (0, 0, 0.95), mats["concrete_d"], col, 48)
    for i in range(8 if not micro else 6):
        a = (i / (8 if not micro else 6)) * math.tau
        add_cube(
            "butt_%d" % i,
            (0.55 if micro else 0.85, 1.5 if micro else 2.2, 2.4 if micro else 3.4),
            (math.cos(a) * r * 1.22, math.sin(a) * r * 1.22, 1.7),
            mats["concrete_d"],
            col,
        )
    add_cyl("shell", r, r * 1.015, h, (0, 0, 1.7 + h / 2.0), mats["shell"], col, 64)
    add_cyl("band1", r * 1.025, r * 1.025, 0.32, (0, 0, 1.7 + h * 0.28), mats["band"], col, 56)
    add_cyl("band2", r * 1.025, r * 1.025, 0.32, (0, 0, 1.7 + h * 0.58), mats["band"], col, 56)
    add_cyl("band3", r * 1.025, r * 1.025, 0.32, (0, 0, 1.7 + h * 0.84), mats["band"], col, 56)
    if flat:
        add_cyl("cap", r * 1.08, r * 1.08, 0.9, (0, 0, 1.7 + h + 0.45), mats["band"], col, 48)
        add_cyl("cap_hatch", r * 0.28, r * 0.28, 0.55, (0, 0, 1.7 + h + 1.15), mats["metal"], col, 24)
        add_cube("roof_unit", (r * 0.55, r * 0.4, 0.7), (r * 0.28, 0, 1.7 + h + 1.2), mats["metal"], col)
    else:
        add_uv_sphere("dome", r * 0.99, (0, 0, 1.7 + h), mats["shell"], col, 48, 24, True)
        add_cyl("dome_ring", r * 0.72, r * 0.72, 0.18, (0, 0, 1.7 + h + r * 0.62), mats["band"], col, 40)
        add_cyl("mast", 0.08, 0.1, 2.4 if not micro else 1.4, (0, 0, 1.7 + h + r * 0.95), mats["metal"], col, 10)
    add_cube("annex", (r * 0.85, 2.4 if not micro else 1.5, 3.1 if not micro else 2.2), (r * 0.95, 0, 2.3), mats["concrete_d"], col)
    add_cube("door", (1.5, 0.12, 2.4), (r * 0.95, 1.25 if not micro else 0.8, 2.2), mats["dark"], col)
    add_cube("hatch", (1.8 if not micro else 1.1, 0.16, 2.0 if not micro else 1.3), (0, r + 0.08, 1.7 + h * 0.42), mats["metal"], col)
    if not micro:
        add_cyl("stair", 1.15, 1.15, h * 0.72, (-r * 0.95, 0.2, 1.7 + h * 0.36), mats["concrete_d"], col, 16)
        add_cube("stair_land", (2.4, 1.6, 0.16), (-r * 0.7, 0.2, 1.7 + h * 0.72), mats["band"], col)


def build_reactor_hall(col, mats):
    w, d, h = 78.0, 52.0, 6.2
    add_cube("apron", (w + 6.0, d + 6.0, 0.22), (0, 0, 0.11), mats["pad"], col)
    add_cube("hall", (w, d, h), (0, 0, h / 2.0), mats["hall"], col)
    add_cube("plinth", (w + 0.6, d + 0.6, 0.45), (0, 0, 0.22), mats["concrete_d"], col)
    flat_roof("hall", w, d, h, mats["roof_ind"], col, mats["concrete_d"])
    add_cube("pool", (w - 4.0, d - 4.0, 0.18), (0, 0, h + 0.42), mats["pool"], col)
    add_cube("pool_rim", (w - 3.2, d - 3.2, 0.22), (0, 0, h + 0.28), mats["band"], col)
    windows_box("hall", w, d, h, mats["glass"], mats["frame"], col, 1)
    for i, x in enumerate((-w / 2.0 + 3.5, w / 2.0 - 3.5)):
        add_cube("stairhouse_%d" % i, (5.2, 5.2, 3.4), (x, d / 2.0 - 3.4, h + 1.9), mats["hall"], col)
        add_cube("stairroof_%d" % i, (5.5, 5.5, 0.22), (x, d / 2.0 - 3.4, h + 3.7), mats["roof_ind"], col)
    add_cube("dock", (10.0, 4.2, 1.2), (0, -d / 2.0 - 2.0, 0.7), mats["concrete_d"], col)
    add_cube("pipe_rack", (18.0, 1.4, 0.35), (0, -d / 2.0 - 1.2, 4.6), mats["metal"], col)
    for i, x in enumerate((-6.0, 0.0, 6.0)):
        add_cyl("pipe_%d" % i, 0.28, 0.28, 16.0, (x, -d / 2.0 - 1.2, 4.6), mats["band"], col, 12)
    for obj in col.objects:
        if obj.name.startswith("pipe_"):
            obj.rotation_euler[0] = math.pi / 2.0


def build_cooling_tower(col, mats):
    h, r_base, r_throat, r_top = 32.0, 10.2, 5.5, 6.3
    y_throat = h * 0.72
    profile = []
    for i in range(33):
        z = (i / 32.0) * h
        if z <= y_throat:
            u = (y_throat - z) / y_throat
            radius = r_throat + (r_base - r_throat) * (u ** 1.65)
        else:
            v = (z - y_throat) / (h - y_throat)
            radius = r_throat + (r_top - r_throat) * v
        profile.append((radius, z))
    add_cyl("basin", r_base * 1.28, r_base * 1.32, 1.3, (0, 0, 0.65), mats["concrete_d"], col, 48)
    add_cyl("water", r_base * 1.12, r_base * 1.12, 0.18, (0, 0, 1.22), mats["pool"], col, 40)
    add_lathe("tower", profile, (0, 0, 1.3), mats["tower"], col, 56)
    add_cyl("rim", r_top + 0.22, r_top + 0.22, 0.42, (0, 0, h + 1.45), mats["band"], col, 48)
    add_cyl("inlet", r_base * 1.04, r_base * 1.04, 2.4, (0, 0, 2.5), mats["concrete_d"], col, 40)
    for i in range(16):
        a = (i / 16.0) * math.tau
        add_cyl("col_%d" % i, 0.28, 0.32, 2.6, (math.cos(a) * r_base * 0.98, math.sin(a) * r_base * 0.98, 2.5), mats["concrete_d"], col, 8)


def build_dry_cooler(col, mats):
    add_cube("pad", (46, 18, 0.28), (0, 0, 0.14), mats["pad"], col)
    add_cube("frame_n", (45.2, 0.28, 0.28), (0, 8.4, 4.3), mats["metal"], col)
    add_cube("frame_s", (45.2, 0.28, 0.28), (0, -8.4, 4.3), mats["metal"], col)
    add_cyl("header", 0.32, 0.32, 42.0, (0, 0, 1.15), mats["band"], col, 12)
    for obj in col.objects:
        if obj.name == "header":
            obj.rotation_euler[1] = math.pi / 2.0
    for r in range(2):
        for c in range(4):
            x = -16.5 + c * 11.0
            y = -4.2 + r * 8.4
            add_cube("bank_%d_%d" % (r, c), (8.6, 6.4, 3.4), (x, y, 2.15), mats["metal"], col)
            add_cube("fin_%d_%d" % (r, c), (8.2, 0.12, 2.8), (x, y + 3.15, 2.15), mats["band"], col)
            add_cyl("cowl_%d_%d" % (r, c), 2.05, 2.15, 0.55, (x, y, 4.05), mats["dark"], col, 20)
            add_cyl("fan_%d_%d" % (r, c), 1.75, 1.75, 0.12, (x, y, 4.28), mats["band"], col, 18)
            for k, dx in enumerate((-3.6, 3.6)):
                add_cube("leg_%d_%d_%d" % (r, c, k), (0.22, 0.22, 1.1), (x + dx, y, 0.7), mats["metal"], col)


def build_turbine(col, mats):
    w, d, h = 42.0, 22.0, 13.2
    add_cube("apron", (w + 8.0, d + 8.0, 0.2), (0, 0, 0.1), mats["pad"], col)
    add_cube("hall", (w, d, h), (0, 0, h / 2.0), mats["turbine"], col)
    add_cube("plinth", (w + 0.5, d + 0.5, 0.4), (0, 0, 0.2), mats["concrete_d"], col)
    flat_roof("tb", w, d, h, mats["roof_tb"], col, mats["turbine_d"])
    add_cube("monitor", (w * 0.42, 3.2, 1.8), (0, 0, h + 1.15), mats["turbine_d"], col)
    add_cube("monitor_glass", (w * 0.38, 3.0, 0.9), (0, 0, h + 1.2), mats["glass"], col)
    add_cyl("stack", 1.15, 1.55, 20.0, (w / 2.0 - 4.0, -d / 2.0 + 3.2, 16.4), mats["tower"], col, 20)
    add_cyl("stack_band", 1.35, 1.35, 0.4, (w / 2.0 - 4.0, -d / 2.0 + 3.2, 24.6), mats["band"], col, 16)
    add_cube("annex", (12.0, 6.0, 6.4), (-9.0, d / 2.0 + 3.2, 3.2), mats["turbine_d"], col)
    flat_roof("anx", 12.0, 6.0, 6.4, mats["roof_tb"], col, mats["turbine_d"])
    windows_box("tb", w, d, h, mats["glass"], mats["frame"], col, 2)
    add_cube("crane", (w - 2.0, 0.35, 0.45), (0, 0, h - 1.1), mats["metal"], col)
    for i, x in enumerate((-12.0, 0.0, 12.0)):
        add_cube("xfmr_%d" % i, (3.4, 2.4, 2.8), (x, -d / 2.0 - 3.4, 1.6), mats["metal"], col)


def build_building(col, mats, w, d, h, wall, roof, glazed=True, industrial=False):
    add_cube("apron", (w + 4.0, d + 4.0, 0.16), (0, 0, 0.08), mats["pad"], col)
    add_cube("body", (w, d, h), (0, 0, h / 2.0), wall, col)
    add_cube("plinth", (w + 0.35, d + 0.35, 0.4), (0, 0, 0.2), mats["concrete_d"], col)
    flat_roof("b", w, d, h, roof, col, mats["concrete_d"])
    roof_plant("b", w, d, h + 0.28, mats["metal"], col)
    if glazed:
        windows_box("b", w, d, h, mats["glass"], mats["frame"], col)
        add_cube("canopy", (4.6, 2.2, 0.16), (0, d / 2.0 + 1.15, 3.15), mats["band"], col)
        add_cube("door", (2.2, 0.1, 2.7), (0, d / 2.0 + 0.05, 1.4), mats["dark"], col)
        add_cube("entry", (3.4, 0.18, 3.3), (0, d / 2.0 + 0.08, 1.7), mats["frame"], col)
    else:
        add_cube("door", (3.4 if industrial else 2.4, 0.12, 3.4 if industrial else 2.6), (0, d / 2.0 + 0.05, 1.8), mats["dark"], col)
        add_cube("dock", (6.5, 2.4, 1.05), (0, d / 2.0 + 1.2, 0.55), mats["concrete_d"], col)
        if industrial:
            add_cube("vent", (1.4, 1.4, 1.6), (w * 0.28, 0, h + 1.1), mats["metal"], col)


def build_switchyard(col, mats):
    add_cube("pad", (40, 20, 0.22), (0, 0, 0.11), mats["gravel"], col)
    add_cube("kiosk", (4.2, 3.2, 3.0), (-16.5, 6.5, 1.6), mats["control"], col)
    for i in range(3):
        x = -10 + i * 11
        add_cube("xfmr_%d" % i, (5.6, 3.8, 3.8), (x, 1.4, 2.1), mats["metal"], col)
        add_cube("rad_%d" % i, (1.1, 3.2, 2.7), (x - 3.3, 1.4, 1.6), mats["concrete_d"], col)
        add_cube("radb_%d" % i, (1.1, 3.2, 2.7), (x + 3.3, 1.4, 1.6), mats["concrete_d"], col)
        for b in range(3):
            add_cyl("bush_%d_%d" % (i, b), 0.16, 0.22, 1.3, (x - 1.4 + b * 1.4, 1.4, 4.55), mats["cask"], col, 10)
        add_cyl("post_a_%d" % i, 0.16, 0.18, 12.0, (x - 2.6, -6.0, 6.1), mats["band"], col, 8)
        add_cyl("post_b_%d" % i, 0.16, 0.18, 12.0, (x + 2.6, -6.0, 6.1), mats["band"], col, 8)
        add_cube("beam_%d" % i, (5.8, 0.18, 0.18), (x, -6.0, 11.9), mats["band"], col)
        for b in range(3):
            add_cyl("ins_%d_%d" % (i, b), 0.12, 0.16, 0.9, (x - 1.5 + b * 1.5, -6.0, 11.3), mats["cask"], col, 8)
        add_cube("bus_%d" % i, (8.5, 0.08, 0.08), (x, -6.0, 10.6), mats["metal"], col)
    add_cube("fence_n", (39.2, 0.08, 2.2), (0, 9.6, 1.2), mats["band"], col)
    add_cube("fence_s", (39.2, 0.08, 2.2), (0, -9.6, 1.2), mats["band"], col)


def build_isfsi(col, mats):
    add_cube("pad", (28, 20, 0.32), (0, 0, 0.16), mats["pad"], col)
    for r in range(2):
        for c in range(4):
            x = -9 + c * 6
            y = -4.2 + r * 8.4
            add_cyl("cask_%d_%d" % (r, c), 1.42, 1.55, 4.4, (x, y, 2.5), mats["cask"], col, 20)
            add_cyl("lid_%d_%d" % (r, c), 1.68, 1.68, 0.34, (x, y, 4.85), mats["concrete_d"], col, 20)
            add_cyl("base_%d_%d" % (r, c), 1.85, 1.85, 0.28, (x, y, 0.42), mats["concrete_d"], col, 16)
            for f in range(8):
                a = (f / 8.0) * math.tau
                add_cube("fin_%d_%d_%d" % (r, c, f), (0.12, 0.55, 3.4), (x + math.cos(a) * 1.62, y + math.sin(a) * 1.62, 2.5), mats["band"], col)
    add_cube("fence_n", (27.2, 0.08, 2.4), (0, 9.6, 1.3), mats["band"], col)
    add_cube("fence_s", (27.2, 0.08, 2.4), (0, -9.6, 1.3), mats["band"], col)


def build_tree(col, mats):
    add_cyl("trunk", 0.22, 0.36, 2.6, (0, 0, 1.3), mats["bark"], col, 10)
    add_uv_sphere("crown", 2.15, (0, 0, 4.15), mats["leaf"], col, 14, 10, False)
    add_uv_sphere("crown_b", 1.55, (0.85, 0.35, 3.55), mats["leaf_d"], col, 12, 8, False)
    add_uv_sphere("crown_c", 1.35, (-0.7, -0.45, 3.7), mats["leaf"], col, 12, 8, False)


def export_collection(col, path):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_texcoords=True,
        export_normals=True,
        export_cameras=False,
        export_lights=False,
    )


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    reset()
    mats = {
        "shell": material("shell", (0.78, 0.81, 0.83), 0.42, 0.18),
        "band": material("band", (0.62, 0.66, 0.68), 0.38, 0.28),
        "concrete_d": material("concrete_d", (0.50, 0.52, 0.53), 0.84, 0.04),
        "hall": material("hall", (0.70, 0.74, 0.76), 0.66, 0.08),
        "pool": material("pool", (0.12, 0.38, 0.48), 0.08, 0.42),
        "tower": material("tower", (0.86, 0.89, 0.90), 0.7, 0.04),
        "metal": material("metal", (0.42, 0.48, 0.50), 0.36, 0.55),
        "pad": material("pad", (0.55, 0.54, 0.50), 0.9, 0.03),
        "gravel": material("gravel", (0.48, 0.46, 0.40), 0.94, 0.02),
        "turbine": material("turbine", (0.46, 0.58, 0.54), 0.58, 0.12),
        "turbine_d": material("turbine_d", (0.36, 0.48, 0.44), 0.62, 0.1),
        "roof_tb": material("roof_tb", (0.32, 0.40, 0.38), 0.48, 0.28),
        "roof_ind": material("roof_ind", (0.38, 0.40, 0.41), 0.55, 0.18),
        "admin": material("admin", (0.74, 0.70, 0.58), 0.68, 0.05),
        "roof_admin": material("roof_admin", (0.34, 0.35, 0.34), 0.52, 0.16),
        "fuel": material("fuel", (0.50, 0.42, 0.58), 0.64, 0.08),
        "roof_fuel": material("roof_fuel", (0.36, 0.32, 0.42), 0.5, 0.16),
        "control": material("control", (0.40, 0.54, 0.62), 0.6, 0.08),
        "glass": material("glass", (0.42, 0.62, 0.72), 0.08, 0.55),
        "frame": material("frame", (0.22, 0.25, 0.27), 0.4, 0.35),
        "dark": material("dark", (0.12, 0.14, 0.16), 0.42, 0.22),
        "cask": material("cask", (0.68, 0.66, 0.60), 0.62, 0.12),
        "bark": material("bark", (0.30, 0.22, 0.15), 0.92, 0.02),
        "leaf": material("leaf", (0.18, 0.38, 0.20), 0.84, 0.02),
        "leaf_d": material("leaf_d", (0.14, 0.30, 0.16), 0.86, 0.02),
        "sec": material("sec", (0.58, 0.52, 0.38), 0.68, 0.05),
        "wh": material("wh", (0.50, 0.54, 0.46), 0.7, 0.05),
        "el": material("el", (0.60, 0.44, 0.32), 0.64, 0.08),
        "rw": material("rw", (0.44, 0.50, 0.42), 0.68, 0.05),
    }

    assets = []

    col = collection("containment")
    build_containment(col, mats, False, False)
    assets.append(("containment", col))

    col = collection("containment_flat")
    build_containment(col, mats, True, False)
    assets.append(("containment_flat", col))

    col = collection("containment_micro")
    build_containment(col, mats, True, True)
    assets.append(("containment_micro", col))

    col = collection("reactor_hall")
    build_reactor_hall(col, mats)
    assets.append(("reactor_hall", col))

    col = collection("cooling_tower")
    build_cooling_tower(col, mats)
    assets.append(("cooling_tower", col))

    col = collection("dry_cooler")
    build_dry_cooler(col, mats)
    assets.append(("dry_cooler", col))

    col = collection("turbine_hall")
    build_turbine(col, mats)
    assets.append(("turbine_hall", col))

    col = collection("admin")
    build_building(col, mats, 34, 16, 8.4, mats["admin"], mats["roof_admin"], True)
    assets.append(("admin", col))

    col = collection("control")
    build_building(col, mats, 24, 18, 11.2, mats["control"], mats["roof_admin"], True)
    assets.append(("control", col))

    col = collection("fuel")
    build_building(col, mats, 24, 22, 14.5, mats["fuel"], mats["roof_fuel"], False, True)
    assets.append(("fuel", col))

    col = collection("security")
    build_building(col, mats, 26, 14, 6.4, mats["sec"], mats["roof_admin"], True)
    assets.append(("security", col))

    col = collection("warehouse")
    build_building(col, mats, 26, 16, 7.6, mats["wh"], mats["roof_admin"], False, True)
    assets.append(("warehouse", col))

    col = collection("electrical")
    build_building(col, mats, 20, 20, 8.4, mats["el"], mats["roof_admin"], False, True)
    assets.append(("electrical", col))

    col = collection("radwaste")
    build_building(col, mats, 22, 16, 8.6, mats["rw"], mats["roof_admin"], False, True)
    assets.append(("radwaste", col))

    col = collection("switchyard")
    build_switchyard(col, mats)
    assets.append(("switchyard", col))

    col = collection("isfsi")
    build_isfsi(col, mats)
    assets.append(("isfsi", col))

    col = collection("tree")
    build_tree(col, mats)
    assets.append(("tree", col))

    for name, col in assets:
        export_collection(col, os.path.join(OUT_DIR, name + ".glb"))

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print("exported", len(assets), "assets to", OUT_DIR)


if __name__ == "__main__":
    main()
