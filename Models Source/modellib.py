# Building blocks for the low-poly sea creatures and plastic waste in Depth Wars.
# Used by the make_*.py scripts, which run inside Blender:
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python "Models Source\make_towers.py"
#
# Axes in Blender: Y is the length of a creature, its front looks towards -Y (that is +Z, forward, in Unity), Z is up.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

_materials = {}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _materials.clear()

def material(name, rgb, rough=0.6):
    if name in _materials:
        return _materials[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    _materials[name] = m
    return m

def _object(name, bm, mat=None):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj

def set_materials(obj, mats, pick):
    # pick(face_center, face_normal) gives the index in mats for every face
    for m in mats:
        if m.name not in obj.data.materials:
            obj.data.materials.append(m)
    index = {m.name: obj.data.materials.find(m.name) for m in mats}
    for poly in obj.data.polygons:
        poly.material_index = index[mats[pick(poly.center, poly.normal)].name]
    return obj

def _transform(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    r = Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X')
    return Matrix.Translation(Vector(loc)) @ r @ Matrix.Diagonal((*scale, 1))

# ---------- shapes ----------
def sphere(name, radius, loc=(0, 0, 0), mat=None, scale=(1, 1, 1), segments=8, rings=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings or max(4, segments // 2), radius=radius)
    bmesh.ops.transform(bm, matrix=_transform(loc, rot, scale), verts=bm.verts)
    return _object(name, bm, mat)

def cone(name, base, tip, radius1, radius2=0.0, mat=None, segments=6):
    # From the point base to the point tip, radius1 at the base and radius2 at the tip
    base, tip = Vector(base), Vector(tip)
    d = tip - base
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius1, radius2=max(radius2, 0.0001), depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((base + tip) / 2) @ rot, verts=bm.verts)
    return _object(name, bm, mat)

def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.transform(bm, matrix=_transform(loc, rot, size), verts=bm.verts)
    return _object(name, bm, mat)

def fin(name, points, mat, thickness=0.02, x=0.0, rot=(0, 0, 0), plane="YZ"):
    # A flat, slightly thick fin through the given 2D points.
    # plane "YZ" stands up (back and tail fins), the points are (y, z).
    # plane "XY" lies flat (side fins, dolphin tails), the points are (x, y).
    bm = bmesh.new()
    def p(a, b, side):
        return (side, a, b) if plane == "YZ" else (a, b, side)
    front = [bm.verts.new(p(a, b, -thickness / 2)) for a, b in points]
    back = [bm.verts.new(p(a, b, thickness / 2)) for a, b in points]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(points)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.transform(bm, matrix=_transform((x, 0, 0), rot), verts=bm.verts)
    return _object(name, bm, mat)

def tube(name, points, radii, mat=None, segments=6):
    # A closed tube through the points, with a radius for every point. For tentacles, eels and stalks.
    points = [Vector(p) for p in points]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(points)
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(points):
        t = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        helper = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        n = t.cross(helper).normalized()
        b = t.cross(n).normalized()
        ring = []
        for k in range(segments):
            a = 2 * math.pi * k / segments
            ring.append(bm.verts.new(p + (n * math.cos(a) + b * math.sin(a)) * max(radii[i], 0.002)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(segments):
            j = (k + 1) % segments
            bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _object(name, bm, mat)

def body(name, length, height, width, front=0.55, back=0.45, snout_up=0.0, flat_back=0.9, segments=12, rings=18):
    # A fish shaped body along Y: pointed towards the front (-Y) and narrow towards the tail (+Y)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=0.5)
    for v in bm.verts:
        x, z, y = v.co
        y *= length
        z *= height
        x *= width
        f = max(0.0, -y / (length / 2))
        x *= 1 - front * f ** 2
        z = z * (1 - front * 0.8 * f ** 2) + snout_up * f ** 3
        b = max(0.0, y / (length / 2))
        x *= 1 - back * b ** 1.5
        z *= 1 - back * 1.1 * b ** 1.5
        if z > 0:
            z *= flat_back
        v.co = Vector((x, y, z))
    return _object(name, bm)

def rock(name, radius, height, mats, seed=1.0, subdivisions=2, loc=(0, 0, 0)):
    # A rough rock with a flat bottom on the ground, darker at the bottom
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        bump = 1 + 0.1 * math.sin(x * 7 * seed + y * 3) + 0.08 * math.cos(y * 6 - z * 4 * seed)
        v.co = Vector((x * radius * bump + loc[0], y * radius * bump + loc[1], max(0.0, z) * height * bump + loc[2]))
    obj = _object(name, bm)
    return set_materials(obj, mats, lambda c, n: 0 if c.z - loc[2] > height * 0.35 or len(mats) == 1 else 1)

def eyes(prefix, y, z, x, radius, white, black):
    parts = []
    for side in (-1, 1):
        parts.append(sphere(f"{prefix} eye {side}", radius, (side * x, y, z), white))
        parts.append(sphere(f"{prefix} pupil {side}", radius * 0.58, (side * (x + radius * 0.55), y - radius * 0.3, z), black, segments=6))
    return parts

# ---------- finishing ----------
def orient_outward(obj):
    # Turns every closed part with its faces pointing inwards the right way round. Unity only draws the outside.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    seen = set()
    for f in bm.faces:
        if f.index in seen:
            continue
        island, stack = [], [f]
        seen.add(f.index)
        while stack:
            g = stack.pop()
            island.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        middle = sum((g.calc_center_median() for g in island), Vector()) / len(island)
        volume = sum((g.calc_center_median() - middle).dot(g.normal) * g.calc_area() for g in island)
        if volume < 0:
            bmesh.ops.reverse_faces(bm, faces=island)
    bm.to_mesh(obj.data)
    bm.free()

def join(name, parts):
    for obj in bpy.context.scene.objects:
        obj.select_set(obj in parts)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    orient_outward(obj)
    for poly in obj.data.polygons:
        poly.use_smooth = False
    return obj

def size_report(name, base, head):
    # Widest point from the middle, for the footprint of the tower in the game
    reach = 0.0
    for obj in (base, head):
        for v in obj.data.vertices:
            p = obj.matrix_world @ v.co
            reach = max(reach, math.hypot(p.x, p.y))
    top = max((head.matrix_world @ v.co).z for v in head.data.vertices)
    print(f"SIZE {name}: reaches {reach:.2f} from the middle, {top:.2f} high")

def export_tower(name, base, head, pivot, render=None):
    # Head is built around (0, 0, 0) and shown at the height of the HeadPivot of the tower
    base.name, head.name = "Base", "Head"
    head.location.z = pivot
    size_report(name, base, head)
    os.makedirs(os.path.join(HERE, "Towers"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "Towers", name + ".blend"))
    if render:
        render_preview(render)
    head.location.z = 0
    for obj in bpy.context.scene.objects:
        obj.select_set(obj in (base, head))
    path = os.path.join(ROOT, "Assets", "Models", "Towers", name + ".fbx")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_ALL',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='FACE', add_leaf_bones=False)
    print("exported", path)

def render_preview(path, target_z=0.6, distance=1.0):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_shadows = True
    scene.render.resolution_x, scene.render.resolution_y = 600, 450
    world = bpy.data.worlds.new("World")
    world.color = (0.05, 0.2, 0.3)
    scene.world = world
    cam = bpy.data.objects.new("Preview camera", bpy.data.cameras.new("Preview camera"))
    scene.collection.objects.link(cam)
    cam.location = (2.2 * distance, -2.0 * distance, 1.2 + 0.6 * distance)
    cam.rotation_euler = (Vector((0, 0, target_z)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
