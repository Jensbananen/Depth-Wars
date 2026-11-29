# Builds the Archerfish tower (the Basic tower) in Blender and exports it for Unity.
# Run from the Depth Wars folder:
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python "Models Source\make_archerfish.py"
# Optional: --render <png> after "--" renders a preview picture.
#
# Two objects, both with their origin where Unity needs it:
#   Base  - the rock the tower stands on, origin on the ground
#   Head  - the fish, origin in its middle; it turns towards the enemies in Unity (HeadPivot)
# The fish looks towards -Y in Blender, that is +Z (forward) in Unity.
import bpy, bmesh, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FBX = os.path.join(ROOT, "Assets", "Models", "Towers", "Archerfish.fbx")
BLEND = os.path.join(HERE, "Archerfish.blend")

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RENDER = args[args.index("--render") + 1] if "--render" in args else None

bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    return m

SILVER = material("Archerfish silver", (0.82, 0.85, 0.78), 0.35)
BELLY = material("Archerfish belly", (0.95, 0.95, 0.9), 0.4)
STRIPE = material("Archerfish stripe", (0.06, 0.06, 0.08))
FIN = material("Archerfish fin", (0.85, 0.72, 0.35))
EYE = material("Archerfish eye", (0.98, 0.98, 0.95), 0.2)
PUPIL = material("Archerfish pupil", (0.02, 0.02, 0.02), 0.2)
ROCK = material("Archerfish rock", (0.33, 0.38, 0.43), 0.9)
ROCK_DARK = material("Archerfish rock dark", (0.22, 0.26, 0.31), 0.9)

def new_object(name, mesh):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj

def add_material(obj, mat):
    if mat.name not in obj.data.materials:
        obj.data.materials.append(mat)
    return obj.data.materials.find(mat.name)

# ---------- the fish ----------
LENGTH, HEIGHT, WIDTH = 0.9, 0.42, 0.24

def body():
    mesh = bpy.data.meshes.new("Body")
    bm = bmesh.new()
    # Many rings along the length, so the black bands can be drawn on them
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=18, radius=0.5)
    for v in bm.verts:
        # The sphere has its poles on Z, turn them to Y (the length of the fish)
        x, z, y = v.co
        # Long along Y, flat from the sides
        y *= LENGTH
        z *= HEIGHT
        x *= WIDTH
        # Pointed head at the front (-Y), the snout a little upwards like a real archerfish
        front = max(0.0, -y / (LENGTH / 2))
        x *= 1 - 0.55 * front ** 2
        z = z * (1 - 0.45 * front ** 2) + 0.06 * front ** 3
        # Narrow towards the tail at the back
        back = max(0.0, y / (LENGTH / 2))
        x *= 1 - 0.45 * back ** 1.5
        z *= 1 - 0.5 * back ** 1.5
        # Flat back, round belly
        if z > 0:
            z *= 0.9
        v.co = Vector((x, y, z))
    bm.to_mesh(mesh)
    bm.free()
    obj = new_object("Body", mesh)

    silver, belly, stripe = (add_material(obj, m) for m in (SILVER, BELLY, STRIPE))
    # Black bands on the back: archerfish have four or five wedge shaped bands
    bands = [(-0.2, -0.12), (-0.07, 0.01), (0.07, 0.15), (0.2, 0.28)]
    for poly in obj.data.polygons:
        c = poly.center
        if c.z < -0.06:
            poly.material_index = belly
        elif any(a <= c.y <= b for a, b in bands) and c.z > 0.03:
            poly.material_index = stripe
        else:
            poly.material_index = silver
    return obj

def fin(name, points, thickness=0.02):
    # A flat fin from a list of (y, z) points, a little thick so it is seen from both sides
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    front = [bm.verts.new((-thickness / 2, y, z)) for y, z in points]
    back = [bm.verts.new((thickness / 2, y, z)) for y, z in points]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(points)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bm.to_mesh(mesh)
    bm.free()
    obj = new_object(name, mesh)
    add_material(obj, FIN)
    return obj

def sphere(name, radius, location, mat, segments=8):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=max(4, segments // 2), radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    obj = new_object(name, mesh)
    obj.location = location
    add_material(obj, mat)
    return obj

parts = [body()]
# Tail: a fan with a notch at the back
parts.append(fin("Tail", [(0.38, 0.0), (0.56, 0.17), (0.52, 0.0), (0.56, -0.15)]))
# Dorsal and anal fin sit far back, typical for an archerfish
parts.append(fin("Dorsal fin", [(0.05, 0.15), (0.2, 0.26), (0.33, 0.07), (0.28, 0.08)]))
parts.append(fin("Anal fin", [(0.02, -0.15), (0.18, -0.25), (0.32, -0.07), (0.25, -0.08)]))
# Small side fins behind the head
for side in (-1, 1):
    f = fin(f"Pectoral fin {side}", [(-0.16, -0.04), (-0.04, -0.03), (-0.06, -0.12)], 0.015)
    f.location.x = side * 0.1
    f.rotation_euler.z = side * math.radians(25)
    parts.append(f)
# Big eyes, close to the mouth
for side in (-1, 1):
    parts.append(sphere(f"Eye {side}", 0.045, (side * 0.072, -0.27, 0.05), EYE))
    parts.append(sphere(f"Pupil {side}", 0.026, (side * 0.098, -0.285, 0.055), PUPIL, 6))

for obj in bpy.context.scene.objects:
    obj.select_set(obj in parts)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
fish = bpy.context.view_layer.objects.active
fish.name = "Head"
fish.data.name = "Archerfish"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# ---------- the rock it stands on ----------
mesh = bpy.data.meshes.new("Rock")
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.42)
for i, v in enumerate(bm.verts):
    x, y, z = v.co
    # Flat bottom on the ground, rough sides, flat-ish top
    bump = 1 + 0.1 * math.sin(x * 23 + y * 7) + 0.08 * math.cos(y * 19 - z * 11)
    v.co = Vector((x * bump, y * bump, max(0.0, z) * 0.6 * bump))
bm.to_mesh(mesh)
bm.free()
rock = new_object("Base", mesh)
add_material(rock, ROCK)
dark = add_material(rock, ROCK_DARK)
for poly in rock.data.polygons:
    if poly.center.z < 0.15:
        poly.material_index = dark

# The fish hangs above the rock, at the height of the HeadPivot of the tower (1.05)
fish.location.z = 1.05

def fix_normals(obj):
    # Every face must point outwards, Unity only draws the outside. Swapping two axes of the body
    # (see body()) turns the faces inside out, this turns them back.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()

# Only the fish: the rock is already right, and its flat bottom confuses the recalculation
fix_normals(fish)
for obj in (fish, rock):
    for poly in obj.data.polygons:
        poly.use_smooth = False

# ---------- save and export ----------
os.makedirs(os.path.dirname(FBX), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)

# Unity wants the fish with its origin in the middle: export it at (0, 0, 0)
fish.location.z = 0
for obj in bpy.context.scene.objects:
    obj.select_set(obj in (fish, rock))
bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_ALL',
                         axis_forward='-Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='FACE',
                         use_mesh_modifiers=True, add_leaf_bones=False)
fish.location.z = 1.05
print("exported", FBX)

if RENDER:
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_shadows = True
    scene.render.resolution_x, scene.render.resolution_y = 900, 600
    world = bpy.data.worlds.new("World")
    world.color = (0.05, 0.2, 0.3)
    scene.world = world
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    cam.location = (2.4, -2.2, 1.7)
    direction = Vector((0, 0, 0.6)) - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 50
    scene.camera = cam
    scene.render.filepath = RENDER
    bpy.ops.render.render(write_still=True)
    print("rendered", RENDER)
