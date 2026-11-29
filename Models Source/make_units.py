# Builds the small fish the Sea Anemone sends out (the units of the Barracks) and exports them to Assets/Models/Units.
# Run from the Depth Wars folder:
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python "Models Source\make_units.py"
# After "--": the names of the units to build (all when empty), and --preview <folder> for a picture of each.
#
# Every model is one object "Model" with its origin on the ground in the middle, the fish swims a little above it.
# The front looks towards -Y, that is the way the unit swims in Unity. Every level is a bigger and stronger fish.
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modellib import *

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = args[args.index("--preview") + 1] if "--preview" in args else None
ONLY = [a for a in args if not a.startswith("--") and a != PREVIEW]

UNITS = {}
def unit(prefab, name, size):
    def register(build):
        UNITS[prefab] = (name, size, build)
        return build
    return register

def white():
    return material("Eye", (0.98, 0.98, 0.95), 0.2)

def black():
    return material("Pupil", (0.02, 0.02, 0.02), 0.2)

def lift(obj, height):
    # The fish swims this high above the ground
    for v in obj.data.vertices:
        v.co.z += height
    return obj

# ---------- Rookie: Sardine ----------
@unit("Rookie", "Sardine", 0.5)
def sardine():
    back, side = material("Sardine back", (0.25, 0.45, 0.6), 0.3), material("Sardine side", (0.85, 0.9, 0.92), 0.25)
    b = body("Body", 0.7, 0.2, 0.14, front=0.5, back=0.5)
    set_materials(b, [back, side], lambda c, n: 0 if c.z > 0.02 else 1)
    parts = [b, fin("Tail", [(0.3, 0.0), (0.42, 0.1), (0.38, 0.0), (0.42, -0.1)], back, 0.015),
             fin("Back fin", [(-0.04, 0.07), (0.04, 0.15), (0.08, 0.07)], back, 0.015)]
    parts += eyes("Sardine", -0.24, 0.02, 0.05, 0.022, white(), black())
    return lift(join("Model", parts), 0.3)

# ---------- Soldier: Mackerel ----------
@unit("Soldier", "Mackerel", 0.55)
def mackerel():
    back, side, stripe = material("Mackerel back", (0.15, 0.45, 0.4), 0.3), material("Mackerel side", (0.88, 0.9, 0.85), 0.25), material("Mackerel stripe", (0.06, 0.15, 0.15), 0.4)
    b = body("Body", 0.85, 0.22, 0.16, front=0.5, back=0.55)
    # Wavy dark lines on the back
    set_materials(b, [back, side, stripe], lambda c, n: 1 if c.z < 0.0 else (2 if int((c.y + 0.03 * math.sin(c.x * 40)) * 22) % 2 == 0 else 0))
    parts = [b, fin("Tail", [(0.36, 0.0), (0.52, 0.13), (0.46, 0.0), (0.52, -0.13)], back, 0.015),
             fin("Back fin", [(-0.08, 0.08), (0.0, 0.17), (0.06, 0.08)], back, 0.015),
             fin("Back fin 2", [(0.16, 0.06), (0.2, 0.12), (0.24, 0.05)], back, 0.015)]
    parts += eyes("Mackerel", -0.29, 0.02, 0.055, 0.024, white(), black())
    return lift(join("Model", parts), 0.32)

# ---------- Guard: Grouper ----------
@unit("Guard", "Grouper", 0.65)
def grouper():
    skin, spot = material("Grouper skin", (0.55, 0.42, 0.3), 0.6), material("Grouper spot", (0.3, 0.22, 0.15), 0.6)
    fin_mat = material("Grouper fin", (0.45, 0.33, 0.22), 0.6)
    b = body("Body", 0.95, 0.42, 0.32, front=0.35, back=0.45, flat_back=1.0)
    set_materials(b, [skin, spot], lambda c, n: 1 if (int(c.x * 25) + int(c.y * 25) + int(c.z * 25)) % 4 == 0 else 0)
    parts = [b, fin("Tail", [(0.4, 0.0), (0.58, 0.18), (0.6, -0.18)], fin_mat, 0.025),
             fin("Back fin", [(-0.2, 0.17), (-0.05, 0.3), (0.25, 0.26), (0.3, 0.12)], fin_mat, 0.02),
             fin("Belly fin", [(0.05, -0.17), (0.2, -0.27), (0.3, -0.12)], fin_mat, 0.02),
             # Big lower jaw, groupers have a wide mouth
             box("Jaw", (0.2, 0.12, 0.06), (0, -0.43, -0.07), (10, 0, 0), spot)]
    parts += eyes("Grouper", -0.33, 0.07, 0.11, 0.035, white(), black())
    return lift(join("Model", parts), 0.38)

# ---------- Knight: Barracuda ----------
@unit("Knight", "Barracuda", 0.75)
def barracuda():
    back, side, bar = material("Barracuda back", (0.4, 0.48, 0.55), 0.3), material("Barracuda side", (0.88, 0.9, 0.92), 0.2), material("Barracuda bar", (0.2, 0.25, 0.3), 0.4)
    b = body("Body", 1.35, 0.2, 0.16, front=0.6, back=0.45, snout_up=0.0)
    set_materials(b, [back, side, bar], lambda c, n: 1 if c.z < -0.01 else (2 if int((c.y + 1) * 9) % 2 == 0 and -0.3 < c.y < 0.45 else 0))
    parts = [b, fin("Tail", [(0.6, 0.0), (0.8, 0.17), (0.72, 0.0), (0.8, -0.17)], back, 0.02),
             fin("Back fin", [(-0.1, 0.08), (-0.02, 0.18), (0.04, 0.08)], back, 0.015),
             fin("Back fin 2", [(0.3, 0.06), (0.36, 0.13), (0.42, 0.05)], back, 0.015),
             # Long underbite with teeth
             box("Jaw", (0.08, 0.22, 0.04), (0, -0.62, -0.035), (4, 0, 0), side)]
    for k in range(4):
        parts.append(cone(f"Tooth {k}", (0.025 * (1 if k % 2 else -1), -0.56 - k * 0.035, -0.02), (0.025 * (1 if k % 2 else -1), -0.56 - k * 0.035, 0.03), 0.012, 0.0, white(), 4))
    parts += eyes("Barracuda", -0.47, 0.03, 0.055, 0.026, white(), black())
    return lift(join("Model", parts), 0.4)

# ---------- Elite: Parrotfish ----------
@unit("Elite", "Parrotfish", 0.85)
def parrotfish():
    teal, pink, yellow = material("Parrot teal", (0.15, 0.7, 0.65), 0.4), material("Parrot pink", (0.95, 0.5, 0.65), 0.4), material("Parrot yellow", (0.98, 0.85, 0.3), 0.4)
    b = body("Body", 1.1, 0.5, 0.32, front=0.3, back=0.5, flat_back=1.0)
    # Scales in two colours, a pink face
    set_materials(b, [teal, pink], lambda c, n: 1 if c.y < -0.32 or (int(c.y * 30) + int(c.z * 30)) % 3 == 0 else 0)
    parts = [b, fin("Tail", [(0.48, 0.0), (0.7, 0.22), (0.62, 0.0), (0.7, -0.22)], pink, 0.025),
             fin("Back fin", [(-0.25, 0.2), (-0.1, 0.32), (0.3, 0.28), (0.35, 0.14)], yellow, 0.02),
             fin("Belly fin", [(0.1, -0.2), (0.25, -0.3), (0.35, -0.14)], yellow, 0.02),
             # The beak that gives it its name
             cone("Beak", (0, -0.5, -0.03), (0, -0.62, -0.04), 0.09, 0.03, material("Parrot beak", (0.95, 0.95, 0.85), 0.3), 6)]
    for side in (-1, 1):
        parts.append(fin(f"Side fin {side}", [(-0.2, 0.0), (-0.05, 0.08), (-0.02, -0.06)], yellow, 0.015, x=side * 0.15, rot=(0, 0, side * 25)))
    parts += eyes("Parrot", -0.37, 0.09, 0.12, 0.04, white(), black())
    return lift(join("Model", parts), 0.45)

# ---------- Champion: Manta Ray ----------
@unit("Champion", "Manta Ray", 1.0)
def manta_ray():
    top, belly = material("Manta top", (0.12, 0.15, 0.22), 0.4), material("Manta belly", (0.92, 0.92, 0.9), 0.4)
    # Wide flat wings, they lie flat: the points are (x, y)
    wing = [(0.0, -0.4), (0.35, -0.2), (0.95, 0.15), (0.4, 0.22), (0.15, 0.35), (0.0, 0.4),
            (-0.15, 0.35), (-0.4, 0.22), (-0.95, 0.15), (-0.35, -0.2)]
    w = fin("Wings", wing, None, 0.12, plane="XY")
    # Thick in the middle, thin at the wing tips
    for v in w.data.vertices:
        v.co.z *= 1.0 - 0.8 * min(1.0, abs(v.co.x) / 0.95)
        v.co.z += 0.12 * (1.0 - min(1.0, abs(v.co.x) / 0.95)) ** 2 * (1 if v.co.z > 0 else -0.3)
    # By height and not by the direction of the face: join() may still turn faces round after this
    set_materials(w, [top, belly], lambda c, n: 0 if c.z >= 0 else 1)
    parts = [w, body("Back", 0.75, 0.16, 0.36, front=0.2, back=0.6)]
    set_materials(parts[-1], [top], lambda c, n: 0)
    # The two horn-like fins in front of the mouth, and a long thin tail
    for side in (-1, 1):
        parts.append(tube(f"Head fin {side}", [(side * 0.2, -0.33, 0.0), (side * 0.22, -0.48, -0.02), (side * 0.17, -0.55, -0.05)], [0.05, 0.04, 0.025], top, 5))
    parts.append(tube("Tail", [(0, 0.38, 0.0), (0, 0.7, 0.02), (0, 0.95, 0.05)], [0.03, 0.015, 0.006], top, 4))
    parts += eyes("Manta", -0.3, 0.04, 0.2, 0.03, white(), black())
    return lift(join("Model", parts), 0.5)

# ---------- build ----------
for prefab, (name, size, build) in UNITS.items():
    if ONLY and prefab not in ONLY and name not in ONLY:
        continue
    reset()
    model = build()
    model.name = "Model"
    d = model.dimensions
    print(f"SIZE {prefab} ({name}): {d.x:.2f} x {d.y:.2f} x {d.z:.2f}, old block {size}")
    file_name = name.replace(" ", "")
    os.makedirs(os.path.join(HERE, "Units"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "Units", file_name + ".blend"))
    if PREVIEW:
        render_preview(os.path.join(PREVIEW, name + ".png"), target_z=0.4, distance=0.75)
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == model)
    path = os.path.join(ROOT, "Assets", "Models", "Units", file_name + ".fbx")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_ALL',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='FACE', add_leaf_bones=False)
