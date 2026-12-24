# Project Pele kamuya açık taşıma kavramı: dört 20 ft konteyner, kamyon ve saha yerleşimi.
import math
import os

import bmesh
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets", "twin")
BLEND_OUT = os.path.join(OUT_DIR, "smr_mobile.blend")
GLB_OUT = os.path.join(OUT_DIR, "smr_mobile.glb")

# ISO 20 ft dış ölçü, metre
BOX_L, BOX_W, BOX_H = 6.06, 2.44, 2.59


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


def mesh_from_bm(name, bm):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def add_cube(name, size, loc, mat, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    obj = bpy.data.objects.new(name, mesh_from_bm(name, bm))
    obj.scale = size
    obj.location = loc
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_cyl(name, radius, depth, loc, mat, rot=(0, 0, 0), segs=18):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius, radius2=radius, depth=depth
    )
    obj = bpy.data.objects.new(name, mesh_from_bm(name, bm))
    obj.location = loc
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_plane(name, size, loc, mat):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    obj = bpy.data.objects.new(name, mesh_from_bm(name, bm))
    obj.scale = (size[0], size[1], 1)
    obj.location = loc
    if mat:
        obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def container(prefix, loc, mat_body, mat_rib, mat_dark, yaw=0.0):
    x, y, z = loc
    add_cube(prefix + "_body", (BOX_L, BOX_W, BOX_H), (x, y, z + BOX_H / 2.0), mat_body, (0, 0, yaw))
    add_cube(prefix + "_roof", (BOX_L + 0.04, BOX_W + 0.04, 0.06), (x, y, z + BOX_H + 0.02), mat_rib, (0, 0, yaw))
    for i in range(9):
        ox = -BOX_L / 2.0 + 0.35 + i * 0.68
        rx = x + math.cos(yaw) * ox
        ry = y + math.sin(yaw) * ox
        add_cube(prefix + "_rib_%d" % i, (0.06, BOX_W + 0.05, BOX_H - 0.12), (rx, ry, z + BOX_H / 2.0), mat_rib, (0, 0, yaw))
    for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        cx = x + math.cos(yaw) * sx * (BOX_L / 2.0 - 0.08) - math.sin(yaw) * sy * (BOX_W / 2.0 - 0.08)
        cy = y + math.sin(yaw) * sx * (BOX_L / 2.0 - 0.08) + math.cos(yaw) * sy * (BOX_W / 2.0 - 0.08)
        add_cube(prefix + "_cast_%d_%d" % (sx, sy), (0.18, 0.18, 0.18), (cx, cy, z + 0.1), mat_dark, (0, 0, yaw))
        add_cube(prefix + "_castt_%d_%d" % (sx, sy), (0.18, 0.18, 0.18), (cx, cy, z + BOX_H - 0.1), mat_dark, (0, 0, yaw))
    dx = x + math.cos(yaw) * (BOX_L / 2.0 + 0.03)
    dy = y + math.sin(yaw) * (BOX_L / 2.0 + 0.03)
    add_cube(prefix + "_door", (0.06, BOX_W - 0.16, BOX_H - 0.18), (dx, dy, z + BOX_H / 2.0), mat_dark, (0, 0, yaw))


def wheel(prefix, x, y, mat_tire, mat_hub, yaw=0.0):
    rot = (math.pi / 2.0, 0.0, yaw)
    add_cyl(prefix + "_tire", 0.52, 0.36, (x, y, 0.52), mat_tire, rot, 18)
    add_cyl(prefix + "_hub", 0.22, 0.38, (x, y, 0.52), mat_hub, rot, 12)


def truck(prefix, loc, mats, yaw=0.0, loaded=True):
    x, y, z = loc
    c, s = math.cos(yaw), math.sin(yaw)

    def at(dx, dy, dz):
        return (x + c * dx - s * dy, y + s * dx + c * dy, z + dz)

    add_cube(prefix + "_chassis", (7.4, 1.05, 0.28), at(0.2, 0, 0.78), mats["frame"], (0, 0, yaw))
    add_cube(prefix + "_cab", (2.15, 2.35, 1.85), at(2.55, 0, 1.85), mats["cab"], (0, 0, yaw))
    add_cube(prefix + "_roof", (2.05, 2.22, 0.12), at(2.5, 0, 2.82), mats["cab"], (0, 0, yaw))
    add_cube(prefix + "_hood", (1.35, 2.15, 0.85), at(4.15, 0, 1.35), mats["cab"], (0, 0, yaw))
    add_cube(prefix + "_grille", (0.08, 1.7, 0.55), at(4.82, 0, 1.28), mats["dark"], (0, 0, yaw))
    add_cube(prefix + "_glass", (0.08, 2.05, 0.85), at(3.55, 0, 2.15), mats["glass"], (0, 0, yaw))
    add_cube(prefix + "_glass_l", (1.15, 0.06, 0.62), at(2.45, -1.16, 2.18), mats["glass"], (0, 0, yaw))
    add_cube(prefix + "_glass_r", (1.15, 0.06, 0.62), at(2.45, 1.16, 2.18), mats["glass"], (0, 0, yaw))
    add_cube(prefix + "_lamp_l", (0.12, 0.28, 0.18), at(4.78, -0.78, 1.18), mats["lamp"], (0, 0, yaw))
    add_cube(prefix + "_lamp_r", (0.12, 0.28, 0.18), at(4.78, 0.78, 1.18), mats["lamp"], (0, 0, yaw))
    add_cube(prefix + "_stack", (0.12, 0.12, 1.15), at(1.55, -1.05, 2.55), mats["frame"], (0, 0, yaw))
    add_cube(prefix + "_bumper", (0.22, 2.4, 0.32), at(4.85, 0, 0.72), mats["frame"], (0, 0, yaw))
    add_cube(prefix + "_bed", (7.6, 2.5, 0.16), at(-2.4, 0, 1.12), mats["frame"], (0, 0, yaw))
    add_cube(prefix + "_rail_l", (7.4, 0.08, 0.22), at(-2.4, -1.22, 1.28), mats["frame"], (0, 0, yaw))
    add_cube(prefix + "_rail_r", (7.4, 0.08, 0.22), at(-2.4, 1.22, 1.28), mats["frame"], (0, 0, yaw))
    for i, dx in enumerate((3.3, 1.5, -1.3, -3.3, -5.1)):
        for side, dy in enumerate((-1.15, 1.15)):
            px, py, pz = at(dx, dy, 0)
            wheel(prefix + "_w_%d_%d" % (i, side), px, py, mats["tire"], mats["hub"], yaw)
    if loaded:
        container(prefix + "_box", at(-2.35, 0, 1.22), mats["box"], mats["rib"], mats["dark"], yaw)


def build_site(mats):
    add_plane("ground_terrain", (220, 160), (0, 0, -0.04), mats["dirt"])
    add_cube("ground_road", (160, 8.5, 0.08), (-10, -18, 0.02), mats["road"])
    add_cube("ground_pad", (28, 18, 0.12), (18, 10, 0.04), mats["gravel"])
    add_cube("ground_berm_n", (30, 1.4, 1.6), (18, 19.2, 0.8), mats["berm"])
    add_cube("ground_berm_s", (30, 1.4, 1.6), (18, 0.8, 0.8), mats["berm"])
    add_cube("ground_berm_e", (1.4, 18, 1.6), (32.2, 10, 0.8), mats["berm"])
    add_cube("site_shelter", (6.5, 4.2, 2.8), (34, -6, 1.4), mats["shelter"])
    add_cube("site_shelter_roof", (6.9, 4.6, 0.16), (34, -6, 2.9), mats["rib"])
    add_cube("site_switch", (3.2, 2.2, 2.2), (28, -6, 1.15), mats["switch"])
    add_cube("site_load", (2.4, 1.6, 1.5), (34, -1.2, 0.8), mats["load"])
    for i, (tx, ty) in enumerate(((-48, -32), (-22, -34), (8, -36), (46, -30), (52, 6), (48, 24), (-40, 22), (-8, 28))):
        add_cyl("site_trunk_%d" % i, 0.18, 2.4, (tx, ty, 1.2), mats["trunk"], segs=8)
        add_cyl("site_crown_%d" % i, 1.7, 2.6, (tx, ty, 3.2), mats["leaf"], segs=10)


def build_convoy(mats):
    for i in range(4):
        truck("convoy_%d" % i, (-36 + i * 16.5, -18, 0), mats, 0.0)


def build_parked(mats):
    for i in range(4):
        truck("park_%d" % i, (-28 + i * 16.5, -18, 0), mats, 0.0, False)


def build_placed(mats):
    spots = (
        ("placed_rx", (12.2, 13.2, 0.12), mats["rx"]),
        ("placed_pwr", (20.0, 13.2, 0.12), mats["pwr"]),
        ("placed_ctrl", (12.2, 7.0, 0.12), mats["ctrl"]),
        ("placed_aux", (20.0, 7.0, 0.12), mats["aux"]),
    )
    for name, loc, mat in spots:
        container(name, loc, mat, mats["rib"], mats["dark"], 0.0)
    add_cube("placed_fan_a", (1.4, 1.4, 0.35), (18.6, 7.0, 2.95), mats["dark"])
    add_cube("placed_fan_b", (1.4, 1.4, 0.35), (21.4, 7.0, 2.95), mats["dark"])
    add_cube("link_cable_a", (8.5, 0.22, 0.14), (24.2, 4.2, 0.28), mats["cable"])
    add_cube("link_cable_b", (0.22, 8.2, 0.14), (28.0, 0.2, 0.28), mats["cable"])
    add_cube("link_cable_c", (5.4, 0.22, 0.14), (31.0, -3.8, 0.28), mats["cable"])


def export_glb():
    bpy.ops.object.select_all(action="SELECT")
    for obj in bpy.context.scene.objects:
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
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
        "dirt": material("dirt", (0.42, 0.36, 0.26), 0.95, 0.0),
        "road": material("road", (0.18, 0.18, 0.17), 0.9, 0.02),
        "gravel": material("gravel", (0.46, 0.43, 0.36), 0.92, 0.02),
        "berm": material("berm", (0.40, 0.36, 0.28), 0.94, 0.0),
        "cab": material("cab", (0.28, 0.32, 0.22), 0.55, 0.18),
        "frame": material("frame", (0.16, 0.17, 0.16), 0.48, 0.35),
        "tire": material("tire", (0.06, 0.06, 0.06), 0.86, 0.04),
        "hub": material("hub", (0.35, 0.36, 0.34), 0.4, 0.45),
        "glass": material("glass", (0.35, 0.48, 0.55), 0.08, 0.4),
        "lamp": material("lamp", (0.86, 0.82, 0.62), 0.28, 0.15),
        "trunk": material("trunk", (0.28, 0.2, 0.12), 0.9, 0.0),
        "leaf": material("leaf", (0.22, 0.34, 0.18), 0.88, 0.0),
        "box": material("box", (0.33, 0.36, 0.26), 0.58, 0.16),
        "rib": material("rib", (0.26, 0.29, 0.21), 0.5, 0.22),
        "dark": material("dark", (0.12, 0.13, 0.12), 0.45, 0.25),
        "rx": material("rx", (0.38, 0.40, 0.30), 0.55, 0.14),
        "pwr": material("pwr", (0.34, 0.38, 0.32), 0.55, 0.14),
        "ctrl": material("ctrl", (0.30, 0.36, 0.34), 0.55, 0.14),
        "aux": material("aux", (0.36, 0.34, 0.28), 0.55, 0.14),
        "shelter": material("shelter", (0.45, 0.42, 0.32), 0.7, 0.05),
        "switch": material("switch", (0.32, 0.34, 0.30), 0.5, 0.2),
        "load": material("load", (0.28, 0.30, 0.26), 0.55, 0.15),
        "cable": material("cable", (0.08, 0.08, 0.08), 0.7, 0.05),
    }
    build_site(mats)
    build_convoy(mats)
    build_parked(mats)
    build_placed(mats)
    export_glb()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print("exported", GLB_OUT)


if __name__ == "__main__":
    main()
