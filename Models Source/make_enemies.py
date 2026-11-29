# Builds the plastic waste enemies and exports them to Assets/Models/Enemies.
# Run from the Depth Wars folder:
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python "Models Source\make_enemies.py"
# After "--": the names of the enemies to build (all when empty), and --preview <folder> for a picture of each.
#
# Every model is one object "Model" with its origin on the ground in the middle. Its front looks towards -Y,
# that is the way it walks along the path in Unity. The sizes are close to the blocks they replace.
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modellib import *
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = args[args.index("--preview") + 1] if "--preview" in args else None
ONLY = [a for a in args if not a.startswith("--") and a != PREVIEW]

ENEMIES = {}
def enemy(name, size):
    def register(build):
        ENEMIES[name] = (size, build)
        return build
    return register

def ring(name, center, radius, thickness, mat, normal_axis="Z", segments=14):
    # A closed ring (like a donut) made from a tube around a circle
    pts = []
    for k in range(segments + 1):
        a = 2 * math.pi * k / segments
        c, s = math.cos(a) * radius, math.sin(a) * radius
        offset = {"Z": (c, s, 0), "X": (0, c, s), "Y": (c, 0, s)}[normal_axis]
        pts.append((center[0] + offset[0], center[1] + offset[1], center[2] + offset[2]))
    return tube(name, pts, thickness, mat, 6)

def lump(obj, amount, seed=1.0):
    # Small dents and bumps, for crumpled plastic
    for v in obj.data.vertices:
        x, y, z = v.co
        f = 1 + amount * math.sin(x * 9 * seed + y * 5) * math.cos(y * 7 - z * 6 * seed)
        v.co = Vector((x * f, y * f, z * f))
    return obj

# ---------- Plastic Bottle (Normal) ----------
@enemy("Plastic Bottle", 1.0)
def plastic_bottle():
    clear, cap, label = material("Bottle plastic", (0.55, 0.8, 0.92), 0.15), material("Bottle cap", (0.15, 0.35, 0.85), 0.4), material("Bottle label", (0.95, 0.95, 0.95), 0.5)
    r = 0.27
    # Lying down, the cap in front: it rolls along the path
    bottle = tube("Bottle", [(0, 0.5, r), (0, 0.2, r), (0, -0.15, r), (0, -0.3, r * 0.75), (0, -0.4, r * 0.35)],
                  [r * 0.9, r, r, r * 0.75, r * 0.35], None, 12)
    set_materials(bottle, [clear, label], lambda c, n: 1 if -0.05 < c.y < 0.25 else 0)
    parts = [bottle, tube("Cap", [(0, -0.4, r), (0, -0.52, r)], r * 0.42, cap, 10)]
    for k in range(3):
        parts.append(ring(f"Ridge {k}", (0, 0.3 + k * 0.06, r), r * 0.98, 0.012, clear, "Y", 12))
    return join("Model", parts)

# ---------- Straw (Speedy) ----------
@enemy("Straw", 0.6)
def straw():
    red, white = material("Straw red", (0.9, 0.2, 0.2), 0.4), material("Straw white", (0.97, 0.97, 0.97), 0.4)
    # A bendy straw lying down, the short end bent up in front
    # Thicker than a real straw, else it can hardly be seen or clicked
    pts = [(0, 0.32, 0.09), (0, 0.1, 0.09), (0, -0.12, 0.09), (0, -0.2, 0.12), (0, -0.25, 0.2), (0, -0.27, 0.36)]
    s = tube("Straw", pts, 0.085, None, 8)
    return join("Model", [set_materials(s, [red, white], lambda c, n: int((c.y + c.z) * 20) % 2)])

# ---------- Bucket (Heavy) ----------
@enemy("Bucket", 1.4)
def bucket():
    plastic, inside, handle = material("Bucket plastic", (0.95, 0.55, 0.15), 0.5), material("Bucket inside", (0.55, 0.3, 0.08), 0.6), material("Bucket handle", (0.3, 0.3, 0.32), 0.4)
    wall = tube("Wall", [(0, 0, 0.0), (0, 0, 0.5), (0, 0, 1.05)], [0.42, 0.5, 0.58], plastic, 16)
    parts = [wall, sphere("Inside", 0.56, (0, 0, 1.06), inside, (1, 1, 0.02), 16)]
    parts.append(ring("Rim", (0, 0, 1.05), 0.6, 0.04, plastic, "Z", 16))
    parts.append(ring("Band", (0, 0, 0.35), 0.48, 0.03, plastic, "Z", 16))
    handle_pts = [(math.cos(a) * 0.6, 0, 0.95 + math.sin(a) * 0.45) for a in (math.radians(d) for d in range(0, 181, 20))]
    parts.append(tube("Handle", handle_pts, 0.025, handle, 5))
    return join("Model", parts)

# ---------- Six-Pack Rings (Mini Boss) ----------
@enemy("Six-Pack Rings", 2.2)
def six_pack_rings():
    plastic = material("Rings plastic", (0.85, 0.92, 0.82), 0.3)
    parts = []
    # Two rows of three rings, standing up a little tilted so they can be seen and hit
    for row in range(2):
        for col in range(3):
            parts.append(ring(f"Ring {row} {col}", ((col - 1) * 0.62, 0, 0.45 + row * 0.62), 0.32, 0.07, plastic, "Y", 16))
    parts.append(box("Strip", (1.9, 0.08, 0.1), (0, 0, 0.76), mat=plastic))
    model = join("Model", parts)
    model.rotation_euler.x = math.radians(-25)
    bpy.ops.object.transform_apply(rotation=True)
    # Keep it on the ground
    low = min(v.co.z for v in model.data.vertices)
    for v in model.data.vertices:
        v.co.z -= low
    return model

# ---------- Plastic Bag (Summoner) ----------
@enemy("Plastic Bag", 1.2)
def plastic_bag():
    plastic = material("Bag plastic", (0.92, 0.93, 0.95), 0.35)
    bag = sphere("Bag", 0.5, (0, 0, 0.5), plastic, (1.15, 0.55, 1.0), 14, 10)
    lump(bag, 0.07, 1.3)
    # Flat bottom and a wide, flat top, like a full shopping bag
    for v in bag.data.vertices:
        v.co.z = max(v.co.z, 0.06)
        if v.co.z > 0.8:
            v.co.z = 0.8 + (v.co.z - 0.8) * 0.3
    parts = [bag]
    for side in (-1, 1):
        pts = [(side * 0.28 + math.cos(a) * 0.15 * side, math.sin(a) * 0.04, 0.82 + math.sin(a) * 0.3) for a in (math.radians(d) for d in range(0, 181, 30))]
        parts.append(tube(f"Handle {side}", pts, 0.04, plastic, 5))
    return join("Model", parts)

# ---------- Fish Crate (Super Heavy) ----------
@enemy("Fish Crate", 1.9)
def fish_crate():
    plastic, dark = material("Crate plastic", (0.15, 0.45, 0.78), 0.5), material("Crate holes", (0.05, 0.12, 0.2), 0.6)
    w, l, h = 1.2, 1.75, 0.8
    parts = [box("Bottom", (w, l, 0.08), (0, 0, 0.04), mat=plastic)]
    # Four walls with rows of slots, the slots are dark blocks just in front of the wall
    for side in (-1, 1):
        parts.append(box(f"Long wall {side}", (0.06, l, h), (side * w / 2, 0, h / 2), mat=plastic))
        parts.append(box(f"Short wall {side}", (w, 0.06, h), (0, side * l / 2, h / 2), mat=plastic))
        for k in range(5):
            parts.append(box(f"Slot long {side} {k}", (0.02, 0.22, 0.12), (side * (w / 2 + 0.03), -0.6 + k * 0.3, 0.45), mat=dark))
        for k in range(3):
            parts.append(box(f"Slot short {side} {k}", (0.22, 0.02, 0.12), (-0.35 + k * 0.35, side * (l / 2 + 0.03), 0.45), mat=dark))
        parts.append(box(f"Grip {side}", (0.4, 0.02, 0.1), (0, side * (l / 2 + 0.03), 0.68), mat=dark))
    # Open at the top: only a thick edge around it
    for side in (-1, 1):
        parts.append(box(f"Rim long {side}", (0.12, l + 0.1, 0.06), (side * w / 2, 0, h), mat=plastic))
        parts.append(box(f"Rim short {side}", (w + 0.1, 0.12, 0.06), (0, side * l / 2, h), mat=plastic))
    parts.append(box("Floor", (w - 0.08, l - 0.08, 0.02), (0, 0, 0.09), mat=dark))
    return join("Model", parts)

# ---------- Jerrycan (Heavy Boss) ----------
@enemy("Jerrycan", 2.5)
def jerrycan():
    plastic, dark, cap = material("Can plastic", (0.8, 0.15, 0.1), 0.4), material("Can dark", (0.45, 0.07, 0.05), 0.5), material("Can cap", (0.2, 0.2, 0.22), 0.4)
    w, l, h = 0.9, 1.5, 1.9
    parts = [box("Can", (w, l, h), (0, 0, h / 2), mat=plastic)]
    # An X pressed into both sides
    for side in (-1, 1):
        for turn in (-34, 34):
            parts.append(box(f"Cross {side} {turn}", (0.03, 1.55, 0.14), (side * (w / 2 + 0.01), 0, h * 0.48), (turn, 0, 0), dark))
    # Three handles on top and a spout with a cap
    for k in range(3):
        y = 0.1 + (k - 1) * 0.35
        parts.append(tube(f"Handle {k}", [(0, y - 0.12, h), (0, y - 0.12, h + 0.2), (0, y + 0.12, h + 0.2), (0, y + 0.12, h)], 0.05, plastic, 6))
    parts.append(tube("Spout", [(0, -0.6, h - 0.05), (0, -0.62, h + 0.18)], 0.12, plastic, 10))
    parts.append(tube("Cap", [(0, -0.62, h + 0.18), (0, -0.62, h + 0.3)], 0.14, cap, 10))
    return join("Model", parts)

# ---------- Flip-Flop (Speedy Boss) ----------
@enemy("Flip-Flop", 1.6)
def flip_flop():
    sole, top, strap = material("Sole", (0.2, 0.65, 0.9), 0.5), material("Sole top", (0.95, 0.85, 0.3), 0.5), material("Strap", (0.95, 0.35, 0.5), 0.4)
    pts = [(0.08 * math.sin(t * math.pi), -0.75 + t * 1.5, 0.11) for t in (i / 10 for i in range(11))]
    widths = [0.18, 0.3, 0.36, 0.34, 0.3, 0.27, 0.28, 0.3, 0.3, 0.27, 0.18]
    s = tube("Sole", pts, widths, None, 10)
    for v in s.data.vertices:
        v.co.z = 0.11 + (v.co.z - 0.11) * 0.35
    set_materials(s, [sole, top], lambda c, n: 1 if n.z > 0.7 and c.z > 0.14 else 0)
    parts = [s]
    # The Y shaped strap, from between the toes to both sides
    for side in (-1, 1):
        parts.append(tube(f"Strap {side}", [(0.0, -0.45, 0.17), (side * 0.12, -0.3, 0.32), (side * 0.26, -0.05, 0.2), (side * 0.3, 0.0, 0.15)], 0.045, strap, 6))
    parts.append(sphere("Toe post", 0.05, (0, -0.45, 0.17), strap, segments=6))
    return join("Model", parts)

# ---------- Ghost Net (Summoner Boss) ----------
@enemy("Ghost Net", 2.8)
def ghost_net():
    rope, float_mat = material("Net rope", (0.35, 0.55, 0.45), 0.7), material("Net float", (1.0, 0.5, 0.1), 0.4)
    weed = material("Net weed", (0.2, 0.45, 0.25), 0.7)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.25)
    edges = [(Vector(e.verts[0].co), Vector(e.verts[1].co)) for e in bm.edges]
    bm.free()
    parts = []
    # A tangled ball: the ropes follow the edges of a rough sphere, a little out of shape
    for i, (a, b) in enumerate(edges):
        def bend(p):
            return Vector((p.x * (1 + 0.12 * math.sin(p.z * 3)), p.y * (1 + 0.1 * math.cos(p.x * 4)), p.z * 0.85 + 1.25))
        mid = (a + b) / 2 * (1.0 + 0.06 * math.sin(i))
        parts.append(tube(f"Rope {i}", [bend(a), bend(mid), bend(b)], 0.03, rope, 4))
    for k in range(6):
        a = k * 1.05
        p = Vector((math.cos(a) * 1.15, math.sin(a) * 1.15, 1.25 + math.sin(a * 2) * 0.6))
        parts.append(sphere(f"Float {k}", 0.16, p, float_mat, (1, 1, 0.75), 8))
    for k in range(5):
        a = k * 1.3 + 0.4
        base = Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 1.9))
        parts.append(tube(f"Weed {k}", [base, base + Vector((0.1, 0.05, 0.4)), base + Vector((-0.05, 0.1, 0.75))], [0.06, 0.04, 0.02], weed, 4))
    return join("Model", parts)

# ---------- Garden Chair (Elite Mini Boss) ----------
@enemy("Garden Chair", 2.3)
def garden_chair():
    plastic = material("Chair plastic", (0.93, 0.93, 0.9), 0.35)
    w, d, seat = 1.3, 1.2, 0.95
    parts = [box("Seat", (w, d, 0.1), (0, 0, seat), mat=plastic)]
    for x in (-1, 1):
        for y in (-1, 1):
            parts.append(tube(f"Leg {x} {y}", [(x * 0.55, y * 0.5, 0.0), (x * 0.58, y * 0.52, seat)], [0.07, 0.06], plastic, 6))
    # Back rest at the back (+Y) with slats, and arm rests
    for x in (-1, 1):
        parts.append(tube(f"Back post {x}", [(x * 0.58, 0.55, seat), (x * 0.6, 0.65, seat + 1.0)], 0.06, plastic, 6))
        parts.append(tube(f"Arm {x}", [(x * 0.62, -0.45, seat), (x * 0.65, -0.4, seat + 0.35), (x * 0.65, 0.55, seat + 0.4)], 0.05, plastic, 6))
    for k in range(3):
        parts.append(box(f"Slat {k}", (1.15, 0.06, 0.18), (0, 0.6 + k * 0.03, seat + 0.4 + k * 0.25), (-8, 0, 0), plastic))
    return join("Model", parts)

# ---------- Plastic Soup (Final Boss) ----------
@enemy("Plastic Soup", 3.2)
def plastic_soup():
    soup = material("Soup", (0.45, 0.42, 0.3), 0.7)
    colors = [material(f"Junk {k}", c, 0.4) for k, c in enumerate([(0.9, 0.2, 0.2), (0.2, 0.5, 0.9), (0.95, 0.85, 0.2), (0.95, 0.95, 0.95), (0.3, 0.75, 0.35), (0.95, 0.5, 0.1)])]
    glow = material("Soup eyes", (1.0, 0.85, 0.2), 0.2)
    blob = sphere("Blob", 1.5, (0, 0, 1.35), soup, (1.0, 1.05, 0.9), 18, 12)
    lump(blob, 0.09, 0.7)
    parts = [blob]
    # Junk sticking out all over: bottles, caps, rings and bags
    golden = math.pi * (3 - math.sqrt(5))
    for k in range(26):
        z = 1 - 2 * (k + 0.5) / 26
        r = math.sqrt(1 - z * z)
        a = golden * k
        d = Vector((math.cos(a) * r, math.sin(a) * r, z))
        if d.z < -0.5 or d.y < -0.8:
            continue  # nothing under it and keep the face free
        p = Vector((d.x * 1.45, d.y * 1.5, d.z * 1.25 + 1.35))
        mat = colors[k % len(colors)]
        kind = k % 4
        if kind == 0:
            parts.append(tube(f"Bottle {k}", [p - d * 0.2, p + d * 0.3, p + d * 0.45], [0.14, 0.14, 0.06], mat, 8))
        elif kind == 1:
            parts.append(tube(f"Cap {k}", [p, p + d * 0.08], 0.12, mat, 8))
        elif kind == 2:
            parts.append(ring(f"Ring {k}", tuple(p + d * 0.05), 0.18, 0.04, mat, "X" if abs(d.x) > 0.5 else "Y", 10))
        else:
            parts.append(lump(sphere(f"Bag {k}", 0.22, tuple(p + d * 0.08), mat, (1.2, 1, 0.8), 8), 0.12))
    # Two angry eyes in front, far enough out that the bumps of the blob don't cover them
    for side in (-1, 1):
        parts.append(sphere(f"Eye {side}", 0.22, (side * 0.45, -1.72, 1.75), glow, (1, 0.6, 0.8), 8))
        parts.append(box(f"Brow {side}", (0.55, 0.14, 0.12), (side * 0.45, -1.8, 2.02), (0, side * 18, 0), material("Soup dark", (0.2, 0.18, 0.12), 0.7)))
    return join("Model", parts)

# ---------- build ----------
for name, (size, build) in ENEMIES.items():
    if ONLY and name not in ONLY:
        continue
    reset()
    model = build()
    model.name = "Model"
    dims = model.dimensions
    print(f"SIZE {name}: {dims.x:.2f} x {dims.y:.2f} x {dims.z:.2f} (block was {size})")
    file_name = name.replace(" ", "").replace("-", "")
    os.makedirs(os.path.join(HERE, "Enemies"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "Enemies", file_name + ".blend"))
    if PREVIEW:
        render_preview(os.path.join(PREVIEW, name + ".png"), target_z=size * 0.45, distance=max(0.8, size * 0.75))
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == model)
    path = os.path.join(ROOT, "Assets", "Models", "Enemies", file_name + ".fbx")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_ALL',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='FACE', add_leaf_bones=False)
