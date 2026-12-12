import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Euler

# ==============================================================================
# CONFIGURATION
# ==============================================================================
OUTPUT_DIR = r"C:\Users\Pc-Fadi\.gemini\antigravity\scratch\coffee_shop_scene"
BLEND_PATH = os.path.join(OUTPUT_DIR, "coffee_shop_project.blend")
PREVIEW_DIR = os.path.join(OUTPUT_DIR, "previews")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

FPS = 25
FRAME_START = 1
FRAME_END = 300  # 12 seconds at 25 fps

random.seed(42)


# ==============================================================================
# HELPERS & COLLECTION MANAGEMENT
# ==============================================================================
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_smooth(obj, auto_angle_deg=35.0):
    if obj.type != "MESH":
        return
    for poly in obj.data.polygons:
        poly.use_smooth = True


def add_bevel(obj, width=0.01, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30)
    return mod


def create_box(name, size, location, col, mat=None, bevel=0.0):
    sx, sy, sz = size
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    link_to_collection(obj, col)
    if mat:
        obj.data.materials.append(mat)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    return obj


def create_cylinder(name, radius, depth, location, col, mat=None, vertices=32, rotation=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=vertices,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    link_to_collection(obj, col)
    set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def bool_difference(target_obj, cutter_obj):
    mod = target_obj.modifiers.new(name="BoolCut", type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter_obj
    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter_obj, do_unlink=True)


# ==============================================================================
# PROCEDURAL & PACKED IMAGE TEXTURES
# ==============================================================================
def make_chalkboard_image():
    """Create a 512x768 chalkboard menu image with chalk-like lettering."""
    w, h = 512, 768
    img = bpy.data.images.new("Chalkboard_Menu_Tex", width=w, height=h, alpha=False)
    pixels = [0.0] * (w * h * 4)

    # Dark slate-black base with subtle dusty variation
    for y in range(h):
        for x in range(w):
            idx = (y * w + x) * 4
            noise = (math.sin(x * 0.13) * math.cos(y * 0.17) + 1.0) * 0.012
            v = 0.035 + noise
            pixels[idx] = v
            pixels[idx + 1] = v * 1.02
            pixels[idx + 2] = v * 1.05
            pixels[idx + 3] = 1.0

    def draw_rect(x0, y0, x1, y1, col=(0.88, 0.86, 0.82)):
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                idx = (y * w + x) * 4
                pixels[idx] = col[0]
                pixels[idx + 1] = col[1]
                pixels[idx + 2] = col[2]

    # Header bar & decorative chalk lines
    draw_rect(90, 660, 422, 666, (0.92, 0.85, 0.78))
    draw_rect(140, 682, 372, 702, (0.95, 0.90, 0.85))  # "SPECIALS" block
    # Menu bullet items (simulated chalk text rows)
    rows = [595, 540, 485, 430, 365, 310, 255, 195, 140]
    for i, ry in enumerate(rows):
        # Bullet dot
        draw_rect(65, ry, 75, ry + 10, (0.92, 0.75, 0.72))
        # Title line
        length = 180 + (i * 47) % 140
        draw_rect(92, ry + 2, 92 + length, ry + 12, (0.90, 0.89, 0.86))
        # Price tag on right
        draw_rect(395, ry + 2, 442, ry + 12, (0.90, 0.89, 0.86))
        # Subtitle line
        sub_len = 130 + (i * 61) % 160
        draw_rect(92, ry - 16, 92 + sub_len, ry - 9, (0.68, 0.68, 0.66))

    img.pixels.foreach_set(pixels)
    img.update()
    img.pack()
    return img


def make_menu_card_image():
    """Create a 384x512 cream tabletop menu card texture."""
    w, h = 384, 512
    img = bpy.data.images.new("Table_Menu_Card_Tex", width=w, height=h, alpha=False)
    pixels = [0.0] * (w * h * 4)

    for y in range(h):
        for x in range(w):
            idx = (y * w + x) * 4
            pixels[idx] = 0.93
            pixels[idx + 1] = 0.90
            pixels[idx + 2] = 0.86
            pixels[idx + 3] = 1.0

    def draw_rect(x0, y0, x1, y1, col):
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                idx = (y * w + x) * 4
                pixels[idx] = col[0]
                pixels[idx + 1] = col[1]
                pixels[idx + 2] = col[2]

    burgundy = (0.28, 0.09, 0.11)
    # Border
    draw_rect(24, 24, w - 24, 30, burgundy)
    draw_rect(24, h - 30, w - 24, h - 24, burgundy)
    draw_rect(24, 24, 30, h - 24, burgundy)
    draw_rect(w - 30, 24, w - 24, h - 24, burgundy)
    # Header
    draw_rect(95, 420, 289, 444, burgundy)
    draw_rect(70, 402, 314, 407, (0.65, 0.45, 0.48))
    # Menu lines
    for i in range(9):
        ry = 355 - i * 34
        draw_rect(54, ry, 210 + (i * 29) % 70, ry + 8, (0.22, 0.18, 0.18))
        draw_rect(295, ry, 330, ry + 8, (0.22, 0.18, 0.18))

    img.pixels.foreach_set(pixels)
    img.update()
    img.pack()
    return img


# ==============================================================================
# MATERIALS
# ==============================================================================
def build_materials():
    mats = {}

    def new_mat(name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        return m, nt, bsdf

    # 1. Cream Plaster Wall
    m, nt, bsdf = new_mat("Mat_Cream_Plaster")
    bsdf.inputs["Base Color"].default_value = (0.88, 0.84, 0.76, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["plaster"] = m

    # 2. Polished Concrete Floor
    m, nt, bsdf = new_mat("Mat_Polished_Concrete")
    bsdf.inputs["Roughness"].default_value = 0.28
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.18
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.48, 0.47, 0.45, 1.0)
    ramp.color_ramp.elements[1].color = (0.60, 0.59, 0.56, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    mats["concrete_floor"] = m

    # 3. Corrugated White Ceiling & Beams
    m, nt, bsdf = new_mat("Mat_Ceiling_White")
    bsdf.inputs["Base Color"].default_value = (0.87, 0.85, 0.81, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.65
    mats["ceiling_white"] = m

    # 4. Warm Woven Rattan Frieze (Back Wall Upper Strip)
    m, nt, bsdf = new_mat("Mat_Woven_Frieze")
    wave1 = nt.nodes.new("ShaderNodeTexWave")
    wave1.inputs["Scale"].default_value = 35.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.42, 0.30, 0.18, 1.0)
    ramp.color_ramp.elements[1].color = (0.58, 0.44, 0.28, 1.0)
    nt.links.new(wave1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    mats["woven_frieze"] = m

    # 5. Pillar Vertical Beige Mosaic Tiles
    m, nt, bsdf = new_mat("Mat_Pillar_Mosaic")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (12.0, 22.0, 1.0)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = (0.76, 0.67, 0.56, 1.0)
    brick.inputs["Color2"].default_value = (0.62, 0.52, 0.42, 1.0)
    brick.inputs["Mortar"].default_value = (0.85, 0.82, 0.77, 1.0)
    brick.inputs["Scale"].default_value = 2.0
    brick.inputs["Mortar Size"].default_value = 0.04
    brick.inputs["Brick Width"].default_value = 0.18
    brick.inputs["Row Height"].default_value = 0.36
    nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.32
    bsdf.inputs["Coat Weight"].default_value = 0.3
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["pillar_mosaic"] = m

    # 6. Deep Burgundy Banquette Fabric
    m, nt, bsdf = new_mat("Mat_Burgundy_Fabric")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.06, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Sheen Weight"].default_value = 0.45
    bsdf.inputs["Sheen Roughness"].default_value = 0.5
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 120.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["burgundy_fabric"] = m

    # 7. Striped Throw Pillow Fabric
    m, nt, bsdf = new_mat("Mat_Pillow_Striped")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 18.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.76, 0.67, 0.60, 1.0)
    ramp.color_ramp.elements[1].color = (0.48, 0.25, 0.24, 1.0)
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Sheen Weight"].default_value = 0.35
    mats["pillow_striped"] = m

    # 8. Textured Cream Pillow
    m, nt, bsdf = new_mat("Mat_Pillow_Cream")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.72, 0.64, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    bsdf.inputs["Sheen Weight"].default_value = 0.4
    mats["pillow_cream"] = m

    # 9. Warm Oak/Teak Wood (Tables, Chairs, Menu Stands)
    m, nt, bsdf = new_mat("Mat_Warm_Wood")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.5, 8.0, 1.5)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.32, 0.19, 0.10, 1.0)
    ramp.color_ramp.elements[1].color = (0.48, 0.31, 0.17, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.38
    mats["warm_wood"] = m

    # 10. Dark Burgundy Wood (Sideboard, Scalloped Frame, Door Frame)
    m, nt, bsdf = new_mat("Mat_Dark_Burgundy_Wood")
    bsdf.inputs["Base Color"].default_value = (0.19, 0.06, 0.07, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["dark_burgundy_wood"] = m

    # 11. Checkerboard Ceramic Tiles (Dusty Pink & Dark Burgundy, Diagonal)
    m, nt, bsdf = new_mat("Mat_Checkerboard_Tiles")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    mp.inputs["Scale"].default_value = (3.8, 3.8, 3.8)
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 1.0
    checker.inputs["Color1"].default_value = (0.76, 0.56, 0.56, 1.0)  # Dusty pink
    checker.inputs["Color2"].default_value = (0.24, 0.07, 0.08, 1.0)  # Dark burgundy
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Coat Weight"].default_value = 0.85
    bsdf.inputs["Coat Roughness"].default_value = 0.05
    mats["checker_tiles"] = m

    # 12. Pass-through Window Checkerboard Tiles (Axis-aligned)
    m, nt, bsdf = new_mat("Mat_PassThrough_Checker")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 6.5
    checker.inputs["Color1"].default_value = (0.78, 0.58, 0.58, 1.0)
    checker.inputs["Color2"].default_value = (0.22, 0.06, 0.07, 1.0)
    nt.links.new(tc.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.15
    bsdf.inputs["Coat Weight"].default_value = 0.7
    mats["passthrough_checker"] = m

    # 13. Dusty Pink Cushion / Ceramic Pot
    m, nt, bsdf = new_mat("Mat_Dusty_Pink")
    bsdf.inputs["Base Color"].default_value = (0.74, 0.54, 0.55, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.65
    bsdf.inputs["Sheen Weight"].default_value = 0.3
    mats["dusty_pink"] = m

    m, nt, bsdf = new_mat("Mat_Pink_Ceramic")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.56, 0.57, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Coat Weight"].default_value = 0.6
    mats["pink_ceramic"] = m

    # 14. Woven Rattan Backrest
    m, nt, bsdf = new_mat("Mat_Woven_Rattan")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 32.0
    checker.inputs["Color1"].default_value = (0.62, 0.48, 0.30, 1.0)
    checker.inputs["Color2"].default_value = (0.42, 0.30, 0.16, 1.0)
    nt.links.new(tc.outputs["Generated"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.68
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(checker.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["rattan"] = m

    # 15. Brushed Chrome / Stainless Steel
    m, nt, bsdf = new_mat("Mat_Brushed_Steel")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.77, 0.78, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.24
    mats["steel"] = m

    # 16. Clear Glass (Pastry Case & Fridge Door)
    m, nt, bsdf = new_mat("Mat_Clear_Glass")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.97, 0.98, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.50
    bsdf.inputs["Transmission Weight"].default_value = 0.92
    bsdf.inputs["Alpha"].default_value = 0.32
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else "HASHED"
    mats["glass"] = m

    # 17. Amber Glass Jar
    m, nt, bsdf = new_mat("Mat_Amber_Glass")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.11, 0.03, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.10
    bsdf.inputs["Transmission Weight"].default_value = 0.55
    mats["amber_glass"] = m

    # 18. Light Marble Countertop
    m, nt, bsdf = new_mat("Mat_Light_Marble")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 10.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.78, 0.76, 0.73, 1.0)
    ramp.color_ramp.elements[1].color = (0.92, 0.90, 0.88, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["Coat Weight"].default_value = 0.5
    mats["marble"] = m

    # 19. Dark Terracotta Pots
    m, nt, bsdf = new_mat("Mat_Dark_Terracotta")
    bsdf.inputs["Base Color"].default_value = (0.24, 0.09, 0.06, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.62
    mats["terracotta"] = m

    # 20. Palm Leaves & Stem
    m, nt, bsdf = new_mat("Mat_Palm_Leaf")
    bsdf.inputs["Base Color"].default_value = (0.10, 0.28, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.38
    bsdf.inputs["Subsurface Weight"].default_value = 0.25
    bsdf.inputs["Subsurface Scale"].default_value = 0.03
    mats["palm_leaf"] = m

    m, nt, bsdf = new_mat("Mat_Palm_Stem")
    bsdf.inputs["Base Color"].default_value = (0.26, 0.20, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.75
    mats["palm_stem"] = m

    # 21. Pendant Lamp Exterior (Matte Burgundy) & Interior (Glowing Gold/Peach)
    m, nt, bsdf = new_mat("Mat_Pendant_Exterior")
    bsdf.inputs["Base Color"].default_value = (0.22, 0.06, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.68
    mats["pendant_ext"] = m

    m, nt, bsdf = new_mat("Mat_Pendant_Interior_Glow")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.85, 0.45, 0.16, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 0.72, 0.36, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.6
    bsdf.inputs["Roughness"].default_value = 0.55
    mats["pendant_int"] = m

    # 22. Black Cord / Dark Metal
    m, nt, bsdf = new_mat("Mat_Black_Metal")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.04, 0.04, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.5
    bsdf.inputs["Roughness"].default_value = 0.42
    mats["black_metal"] = m

    # 23. White Plastic / Fridge / AC / Track Lights
    m, nt, bsdf = new_mat("Mat_Clean_White")
    bsdf.inputs["Base Color"].default_value = (0.92, 0.92, 0.93, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    mats["white_clean"] = m

    # 24. Emissive Warm LED Strip (Pastry Case) & Cool Fridge LED
    m, nt, bsdf = new_mat("Mat_Warm_LED")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.82, 0.55, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.80, 0.50, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.0
    mats["warm_led"] = m

    m, nt, bsdf = new_mat("Mat_Cool_LED")
    bsdf.inputs["Base Color"].default_value = (0.85, 0.93, 1.0, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.85, 0.93, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.0
    mats["cool_led"] = m

    # 25. Baked Goods (Croissant, Cake, Tart)
    m, nt, bsdf = new_mat("Mat_Pastry_Golden")
    bsdf.inputs["Base Color"].default_value = (0.72, 0.44, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.48
    mats["pastry_golden"] = m

    m, nt, bsdf = new_mat("Mat_Cake_Cream")
    bsdf.inputs["Base Color"].default_value = (0.92, 0.85, 0.74, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    mats["cake_cream"] = m

    m, nt, bsdf = new_mat("Mat_Berry_Glaze")
    bsdf.inputs["Base Color"].default_value = (0.55, 0.10, 0.14, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.6
    mats["berry_glaze"] = m

    # 26. Coffee & Cup
    m, nt, bsdf = new_mat("Mat_Coffee_Liquid")
    bsdf.inputs["Base Color"].default_value = (0.09, 0.04, 0.02, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["Coat Weight"].default_value = 0.8
    mats["coffee_liquid"] = m

    m, nt, bsdf = new_mat("Mat_Cream_Ceramic")
    bsdf.inputs["Base Color"].default_value = (0.91, 0.88, 0.83, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["Coat Weight"].default_value = 0.6
    mats["cream_ceramic"] = m

    # 27. Stylized Steam Wisp
    m, nt, bsdf = new_mat("Mat_Steam_Wisp")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.95, 0.94, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Alpha"].default_value = 0.22
    bsdf.inputs["Emission Color"].default_value = (0.95, 0.93, 0.90, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.35
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else "HASHED"
    mats["steam"] = m

    # 28. Chalkboard Menu Texture Material (Packed Image)
    chalk_img = make_chalkboard_image()
    m, nt, bsdf = new_mat("Mat_Chalkboard_Surface")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = chalk_img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    mats["chalkboard"] = m

    # 29. Table Menu Card Material (Packed Image)
    menu_img = make_menu_card_image()
    m, nt, bsdf = new_mat("Mat_Table_Menu_Card")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = menu_img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.65
    mats["menu_card"] = m

    return mats


# ==============================================================================
# 1. ARCHITECTURE
# ==============================================================================
def build_architecture(col, mats):
    # Room bounds: X in [-2.8, 2.8] (width 5.6m), Y in [-1.8, 6.8] (depth 8.6m), Z in [0, 3.25]
    # Floor
    create_box("Floor_Concrete", (5.8, 8.8, 0.1), (0.0, 2.5, -0.05), col, mats["concrete_floor"])

    # Left Wall
    create_box("Wall_Left", (0.2, 8.8, 3.35), (-2.9, 2.5, 1.675), col, mats["plaster"])

    # Right Wall with Arched Niche cutout
    wall_r = create_box("Wall_Right", (0.35, 8.8, 3.35), (2.92, 2.5, 1.675), col, mats["plaster"])
    # Build arched niche cutter: box + cylinder top
    cutter_mesh = bpy.data.meshes.new("NicheCutter_Mesh")
    bm = bmesh.new()
    # Niche spans Y: 2.0 to 4.6 (len 2.6), Z: 1.35 to 2.25 + arch radius 1.3
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.30, 2.5, 0.90), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(2.75, 3.3, 1.80), verts=bm.verts)
    bm.to_mesh(cutter_mesh)
    bm.free()
    cutter = bpy.data.objects.new("NicheCutter", cutter_mesh)
    link_to_collection(cutter, col)
    bool_difference(wall_r, cutter)

    # Arch top cutter
    arch_cutter = create_cylinder(
        "NicheArchCutter",
        radius=1.25,
        depth=0.30,
        location=(2.75, 3.3, 2.25),
        col=col,
        vertices=32,
        rotation=(0, math.radians(90), 0),
    )
    bool_difference(wall_r, arch_cutter)

    # Back Wall with Pass-through Window + Open Doorway
    wall_b = create_box("Wall_Back", (5.8, 0.22, 3.35), (0.0, 6.8, 1.675), col, mats["plaster"])
    # Pass-through window cutout: X in [-1.90, -0.35], Z in [1.45, 2.22]
    pt_cut = create_box("PassThroughCut", (1.55, 0.4, 0.77), (-1.125, 6.8, 1.835), col)
    bool_difference(wall_b, pt_cut)
    # Doorway cutout: X in [1.05, 2.05], Z in [0.0, 2.25]
    door_cut = create_box("DoorwayCut", (1.00, 0.4, 2.25), (1.55, 6.8, 1.125), col)
    bool_difference(wall_b, door_cut)

    # Pass-through Checkerboard Tile Frame (around X=-1.125, Z=1.835)
    # Top, bottom, left, right strips
    t_thick = 0.08
    create_box("PassThrough_Tile_Top", (1.71, 0.25, t_thick), (-1.125, 6.79, 2.26), col, mats["passthrough_checker"])
    create_box("PassThrough_Tile_Bot", (1.71, 0.25, t_thick), (-1.125, 6.79, 1.41), col, mats["passthrough_checker"])
    create_box("PassThrough_Tile_Left", (t_thick, 0.25, 0.77), (-1.94, 6.79, 1.835), col, mats["passthrough_checker"])
    create_box("PassThrough_Tile_Right", (t_thick, 0.25, 0.77), (-0.31, 6.79, 1.835), col, mats["passthrough_checker"])

    # Doorway Dark Wood Frame
    create_box("DoorFrame_Left", (0.06, 0.26, 2.28), (1.03, 6.79, 1.14), col, mats["dark_burgundy_wood"])
    create_box("DoorFrame_Right", (0.06, 0.26, 2.28), (2.07, 6.79, 1.14), col, mats["dark_burgundy_wood"])
    create_box("DoorFrame_Top", (1.10, 0.26, 0.06), (1.55, 6.79, 2.27), col, mats["dark_burgundy_wood"])

    # Back Kitchen Room (visible through pass-through & doorway)
    create_box("Kitchen_Floor", (5.6, 2.2, 0.1), (0.0, 7.9, -0.05), col, mats["concrete_floor"])
    create_box("Kitchen_BackWall", (5.6, 0.15, 3.3), (0.0, 8.9, 1.65), col, mats["white_clean"])
    create_box("Kitchen_SideWall_L", (0.15, 2.2, 3.3), (-2.7, 7.9, 1.65), col, mats["white_clean"])
    create_box("Kitchen_SideWall_R", (0.15, 2.2, 3.3), (2.7, 7.9, 1.65), col, mats["white_clean"])
    create_box("Kitchen_Ceiling", (5.6, 2.2, 0.15), (0.0, 7.9, 3.25), col, mats["white_clean"])
    create_box("Kitchen_Stainless_Counter", (2.4, 0.65, 0.90), (-1.1, 7.6, 0.45), col, mats["steel"])
    create_box("Kitchen_Fridge_Silhouette", (0.75, 0.70, 1.95), (1.75, 8.2, 0.975), col, mats["steel"])

    # Hanging Pans inside Pass-Through Window
    create_box("Kitchen_Pan_Rack", (1.35, 0.03, 0.03), (-1.12, 7.15, 2.15), col, mats["steel"])
    pan_positions = [(-1.55, 1.82, 0.13), (-1.18, 1.78, 0.15), (-0.78, 1.84, 0.12)]
    for i, (px, pz, pr) in enumerate(pan_positions):
        # Hook/handle
        create_box(f"Kitchen_Pan_Handle_{i}", (0.025, 0.015, 0.30), (px, 7.15, pz + pr + 0.14), col, mats["black_metal"])
        # Skillet disc
        create_cylinder(
            f"Kitchen_Pan_{i}",
            radius=pr,
            depth=0.035,
            location=(px, 7.15, pz),
            col=col,
            mat=mats["black_metal"],
            vertices=24,
            rotation=(math.radians(90), 0, 0),
        )

    # Corrugated Ribbed White Ceiling + Concrete Beams
    create_box("Ceiling_Base", (5.8, 8.8, 0.08), (0.0, 2.5, 3.28), col, mats["ceiling_white"])
    num_ribs = 36
    for i in range(num_ribs):
        ry = -1.6 + i * 0.23
        create_box(f"Ceiling_Rib_{i}", (5.6, 0.10, 0.06), (0.0, ry, 3.21), col, mats["ceiling_white"])

    for i, by in enumerate([-0.2, 1.6, 3.4, 5.2]):
        create_box(f"Ceiling_Beam_{i}", (5.7, 0.24, 0.28), (0.0, by, 3.06), col, mats["ceiling_white"], bevel=0.01)

    # Longitudinal beam on right
    create_box("Ceiling_Beam_Long_R", (0.24, 8.6, 0.26), (1.15, 2.5, 3.06), col, mats["ceiling_white"])

    # Warm woven frieze strip along top of back wall (from reference image)
    create_box("Back_Woven_Frieze", (5.6, 0.08, 0.36), (0.0, 6.66, 2.86), col, mats["woven_frieze"])

    # Front Entrance Wall (behind camera, with wide opening for daylight)
    create_box("Wall_Front_Top", (5.8, 0.2, 0.7), (0.0, -1.9, 2.95), col, mats["plaster"])
    create_box("Wall_Front_Left", (1.2, 0.2, 2.6), (-2.3, -1.9, 1.3), col, mats["plaster"])

    # Round Structural Pillar with Beige Mosaic Tiles (Left Foreground)
    create_cylinder(
        "Pillar_Mosaic",
        radius=0.34,
        depth=3.22,
        location=(-2.25, 0.25, 1.61),
        col=col,
        mat=mats["pillar_mosaic"],
        vertices=36,
    )

    # Wall-mounted AC Unit near ceiling above pass-through
    create_box("AC_Unit_Body", (0.98, 0.22, 0.29), (-1.25, 6.58, 2.68), col, mats["white_clean"], bevel=0.02)
    create_box("AC_Unit_Vent", (0.88, 0.04, 0.05), (-1.25, 6.47, 2.58), col, mats["black_metal"])


# ==============================================================================
# 2. FURNITURE
# ==============================================================================
def build_checkerboard_table(idx, loc, col, mats):
    tx, ty, tz = loc
    parent = bpy.data.objects.new(f"Dining_Table_{idx}", None)
    parent.location = (tx, ty, tz)
    link_to_collection(parent, col)

    # Central chrome pedestal
    base = create_cylinder(f"Table_{idx}_Base", 0.23, 0.025, (0, 0, 0.0125), col, mats["steel"], 32)
    base.parent = parent
    pole = create_cylinder(f"Table_{idx}_Pole", 0.038, 0.70, (0, 0, 0.36), col, mats["steel"], 20)
    pole.parent = parent

    # Rounded wooden outer frame (0.78 x 0.78 x 0.042)
    frame_mesh = bpy.data.meshes.new(f"Table_{idx}_Frame_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.78, 0.78, 0.044), verts=bm.verts)
    bm.to_mesh(frame_mesh)
    bm.free()
    frame = bpy.data.objects.new(f"Table_{idx}_WoodFrame", frame_mesh)
    frame.location = (0, 0, 0.72)
    link_to_collection(frame, col)
    frame.data.materials.append(mats["warm_wood"])
    # Round corners using bevel on vertical edges
    bev = frame.modifiers.new("RoundCorners", "BEVEL")
    bev.width = 0.09
    bev.segments = 5
    bev.affect = "EDGES"
    bev.limit_method = "ANGLE"
    frame.parent = parent
    set_smooth(frame)

    # Glossy ceramic checkerboard inset top (0.66 x 0.66)
    top_mesh = bpy.data.meshes.new(f"Table_{idx}_Top_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.66, 0.66, 0.012), verts=bm.verts)
    bm.to_mesh(top_mesh)
    bm.free()
    top = bpy.data.objects.new(f"Table_{idx}_CheckerTop", top_mesh)
    top.location = (0, 0, 0.742)
    link_to_collection(top, col)
    top.data.materials.append(mats["checker_tiles"])
    bev2 = top.modifiers.new("RoundTop", "BEVEL")
    bev2.width = 0.05
    bev2.segments = 4
    top.parent = parent
    set_smooth(top)

    return parent


def build_chair(idx, loc, rot_z, col, mats):
    parent = bpy.data.objects.new(f"Dining_Chair_{idx}", None)
    parent.location = loc
    parent.rotation_euler = (0, 0, rot_z)
    link_to_collection(parent, col)

    # Seat frame (0.44 x 0.44) at Z=0.43
    seat_frame = create_box(f"Chair_{idx}_SeatFrame", (0.44, 0.44, 0.035), (0, 0, 0.43), col, mats["warm_wood"], bevel=0.008)
    seat_frame.parent = parent

    # Dusty pink seat cushion
    cushion = create_box(f"Chair_{idx}_Cushion", (0.41, 0.41, 0.045), (0, 0, 0.468), col, mats["dusty_pink"], bevel=0.016)
    cushion.parent = parent
    set_smooth(cushion)

    # 4 tapered wooden legs
    leg_coords = [(-0.18, -0.18, 0.04), (0.18, -0.18, 0.04), (-0.18, 0.18, -0.05), (0.18, 0.18, -0.05)]
    for j, (lx, ly, tilt) in enumerate(leg_coords):
        leg = create_cylinder(f"Chair_{idx}_Leg_{j}", 0.018, 0.43, (lx, ly, 0.215), col, mats["warm_wood"], 14, rotation=(tilt, 0, 0))
        leg.parent = parent

    # Backrest stiles (tilted back slightly, +Y is back of chair)
    for j, sx in enumerate([-0.20, 0.20]):
        stile = create_cylinder(f"Chair_{idx}_Stile_{j}", 0.017, 0.42, (sx, 0.21, 0.63), col, mats["warm_wood"], 14, rotation=(math.radians(-10), 0, 0))
        stile.parent = parent

    # Top & bottom backrest rails
    rail_top = create_box(f"Chair_{idx}_RailTop", (0.43, 0.028, 0.035), (0, 0.245, 0.82), col, mats["warm_wood"], bevel=0.008)
    rail_top.parent = parent
    rail_bot = create_box(f"Chair_{idx}_RailBot", (0.41, 0.024, 0.028), (0, 0.205, 0.54), col, mats["warm_wood"], bevel=0.006)
    rail_bot.parent = parent

    # Woven rattan backrest panel
    rattan = create_box(f"Chair_{idx}_RattanBack", (0.37, 0.012, 0.25), (0, 0.225, 0.68), col, mats["rattan"])
    rattan.rotation_euler = (math.radians(-10), 0, 0)
    rattan.parent = parent

    return parent


def build_furniture(col, mats):
    # 1. Built-in Banquette Sofa along Left Wall (X: -2.75 to -1.95, Y: 0.75 to 5.15)
    create_box("Banquette_Plinth", (0.76, 4.35, 0.24), (-2.38, 2.95, 0.12), col, mats["plaster"])
    create_box("Banquette_Seat_Cushion", (0.80, 4.35, 0.20), (-2.35, 2.95, 0.34), col, mats["burgundy_fabric"], bevel=0.035)
    # Angled backrest cushion
    back_cush = create_box("Banquette_Back_Cushion", (0.20, 4.35, 0.48), (-2.64, 2.95, 0.64), col, mats["burgundy_fabric"], bevel=0.03)
    back_cush.rotation_euler = (0, math.radians(10), 0)

    # Throw pillows along banquette
    pillow_specs = [
        ((-2.44, 1.15, 0.56), (0.12, 0.38, 0.36), (0.08, 0.32, 0.12), mats["pillow_striped"]),
        ((-2.46, 1.55, 0.55), (0.11, 0.34, 0.34), (-0.05, 0.28, -0.15), mats["pillow_cream"]),
        ((-2.44, 2.35, 0.56), (0.12, 0.38, 0.36), (0.04, 0.30, 0.08), mats["pillow_striped"]),
        ((-2.45, 3.25, 0.56), (0.12, 0.36, 0.35), (-0.06, 0.32, -0.10), mats["pillow_cream"]),
        ((-2.44, 4.05, 0.56), (0.12, 0.38, 0.36), (0.05, 0.28, 0.14), mats["pillow_striped"]),
        ((-2.45, 4.75, 0.55), (0.11, 0.35, 0.34), (-0.04, 0.30, -0.08), mats["pillow_cream"]),
    ]
    for i, (pos, sz, rot, pmat) in enumerate(pillow_specs):
        p = create_box(f"Banquette_Pillow_{i}", sz, pos, col, pmat, bevel=0.035)
        p.rotation_euler = rot
        set_smooth(p)

    # 2. Row of 5 Checkerboard Dining Tables & Mid-Century Chairs
    table_ys = [0.20, 1.45, 2.70, 3.95, 5.20]
    for i, ty in enumerate(table_ys):
        build_checkerboard_table(i + 1, (-1.05, ty, 0.0), col, mats)
        # Chair on the right side of each table, facing left (-X)
        chair_rot = math.radians(-90 + random.uniform(-6, 6))
        build_chair(i + 1, (-0.32, ty + random.uniform(-0.04, 0.04), 0.0), chair_rot, col, mats)

    # 3. Back Wall Dark Burgundy Wood Sideboard Cabinet (under pass-through)
    create_box("Sideboard_Body", (1.95, 0.52, 0.88), (-1.12, 6.42, 0.44), col, mats["dark_burgundy_wood"], bevel=0.01)
    create_box("Sideboard_MarbleTop", (2.02, 0.56, 0.04), (-1.12, 6.42, 0.90), col, mats["marble"], bevel=0.008)
    # Recessed door panels on sideboard front
    for i in range(4):
        px = -1.82 + i * 0.46
        create_box(f"Sideboard_DoorPanel_{i}", (0.38, 0.02, 0.66), (px, 6.15, 0.45), col, mats["dark_burgundy_wood"], bevel=0.005)


# ==============================================================================
# 3. COUNTER & PROPS (Including Palm, Pastry Case, Chalkboard, Steam Cup)
# ==============================================================================
def build_table_props(idx, tx, ty, col, mats):
    # Wooden A-frame tabletop menu stand
    mx, my, mz = tx + 0.18, ty - 0.16, 0.75
    stand = bpy.data.objects.new(f"Table_{idx}_MenuStand", None)
    stand.location = (mx, my, mz)
    stand.rotation_euler = (0, 0, math.radians(-18))
    link_to_collection(stand, col)

    for j, sx in enumerate([-0.065, 0.065]):
        leg = create_box(f"Table_{idx}_StandLeg_{j}", (0.015, 0.018, 0.21), (sx, 0, 0.105), col, mats["warm_wood"])
        leg.parent = stand
        foot = create_box(f"Table_{idx}_StandFoot_{j}", (0.016, 0.075, 0.014), (sx, 0, 0.007), col, mats["warm_wood"])
        foot.parent = stand

    dowel = create_cylinder(f"Table_{idx}_StandDowel", 0.007, 0.155, (0, 0, 0.205), col, mats["warm_wood"], 12, rotation=(0, math.radians(90), 0))
    dowel.parent = stand

    card = create_box(f"Table_{idx}_MenuCard", (0.115, 0.004, 0.175), (0, 0, 0.115), col, mats["menu_card"])
    card.parent = stand

    # Small amber glass jar
    jar = create_cylinder(f"Table_{idx}_AmberJar", 0.026, 0.065, (tx - 0.06, ty + 0.14, 0.78), col, mats["amber_glass"], 20)
    create_cylinder(f"Table_{idx}_JarLid", 0.027, 0.014, (tx - 0.06, ty + 0.14, 0.818), col, mats["black_metal"], 20)

    # Small pink ceramic pot
    create_cylinder(f"Table_{idx}_PinkPot", 0.032, 0.055, (tx + 0.02, ty + 0.16, 0.775), col, mats["pink_ceramic"], 22)
    create_cylinder(f"Table_{idx}_PinkPotLid", 0.033, 0.012, (tx + 0.02, ty + 0.16, 0.808), col, mats["black_metal"], 22)


def build_foreground_coffee_cup(col, mats):
    # Placed on Table 1 (-1.05, 0.20, 0.75)
    cx, cy, cz = -1.16, 0.02, 0.75
    saucer = create_cylinder("Foreground_Saucer", 0.072, 0.012, (cx, cy, cz + 0.006), col, mats["cream_ceramic"], 28)
    cup = create_cylinder("Foreground_CoffeeCup", 0.042, 0.068, (cx, cy, cz + 0.044), col, mats["cream_ceramic"], 28)
    coffee = create_cylinder("Foreground_CoffeeLiquid", 0.038, 0.006, (cx, cy, cz + 0.074), col, mats["coffee_liquid"], 24)

    # Stylized rising steam wisps (4 soft curving translucent ribbons)
    wisps = []
    for i in range(4):
        mesh = bpy.data.meshes.new(f"Steam_Wisp_{i}_Mesh")
        bm = bmesh.new()
        segs = 10
        width = 0.012
        for s in range(segs):
            t = s / (segs - 1)
            z = t * 0.22
            x_off = math.sin(t * math.pi * 2.0 + i * 1.4) * 0.014
            y_off = math.cos(t * math.pi * 1.5 + i * 0.9) * 0.010
            w = width * (0.5 + math.sin(t * math.pi) * 0.9)
            v1 = bm.verts.new((x_off - w, y_off, z))
            v2 = bm.verts.new((x_off + w, y_off, z))
            if s > 0:
                prev = bm.verts[-4:-2]
                bm.faces.new((prev[0], prev[1], v2, v1))
        bm.to_mesh(mesh)
        bm.free()
        wisp = bpy.data.objects.new(f"Steam_Wisp_{i}", mesh)
        wisp.location = (cx + (i - 1.5) * 0.010, cy + ((i % 2) - 0.5) * 0.010, cz + 0.085)
        link_to_collection(wisp, col)
        wisp.data.materials.append(mats["steam"])
        set_smooth(wisp)
        wisps.append(wisp)
    return wisps


def build_potted_palm(col, mats):
    # Next to mosaic pillar: (-2.12, -0.35, 0.0)
    px, py = -2.12, -0.35
    pot = create_cylinder("Palm_Pot", 0.22, 0.42, (px, py, 0.21), col, mats["terracotta"], 28)
    soil = create_cylinder("Palm_Soil", 0.20, 0.04, (px, py, 0.40), col, mats["palm_stem"], 24)

    # 3 woody stems
    stem_tops = [
        (px - 0.04, py - 0.02, 1.35),
        (px + 0.05, py + 0.03, 1.55),
        (px + 0.01, py - 0.05, 1.15),
    ]
    for i, (sx, sy, sh) in enumerate(stem_tops):
        create_cylinder(f"Palm_Stem_{i}", 0.024, sh - 0.35, (sx, sy, 0.35 + (sh - 0.35) / 2), col, mats["palm_stem"], 14)

    # Arching palm fronds (children of pivot empties for smooth swaying animation)
    fronds = []
    frond_idx = 0
    for s_idx, (sx, sy, sh) in enumerate(stem_tops):
        num_fronds = 8
        for f in range(num_fronds):
            angle = (f / num_fronds) * math.pi * 2.0 + s_idx * 0.7
            pitch = math.radians(28 + (f % 3) * 14)

            mesh = bpy.data.meshes.new(f"Palm_Frond_{frond_idx}_Mesh")
            bm = bmesh.new()
            segs = 10
            length = 0.65 + (f % 3) * 0.14
            for k in range(segs):
                t = k / (segs - 1)
                lx = t * length
                lz = math.sin(t * math.pi * 0.75) * 0.14 - (t ** 2) * 0.28
                lw = 0.045 * math.sin(t * math.pi) + 0.008 * (1.0 - t)
                v1 = bm.verts.new((lx, -lw, lz))
                v2 = bm.verts.new((lx, 0.0, lz + 0.012))
                v3 = bm.verts.new((lx, lw, lz))
                if k > 0:
                    pv = bm.verts[-6:-3]
                    bm.faces.new((pv[0], pv[1], v2, v1))
                    bm.faces.new((pv[1], pv[2], v3, v2))
            bm.to_mesh(mesh)
            bm.free()

            frond = bpy.data.objects.new(f"Palm_Frond_{frond_idx}", mesh)
            frond.location = (sx, sy, sh)
            frond.rotation_euler = (0, pitch, angle)
            link_to_collection(frond, col)
            frond.data.materials.append(mats["palm_leaf"])
            set_smooth(frond)
            fronds.append(frond)
            frond_idx += 1

    return fronds


def build_counter_and_props(col, mats):
    # 1. Curved Cream-Plaster Service Counter (Right side: X 1.25..2.75, Y 1.0..5.4)
    counter_body = create_box("Service_Counter_Body", (1.50, 4.40, 0.92), (2.00, 3.20, 0.46), col, mats["plaster"], bevel=0.015)
    # Rounded front-left column corner for smooth curved counter aesthetic
    counter_corner = create_cylinder("Service_Counter_CurveCorner", 0.26, 0.92, (1.51, 1.26, 0.46), col, mats["plaster"], 28)

    counter_top = create_box("Service_Counter_MarbleTop", (1.56, 4.46, 0.045), (2.00, 3.20, 0.942), col, mats["marble"], bevel=0.01)
    create_cylinder("Service_Counter_TopCorner", 0.28, 0.045, (1.51, 1.26, 0.942), col, mats["marble"], 28)

    # 2. Glass Pastry Display Case on Counter (X: 1.32..1.98, Y: 1.55..4.85, Z: 0.965..1.52)
    case_glass = create_box("Pastry_Display_Glass", (0.66, 3.30, 0.55), (1.65, 3.20, 1.24), col, mats["glass"])
    # Steel corner mullions & dividers
    for i, my in enumerate([1.55, 2.65, 3.75, 4.85]):
        create_box(f"Pastry_Case_Mullion_F_{i}", (0.02, 0.02, 0.56), (1.32, my, 1.24), col, mats["steel"])
        create_box(f"Pastry_Case_Mullion_B_{i}", (0.02, 0.02, 0.56), (1.98, my, 1.24), col, mats["steel"])
    create_box("Pastry_Case_TopFrame_F", (0.02, 3.32, 0.02), (1.32, 3.20, 1.52), col, mats["steel"])
    create_box("Pastry_Case_TopFrame_B", (0.02, 3.32, 0.02), (1.98, 3.20, 1.52), col, mats["steel"])

    # Warm LED Strip inside top of pastry case
    create_box("Pastry_Case_LED", (0.03, 3.20, 0.015), (1.42, 3.20, 1.50), col, mats["warm_led"])

    # 2 Internal glass shelves + stylized baked goods
    for s_idx, sz in enumerate([1.14, 1.32]):
        create_box(f"Pastry_Shelf_{s_idx}", (0.58, 3.22, 0.012), (1.65, 3.20, sz), col, mats["glass"])

    # Populate trays & pastries on base (Z=0.975) and shelf 1 (Z=1.15)
    for row_z, y_start in [(0.975, 1.75), (1.155, 1.80), (1.335, 1.85)]:
        for k in range(7):
            py = y_start + k * 0.42
            px = 1.64 + (k % 2 - 0.5) * 0.14
            # Tray
            create_box(f"Pastry_Tray_{row_z:.2f}_{k}", (0.24, 0.30, 0.01), (px, py, row_z + 0.005), col, mats["warm_wood"])
            if k % 3 == 0:
                # Croissant (curved segmented)
                for c in range(3):
                    create_cylinder(
                        f"Croissant_{row_z:.2f}_{k}_{c}",
                        0.035 - c * 0.006,
                        0.09,
                        (px + (c - 1) * 0.025, py, row_z + 0.03),
                        col,
                        mats["pastry_golden"],
                        12,
                        rotation=(math.radians(85), 0, math.radians((c - 1) * 25)),
                    )
            elif k % 3 == 1:
                # Layered Cake
                create_cylinder(f"Cake_Base_{row_z:.2f}_{k}", 0.075, 0.06, (px, py, row_z + 0.04), col, mats["cake_cream"], 20)
                create_cylinder(f"Cake_Top_{row_z:.2f}_{k}", 0.072, 0.015, (px, py, row_z + 0.075), col, mats["berry_glaze"], 20)
            else:
                # Fruit Tart
                create_cylinder(f"Tart_Crust_{row_z:.2f}_{k}", 0.065, 0.025, (px, py, row_z + 0.022), col, mats["pastry_golden"], 20)
                create_cylinder(f"Tart_Fill_{row_z:.2f}_{k}", 0.058, 0.015, (px, py, row_z + 0.038), col, mats["berry_glaze"], 20)

    # 3. White Countertop Display Fridge (front right of counter)
    create_box("Counter_Fridge_Body", (0.50, 0.48, 0.62), (2.10, 1.15, 1.27), col, mats["white_clean"], bevel=0.025)
    create_box("Counter_Fridge_GlassDoor", (0.44, 0.02, 0.52), (2.10, 0.90, 1.27), col, mats["glass"])
    create_box("Counter_Fridge_LED", (0.38, 0.04, 0.02), (2.10, 0.96, 1.54), col, mats["cool_led"])

    # 4. Arched Wall Niche Shelf & Dark Terracotta Pots (Right Wall)
    create_box("Niche_Shelf", (0.28, 2.46, 0.04), (2.72, 3.30, 1.35), col, mats["dark_burgundy_wood"], bevel=0.005)
    pot_positions = [2.35, 2.75, 3.20, 3.65, 4.15]
    for i, py in enumerate(pot_positions):
        r = 0.08 + (i % 3) * 0.025
        h = 0.18 + (i % 2) * 0.08
        create_cylinder(f"Niche_Terracotta_Pot_{i}", r, h, (2.70, py, 1.37 + h / 2), col, mats["terracotta"], 24)

    # 5. Table Props on all 5 tables + Foreground Coffee Cup & Steam
    for i, ty in enumerate([0.20, 1.45, 2.70, 3.95, 5.20]):
        build_table_props(i + 1, -1.05, ty, col, mats)
    steam_wisps = build_foreground_coffee_cup(col, mats)

    # 6. Back Wall Chalkboard Menu with Scalloped Burgundy Frame
    cx, cy, cz = 0.35, 6.67, 1.78
    create_box("Chalkboard_Surface", (0.68, 0.02, 0.96), (cx, cy, cz), col, mats["chalkboard"])
    # Outer frame
    create_box("Chalkboard_Frame_L", (0.05, 0.035, 1.04), (cx - 0.36, cy, cz), col, mats["dark_burgundy_wood"])
    create_box("Chalkboard_Frame_R", (0.05, 0.035, 1.04), (cx + 0.36, cy, cz), col, mats["dark_burgundy_wood"])
    create_box("Chalkboard_Frame_T", (0.77, 0.035, 0.05), (cx, cy, cz + 0.50), col, mats["dark_burgundy_wood"])
    create_box("Chalkboard_Frame_B", (0.77, 0.035, 0.05), (cx, cy, cz - 0.50), col, mats["dark_burgundy_wood"])
    # Scalloped edge medallions along frame
    for s in range(9):
        sz = cz - 0.44 + s * 0.11
        create_cylinder(f"Scallop_L_{s}", 0.032, 0.032, (cx - 0.38, cy, sz), col, mats["dark_burgundy_wood"], 16, rotation=(math.radians(90), 0, 0))
        create_cylinder(f"Scallop_R_{s}", 0.032, 0.032, (cx + 0.38, cy, sz), col, mats["dark_burgundy_wood"], 16, rotation=(math.radians(90), 0, 0))
    for s in range(7):
        sx = cx - 0.30 + s * 0.10
        create_cylinder(f"Scallop_T_{s}", 0.032, 0.032, (sx, cy, cz + 0.52), col, mats["dark_burgundy_wood"], 16, rotation=(math.radians(90), 0, 0))
        create_cylinder(f"Scallop_B_{s}", 0.032, 0.032, (sx, cy, cz - 0.52), col, mats["dark_burgundy_wood"], 16, rotation=(math.radians(90), 0, 0))

    # 7. Potted Palm Plant
    palm_fronds = build_potted_palm(col, mats)

    return steam_wisps, palm_fronds


# ==============================================================================
# 4. LIGHTING
# ==============================================================================
def build_pendant_lamp(idx, loc, col, mats):
    # Pivot empty at ceiling Z = 3.22 so lamp can swing gently
    px, py = loc
    pivot = bpy.data.objects.new(f"Pendant_Pivot_{idx}", None)
    pivot.location = (px, py, 3.22)
    link_to_collection(pivot, col)

    # Black cord down to Z = 2.25 (length 0.97)
    cord = create_cylinder(f"Pendant_{idx}_Cord", 0.006, 0.97, (0, 0, -0.485), col, mats["black_metal"], 10)
    cord.parent = pivot

    # Outer burgundy cone shade
    mesh_ext = bpy.data.meshes.new(f"Pendant_{idx}_Ext_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=36, radius1=0.28, radius2=0.03, depth=0.38)
    bm.to_mesh(mesh_ext)
    bm.free()
    shade_ext = bpy.data.objects.new(f"Pendant_{idx}_ShadeExt", mesh_ext)
    shade_ext.location = (0, 0, -1.14)
    link_to_collection(shade_ext, col)
    shade_ext.data.materials.append(mats["pendant_ext"])
    set_smooth(shade_ext)
    shade_ext.parent = pivot

    # Inner glowing gold/peach cone
    mesh_int = bpy.data.meshes.new(f"Pendant_{idx}_Int_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=36, radius1=0.265, radius2=0.028, depth=0.36)
    bm.to_mesh(mesh_int)
    bm.free()
    shade_int = bpy.data.objects.new(f"Pendant_{idx}_ShadeInt", mesh_int)
    shade_int.location = (0, 0, -1.145)
    link_to_collection(shade_int, col)
    shade_int.data.materials.append(mats["pendant_int"])
    set_smooth(shade_int)
    shade_int.parent = pivot

    # Warm Spot/Point Light inside pendant
    ldata = bpy.data.lights.new(f"Pendant_{idx}_Light", type="SPOT")
    ldata.energy = 85.0
    ldata.color = (1.0, 0.74, 0.42)
    ldata.spot_size = math.radians(115)
    ldata.spot_blend = 0.65
    ldata.shadow_soft_size = 0.14
    lobj = bpy.data.objects.new(f"Pendant_{idx}_Light", ldata)
    lobj.location = (0, 0, -1.16)
    link_to_collection(lobj, col)
    lobj.parent = pivot

    return pivot


def build_lighting(col, mats):
    # 1. 5 Large Cone-Shaped Pendant Lamps down center-left
    pendant_pivots = []
    for i, py in enumerate([0.20, 1.45, 2.70, 3.95, 5.20]):
        piv = build_pendant_lamp(i + 1, (-0.75, py), col, mats)
        pendant_pivots.append(piv)

    # 2. White Ceiling Track Spotlights on Right Side
    create_box("Track_Light_Rail", (0.04, 4.20, 0.03), (1.55, 3.20, 3.12), col, mats["white_clean"])
    for i, sy in enumerate([1.4, 2.1, 2.8, 3.5, 4.2, 4.9]):
        head = create_cylinder(
            f"Track_Spot_Head_{i}",
            0.032,
            0.11,
            (1.55, sy, 3.04),
            col,
            mats["white_clean"],
            16,
            rotation=(0, math.radians(-28), 0),
        )
        sdata = bpy.data.lights.new(f"Track_Spot_{i}", type="SPOT")
        sdata.energy = 65.0
        sdata.color = (1.0, 0.92, 0.80)
        sdata.spot_size = math.radians(65)
        sdata.spot_blend = 0.5
        sdata.shadow_soft_size = 0.08
        sl = bpy.data.objects.new(f"Track_Spot_{i}", sdata)
        sl.location = (1.55, sy, 3.00)
        sl.rotation_euler = (0, math.radians(-28), 0)
        link_to_collection(sl, col)

    # 3. Daylight Streaming In from Front Entrance (Y = -1.7)
    day_data = bpy.data.lights.new("Entrance_Daylight_Area", type="AREA")
    day_data.energy = 420.0
    day_data.color = (0.95, 0.97, 1.0)
    day_data.shape = "RECTANGLE"
    day_data.size = 3.2
    day_data.size_y = 2.4
    day_obj = bpy.data.objects.new("Entrance_Daylight_Area", day_data)
    day_obj.location = (0.2, -1.65, 1.65)
    day_obj.rotation_euler = (math.radians(-78), 0, 0)
    link_to_collection(day_obj, col)

    # 4. Cool Kitchen Glow behind Pass-Through & Doorway
    k_data = bpy.data.lights.new("Kitchen_Cool_Light", type="AREA")
    k_data.energy = 180.0
    k_data.color = (0.85, 0.94, 1.0)
    k_data.size = 2.4
    k_obj = bpy.data.objects.new("Kitchen_Cool_Light", k_data)
    k_obj.location = (0.2, 7.6, 2.75)
    link_to_collection(k_obj, col)

    # 5. Soft Ambient Bounce Fill inside Cafe
    fill_data = bpy.data.lights.new("Cafe_Soft_Fill", type="AREA")
    fill_data.energy = 140.0
    fill_data.color = (1.0, 0.88, 0.74)
    fill_data.size = 3.8
    fill_obj = bpy.data.objects.new("Cafe_Soft_Fill", fill_data)
    fill_obj.location = (0.0, 2.8, 2.95)
    link_to_collection(fill_obj, col)

    # World Warm Ambient
    world = bpy.data.worlds.new("Cafe_World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.12, 0.10, 1.0)
        bg.inputs["Strength"].default_value = 0.65

    return pendant_pivots


# ==============================================================================
# 5. ANIMATION & CAMERA
# ==============================================================================
def build_animation_and_camera(col, pendant_pivots, palm_fronds, steam_wisps):
    scene = bpy.context.scene
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END
    scene.render.fps = FPS

    # Camera + Look-At Target Empty
    target = bpy.data.objects.new("Camera_Target", None)
    target.location = (-0.55, 1.15, 0.92)
    link_to_collection(target, col)

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 25.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam_data.dof.focus_distance = 1.65

    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    cam_obj.location = (0.05, -1.60, 1.40)
    link_to_collection(cam_obj, col)
    scene.camera = cam_obj

    # Track-To constraint so camera smoothly aims at target
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    # Keyframe Camera Dolly Path (Frames 1 -> 100 -> 200 -> 300)
    cam_keys = [
        (1, (0.05, -1.60, 1.40), (-0.45, 1.40, 1.05), 1.65),
        (100, (0.08, 0.25, 1.40), (0.30, 2.85, 1.18), 2.35),
        (200, (0.12, 1.95, 1.44), (0.20, 4.80, 1.35), 3.10),
        (300, (0.18, 3.45, 1.48), (-0.15, 6.70, 1.68), 3.45),
    ]
    for frame, c_loc, t_loc, dof_dist in cam_keys:
        cam_obj.location = c_loc
        cam_obj.keyframe_insert(data_path="location", frame=frame)
        target.location = t_loc
        target.keyframe_insert(data_path="location", frame=frame)
        cam_data.dof.focus_distance = dof_dist
        cam_data.dof.keyframe_insert(data_path="focus_distance", frame=frame)

    # Micro-Animation 1: Pendant Lamps gentle sinusoidal swing (looping over 300 frames)
    for i, piv in enumerate(pendant_pivots):
        phase = i * 1.1
        for f in range(FRAME_START, FRAME_END + 1, 25):
            t = (f - 1) / (FRAME_END - 1) * math.pi * 4.0  # 2 full cycles in 300 frames
            piv.rotation_euler = (
                math.sin(t + phase) * math.radians(1.6),
                math.cos(t * 0.5 + phase) * math.radians(1.2),
                0.0,
            )
            piv.keyframe_insert(data_path="rotation_euler", frame=f)

    # Micro-Animation 2: Indoor Palm Leaves gentle swaying (looping over 300 frames)
    for i, frond in enumerate(palm_fronds):
        base_rot = frond.rotation_euler.copy()
        phase = i * 0.45
        for f in range(FRAME_START, FRAME_END + 1, 25):
            t = (f - 1) / (FRAME_END - 1) * math.pi * 4.0
            frond.rotation_euler = (
                base_rot.x + math.sin(t + phase) * math.radians(2.2),
                base_rot.y + math.cos(t + phase) * math.radians(2.8),
                base_rot.z,
            )
            frond.keyframe_insert(data_path="rotation_euler", frame=f)

    # Micro-Animation 3: Rising Stylized Steam Wisps from foreground coffee cup
    for i, wisp in enumerate(steam_wisps):
        base_loc = wisp.location.copy()
        for f in range(FRAME_START, FRAME_END + 1, 25):
            t = ((f - 1) / (FRAME_END - 1) + i * 0.25) % 1.0
            wisp.location = (
                base_loc.x + math.sin(t * math.pi * 2.0) * 0.012,
                base_loc.y + math.cos(t * math.pi * 2.0) * 0.008,
                base_loc.z + t * 0.14,
            )
            scale_xy = 0.8 + t * 0.7
            wisp.scale = (scale_xy, scale_xy, 0.7 + math.sin(t * math.pi) * 0.6)
            wisp.keyframe_insert(data_path="location", frame=f)
            wisp.keyframe_insert(data_path="scale", frame=f)

    return cam_obj


# ==============================================================================
# RENDER SETTINGS, PACKING & SAVE
# ==============================================================================
def configure_render_and_save():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100

    # Enable raytracing / soft shadows in Eevee if available
    eevee = scene.eevee
    if hasattr(eevee, "use_raytracing"):
        eevee.use_raytracing = True
    if hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = 48

    # Color management for warm, filmic look
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Filmic"

    # Pack all external/generated resources
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Saved packed blend file to: {BLEND_PATH}")


def render_preview_frames():
    scene = bpy.context.scene
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    for f in [1, 150, 300]:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(PREVIEW_DIR, f"preview_f{f:03d}.png")
        bpy.ops.render.render(write_still=True)
    # Restore 1280x720 and frame 1 before final save
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)


def main():
    clear_scene()
    col_arch = get_or_create_collection("Architecture")
    col_furn = get_or_create_collection("Furniture")
    col_props = get_or_create_collection("Counter_&_Props")
    col_light = get_or_create_collection("Lighting")
    col_anim = get_or_create_collection("Animation_Camera")

    mats = build_materials()
    build_architecture(col_arch, mats)
    build_furniture(col_furn, mats)
    steam_wisps, palm_fronds = build_counter_and_props(col_props, mats)
    pendant_pivots = build_lighting(col_light, mats)
    build_animation_and_camera(col_anim, pendant_pivots, palm_fronds, steam_wisps)

    configure_render_and_save()
    render_preview_frames()


if __name__ == "__main__":
    main()
