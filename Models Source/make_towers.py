# Builds the sea creature towers and exports them to Assets/Models/Towers. The Archerfish has its own script.
# Run from the Depth Wars folder:
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python "Models Source\make_towers.py"
# After "--": the names of the towers to build (all when empty), and --preview <folder> for a picture of each.
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modellib import *

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = args[args.index("--preview") + 1] if "--preview" in args else None
ONLY = [a for a in args if not a.startswith("--") and a != PREVIEW]

ROCK = [material("Rock", (0.33, 0.38, 0.43), 0.9), material("Rock dark", (0.22, 0.26, 0.31), 0.9)]
EYE = material("Eye", (0.98, 0.98, 0.95), 0.2)
PUPIL = material("Pupil", (0.02, 0.02, 0.02), 0.2)

TOWERS = {}
def tower(name, pivot):
    def register(build):
        TOWERS[name] = (pivot, build)
        return build
    return register

def wave(t, amount):
    return math.sin(t * math.pi * 2) * amount

# ---------- Shark (Melee) ----------
@tower("Shark", 0.5)
def shark():
    top, belly = material("Shark grey", (0.42, 0.5, 0.58), 0.5), material("Shark belly", (0.92, 0.93, 0.92), 0.5)
    dark = material("Shark gills", (0.15, 0.17, 0.2))
    b = body("Body", 1.05, 0.3, 0.28, front=0.5, back=0.55, snout_up=0.02, flat_back=1.0)
    set_materials(b, [top, belly], lambda c, n: 1 if c.z < -0.03 else 0)
    parts = [b,
        fin("Dorsal fin", [(-0.08, 0.12), (0.02, 0.36), (0.12, 0.1)], top, 0.03),
        fin("Tail", [(0.42, 0.0), (0.62, 0.3), (0.56, 0.02), (0.6, -0.16)], top, 0.03),
        fin("Small fin", [(0.28, 0.06), (0.34, 0.14), (0.38, 0.05)], top, 0.02)]
    for side in (-1, 1):
        parts.append(fin(f"Side fin {side}", [(-0.15, 0.0), (0.05, 0.0), (0.12, 0.3)], top, 0.025, x=0, rot=(0, 0, 0), plane="XY"))
        parts[-1].location = (side * 0.1, 0, -0.08)
        parts[-1].scale.x = side
        parts[-1].rotation_euler.y = side * math.radians(-15)
        for k in range(3):
            parts.append(box(f"Gill {side} {k}", (0.01, 0.015, 0.09), (side * 0.12, -0.2 + k * 0.04, 0.0), mat=dark))
    parts.append(box("Mouth", (0.16, 0.08, 0.012), (0, -0.37, -0.07), (8, 0, 0), dark))
    parts += eyes("Shark", -0.33, 0.04, 0.085, 0.025, PUPIL, PUPIL)
    head = join("Head", parts)
    base = rock("Base", 0.42, 0.18, ROCK, seed=1.3)
    return base, head

# ---------- Pistol Shrimp (Sniper, on cliffs) ----------
@tower("Pistol Shrimp", 1.25)
def pistol_shrimp():
    shell, claw = material("Shrimp shell", (0.95, 0.42, 0.22), 0.4), material("Shrimp claw", (0.98, 0.6, 0.3), 0.4)
    stripe = material("Shrimp stripe", (1, 0.9, 0.8), 0.4)
    parts = [sphere("Head shell", 0.15, (0, -0.08, 0.02), shell, (0.85, 1.6, 0.9), 10)]
    # Tail: segments that get smaller and bend down, then a fan
    for k in range(5):
        t = k / 4
        parts.append(sphere(f"Tail {k}", 0.11 * (1 - 0.35 * t), (0, 0.16 + k * 0.09, 0.02 - 0.06 * t * t), shell if k % 2 else stripe, (0.9, 0.9, 0.85), 8))
    for side in (-1, 0, 1):
        parts.append(fin(f"Tail fan {side}", [(0.52, -0.04), (0.66, -0.05 + side * 0.0), (0.62, -0.12)], shell, 0.02, x=side * 0.05))
    # The big claw that snaps a bubble, on the right, and a small one on the left
    parts.append(tube("Big arm", [(0.08, -0.2, -0.04), (0.14, -0.3, -0.02), (0.13, -0.38, 0.0)], 0.035, claw))
    parts.append(sphere("Big claw", 0.1, (0.13, -0.47, 0.01), claw, (0.85, 1.4, 0.8), 8))
    parts.append(sphere("Big claw tip", 0.05, (0.13, -0.6, -0.01), shell, (0.8, 1.2, 0.7), 6))
    parts.append(tube("Small arm", [(-0.07, -0.2, -0.05), (-0.1, -0.32, -0.04), (-0.1, -0.4, -0.03)], 0.02, claw))
    parts.append(sphere("Small claw", 0.04, (-0.1, -0.44, -0.03), claw, (0.8, 1.4, 0.8), 6))
    for side in (-1, 1):
        parts.append(tube(f"Antenna {side}", [(side * 0.04, -0.3, 0.06), (side * 0.12, -0.45, 0.16), (side * 0.2, -0.52, 0.28)], [0.012, 0.009, 0.005], shell, 4))
        parts.append(tube(f"Eye stalk {side}", [(side * 0.04, -0.27, 0.07), (side * 0.06, -0.3, 0.12)], 0.015, shell, 5))
        parts.append(sphere(f"Eye {side}", 0.025, (side * 0.06, -0.3, 0.13), PUPIL, segments=6))
        for k in range(4):
            y = -0.12 + k * 0.08
            parts.append(tube(f"Leg {side} {k}", [(side * 0.08, y, -0.06), (side * 0.15, y, -0.12), (side * 0.17, y + 0.02, -0.2)], 0.012, claw, 4))
    head = join("Head", parts)
    # A tall rock pillar, the shrimp sits high to see far
    base = rock("Base", 0.3, 0.98, ROCK, seed=0.7, subdivisions=2)
    return base, head

# ---------- Lionfish (Gatling) ----------
@tower("Lionfish", 0.8)
def lionfish():
    red, white = material("Lionfish red", (0.75, 0.22, 0.15), 0.5), material("Lionfish white", (0.97, 0.93, 0.85), 0.5)
    spine_mat = material("Lionfish spine", (0.9, 0.55, 0.45), 0.5)
    b = body("Body", 0.7, 0.3, 0.18, front=0.4, back=0.5, snout_up=0.02)
    set_materials(b, [red, white], lambda c, n: 0 if int((c.y + 1) * 14) % 2 == 0 else 1)
    parts = [b]
    # Long spines on the back, like a crown
    for k in range(9):
        y = -0.18 + k * 0.05
        h = 0.32 - abs(k - 3) * 0.03
        parts.append(cone(f"Spine {k}", (0, y, 0.1), (0, y + 0.1, 0.1 + h), 0.012, 0.0, spine_mat, 4))
    # Big fans on the sides, made of spines with a skin between them
    for side in (-1, 1):
        for k in range(7):
            a = math.radians(-60 + k * 20)
            tip = (side * (0.1 + 0.3 * math.cos(a) * 0.5), 0.1 + 0.32 * math.cos(a), -0.02 + 0.3 * math.sin(a))
            parts.append(cone(f"Fan spine {side} {k}", (side * 0.08, -0.05, -0.02), tip, 0.01, 0.0, red if k % 2 else white, 4))
        fan = [(-0.05, -0.02)] + [(0.1 + 0.3 * math.cos(math.radians(-60 + k * 20)), -0.02 + 0.28 * math.sin(math.radians(-60 + k * 20))) for k in range(7)]
        parts.append(fin(f"Fan skin {side}", fan, spine_mat, 0.01, x=side * 0.12, rot=(0, 0, side * 18)))
    parts.append(fin("Tail", [(0.3, 0.0), (0.46, 0.13), (0.48, -0.12)], white, 0.02))
    parts += eyes("Lionfish", -0.2, 0.06, 0.07, 0.03, EYE, PUPIL)
    head = join("Head", parts)
    base = rock("Base", 0.4, 0.4, ROCK, seed=1.1)
    return base, head

# ---------- Pufferfish (Splash) ----------
@tower("Pufferfish", 0.85)
def pufferfish():
    skin, belly = material("Puffer skin", (0.85, 0.72, 0.38), 0.6), material("Puffer belly", (0.97, 0.95, 0.88), 0.6)
    spot, spike_mat = material("Puffer spot", (0.45, 0.33, 0.18), 0.6), material("Puffer spike", (0.95, 0.9, 0.75), 0.5)
    b = sphere("Body", 0.3, (0, 0, 0), None, (1.0, 1.1, 0.95), 14, 10)
    set_materials(b, [skin, belly, spot], lambda c, n: 1 if c.z < -0.08 else (2 if int((c.x * 9) + (c.y * 9)) % 4 == 0 and c.z > 0.05 else 0))
    parts = [b]
    # Spikes all over, pointing out from the middle
    golden = math.pi * (3 - math.sqrt(5))
    for k in range(46):
        z = 1 - 2 * (k + 0.5) / 46
        r = math.sqrt(1 - z * z)
        a = golden * k
        d = Vector((math.cos(a) * r, math.sin(a) * r * 1.1, z * 0.95)).normalized()
        if d.y < -0.75:
            continue  # keep the face free
        base_point = Vector((d.x * 0.29, d.y * 0.32, d.z * 0.28))
        parts.append(cone(f"Spike {k}", base_point, base_point + d * 0.09, 0.022, 0.0, spike_mat, 4))
    parts.append(fin("Tail", [(0.3, 0.0), (0.42, 0.1), (0.42, -0.1)], skin, 0.02))
    parts.append(fin("Top fin", [(0.18, 0.2), (0.26, 0.26), (0.28, 0.16)], skin, 0.02))
    for side in (-1, 1):
        parts.append(fin(f"Side fin {side}", [(-0.02, 0.0), (0.08, 0.06), (0.08, -0.06)], skin, 0.015, x=side * 0.29, rot=(0, 0, side * 30)))
    parts.append(tube("Mouth", [(0, -0.33, -0.04), (0, -0.37, -0.04)], 0.035, material("Puffer mouth", (0.85, 0.45, 0.4)), 8))
    parts += eyes("Puffer", -0.24, 0.1, 0.13, 0.055, EYE, PUPIL)
    head = join("Head", parts)
    base = rock("Base", 0.42, 0.45, ROCK, seed=0.9)
    return base, head

# ---------- Octopus (Slow, sprays ink) ----------
@tower("Octopus", 0.7)
def octopus():
    skin, light = material("Octopus skin", (0.62, 0.28, 0.58), 0.5), material("Octopus light", (0.85, 0.55, 0.78), 0.5)
    mantle = sphere("Mantle", 0.22, (0, 0.06, 0.16), None, (0.9, 1.15, 1.2), 12, 9, rot=(-20, 0, 0))
    set_materials(mantle, [skin, light], lambda c, n: 1 if (int(c.x * 30) + int(c.z * 30)) % 5 == 0 else 0)
    parts = [mantle, sphere("Under head", 0.2, (0, -0.02, -0.04), skin, (1.0, 1.0, 0.7), 10)]
    # Eight arms that hang down, curl out and turn up at the tips
    for k in range(8):
        a = math.radians(22.5 + k * 45)
        pts, radii = [], []
        for i in range(9):
            t = i / 8
            r = 0.12 + 0.36 * t
            z = -0.1 - 0.38 * math.sin(t * math.pi * 0.85) + 0.1 * t * t
            twist = a + 0.5 * t * (1 if k % 2 else -1)
            pts.append((math.cos(twist) * r, math.sin(twist) * r, z))
            radii.append(0.055 * (1 - 0.85 * t))
        parts.append(tube(f"Arm {k}", pts, radii, skin if k % 2 else light, 6))
    parts += eyes("Octopus", -0.17, 0.08, 0.11, 0.045, material("Octopus eye", (0.95, 0.85, 0.4), 0.3), PUPIL)
    head = join("Head", parts)
    base = rock("Base", 0.4, 0.22, ROCK, seed=1.5)
    return base, head

# ---------- Electric Eel (Railgunner, on cliffs) ----------
@tower("Electric Eel", 1.05)
def electric_eel():
    skin, belly = material("Eel skin", (0.24, 0.26, 0.2), 0.5), material("Eel belly", (0.92, 0.55, 0.2), 0.5)
    spark = material("Eel spark", (0.4, 0.95, 1.0), 0.2)
    pts, radii = [], []
    for i in range(18):
        t = i / 17
        pts.append((wave(t * 1.1, 0.1), -0.45 + t * 1.0, wave(t * 0.7, 0.03)))
        # Thick behind the head, thin at the end of the tail
        radii.append(0.11 * (1 - 0.8 * t ** 1.4))
    eel = tube("Body", pts, radii, None, 10)
    set_materials(eel, [skin, belly, spark], lambda c, n: 1 if n.z < -0.5 else (2 if 0 < (c.y + 0.32) % 0.22 < 0.035 and n.z > 0.3 else 0))
    parts = [eel, sphere("Head", 0.11, (0, -0.47, 0.0), skin, (1.0, 1.25, 0.85), 10)]
    # Long fin under the tail, real electric eels swim with it
    parts.append(fin("Belly fin", [(-0.1, -0.09), (0.5, -0.05), (0.52, -0.02), (-0.1, -0.06)], belly, 0.015))
    parts += eyes("Eel", -0.52, 0.045, 0.06, 0.02, EYE, PUPIL)
    head = join("Head", parts)
    base_rock = rock("Pillar", 0.28, 0.8, ROCK, seed=1.7)
    crystals = [cone(f"Crystal {k}", (math.cos(k * 2.1) * 0.12, math.sin(k * 2.1) * 0.12, 0.6), (math.cos(k * 2.1) * 0.2, math.sin(k * 2.1) * 0.2, 0.85), 0.05, 0.0, spark, 5) for k in range(3)]
    base = join("Base", [base_rock] + crystals)
    return base, head

# ---------- Jellyfish (Poison) ----------
@tower("Jellyfish", 1.0)
def jellyfish():
    bell_mat, rim = material("Jelly bell", (0.82, 0.58, 0.92), 0.25), material("Jelly rim", (0.95, 0.8, 1.0), 0.25)
    sting = material("Jelly sting", (0.65, 0.92, 0.3), 0.3)
    bell = sphere("Bell", 0.34, (0, 0, 0.05), None, (1.0, 1.0, 0.75), 14, 8)
    for v in bell.data.vertices:
        if v.co.z < 0.05:
            v.co.z = 0.05 - (0.05 - v.co.z) * 0.15
    set_materials(bell, [bell_mat, rim], lambda c, n: 1 if c.z < 0.08 else 0)
    parts = [bell]
    # Thin stinging tentacles around the edge, and four thick frilly arms in the middle
    for k in range(10):
        a = math.radians(k * 36)
        pts = [(math.cos(a) * 0.3 + wave(t, 0.03), math.sin(a) * 0.3, 0.02 - t * 0.55) for t in (i / 6 for i in range(7))]
        parts.append(tube(f"Tentacle {k}", pts, [0.014 - i * 0.0015 for i in range(7)], sting, 4))
    for k in range(4):
        a = math.radians(45 + k * 90)
        pts = [(math.cos(a) * (0.05 + t * 0.06), math.sin(a) * (0.05 + t * 0.06) + wave(t * 1.5, 0.03), 0.02 - t * 0.45) for t in (i / 6 for i in range(7))]
        parts.append(tube(f"Arm {k}", pts, [0.045 - i * 0.005 for i in range(7)], rim, 6))
    head = join("Head", parts)
    base = rock("Base", 0.36, 0.3, ROCK, seed=2.1)
    return base, head

# ---------- Dolphin (Booster) ----------
@tower("Dolphin", 0.95)
def dolphin():
    top, belly = material("Dolphin grey", (0.48, 0.58, 0.68), 0.35), material("Dolphin belly", (0.88, 0.9, 0.92), 0.4)
    b = body("Body", 1.0, 0.27, 0.25, front=0.45, back=0.6, snout_up=0.03, flat_back=1.0)
    set_materials(b, [top, belly], lambda c, n: 1 if c.z < -0.04 else 0)
    parts = [b, tube("Beak", [(0, -0.46, -0.02), (0, -0.58, -0.035)], [0.04, 0.03], top, 8),
             sphere("Forehead", 0.11, (0, -0.36, 0.04), top, (1.0, 1.2, 0.9), 8),
             fin("Dorsal fin", [(-0.02, 0.1), (0.14, 0.32), (0.16, 0.26), (0.14, 0.09)], top, 0.03)]
    # Thin tail stock that ends in the flat fluke
    parts.append(tube("Tail stock", [(0, 0.3, 0.0), (0, 0.4, 0.0), (0, 0.48, 0.0)], [0.07, 0.045, 0.03], top, 8))
    # Flat fins take (x, y) points: sideways and along the body
    parts.append(fin("Tail", [(0.0, 0.42), (0.2, 0.6), (0.0, 0.54), (-0.2, 0.6)], top, 0.03, plane="XY"))
    for side in (-1, 1):
        f = fin(f"Flipper {side}", [(-0.2, 0.0), (-0.1, 0.0), (-0.04, 0.17)], top, 0.025, plane="XY")
        f.location = (side * 0.1, 0, -0.08)
        f.scale.x = side
        f.rotation_euler.y = side * math.radians(-25)
        parts.append(f)
    parts += eyes("Dolphin", -0.32, 0.0, 0.1, 0.02, PUPIL, PUPIL)
    head = join("Head", parts)
    base = rock("Base", 0.4, 0.4, ROCK, seed=0.6)
    return base, head

# ---------- Oyster (Farm, makes pearls) ----------
@tower("Oyster", 0.5)
def oyster():
    outer, inner = material("Oyster shell", (0.55, 0.5, 0.45), 0.8), material("Oyster inside", (0.88, 0.86, 0.84), 0.3)
    pearl = material("Pearl", (0.98, 0.97, 0.95), 0.1)
    def shell(name, z, flip, tilt):
        s = sphere(name, 0.4, (0, 0, 0), None, (1.0, 0.85, 0.28), 14, 8)
        for v in s.data.vertices:
            # Wavy edge
            a = math.atan2(v.co.y, v.co.x)
            v.co.x *= 1 + 0.06 * math.sin(a * 7)
            v.co.y *= 1 + 0.06 * math.sin(a * 7)
            if (v.co.z > 0) == (flip > 0):
                v.co.z *= 0.25
        s.location = (0, 0.05, z)
        s.rotation_euler.x = math.radians(tilt)
        return set_materials(s, [outer, inner], lambda c, n: 1 if (n.z * flip) > 0.5 and abs(c.z) < 0.06 else 0)
    parts = [shell("Bottom shell", -0.18, 1, 0), shell("Top shell", -0.02, -1, -28),
             sphere("Pearl", 0.09, (0, -0.02, -0.12), pearl, segments=12)]
    head = join("Head", parts)
    base = rock("Base", 0.48, 0.2, ROCK, seed=1.9)
    return base, head

# ---------- Sea Anemone (Barracks, sends out small fish) ----------
@tower("Sea Anemone", 0.85)
def sea_anemone():
    stalk_mat, ring = material("Anemone stalk", (0.85, 0.35, 0.25), 0.5), material("Anemone ring", (0.95, 0.55, 0.35), 0.5)
    tentacle, tip = material("Anemone tentacle", (0.95, 0.5, 0.65), 0.4), material("Anemone tip", (1.0, 0.85, 0.9), 0.4)
    stalk = tube("Stalk", [(0, 0, 0.18), (0, 0, 0.45), (0, 0, 0.72), (0, 0, 0.82)], [0.32, 0.26, 0.28, 0.36], None, 12)
    set_materials(stalk, [stalk_mat, ring], lambda c, n: 1 if int(c.z * 18) % 3 == 0 else 0)
    base = join("Base", [rock("Rock", 0.45, 0.2, ROCK, seed=0.8), stalk])
    # Head: the crown of tentacles on top of the stalk, it doesn't have to turn
    parts = [sphere("Mouth disc", 0.33, (0, 0, -0.02), ring, (1, 1, 0.15), 12)]
    for k in range(26):
        layer = k % 2
        a = math.radians(k * (360 / 26) + layer * 7)
        r0 = 0.12 + layer * 0.14
        length = 0.32 - layer * 0.06
        pts = [(math.cos(a) * (r0 + t * 0.2), math.sin(a) * (r0 + t * 0.2), t * length - 0.04 * t * t) for t in (i / 4 for i in range(5))]
        parts.append(tube(f"Tentacle {k}", pts, [0.035, 0.032, 0.028, 0.022, 0.015], tentacle, 5))
        parts.append(sphere(f"Tip {k}", 0.022, pts[-1], tip, segments=6))
    head = join("Head", parts)
    return base, head

# ---------- build ----------
for name, (pivot, build) in TOWERS.items():
    if ONLY and name not in ONLY:
        continue
    reset()
    ROCK[:] = [material("Rock", (0.33, 0.38, 0.43), 0.9), material("Rock dark", (0.22, 0.26, 0.31), 0.9)]
    EYE, PUPIL = material("Eye", (0.98, 0.98, 0.95), 0.2), material("Pupil", (0.02, 0.02, 0.02), 0.2)
    base, head = build()
    picture = os.path.join(PREVIEW, name + ".png") if PREVIEW else None
    export_tower(name.replace(" ", ""), base, head, pivot, picture)
