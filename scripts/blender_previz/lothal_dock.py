"""Blender previz: a grey-box Lothal dockyard with one camera move.

Builds the set in code, then renders on the CPU (no GPU, no window):

    first_frame.png   lit still of frame 1, to restyle with an image model
    depth.mp4         depth video (near = white), for depth-guided video models
    clay.mp4          plain lit video, for reviewing the camera and for models
                      that take an ordinary reference video
    shot.json         the settings used
    scene.blend       the set, to open in Blender

Run it with Blender itself:

    blender -b --factory-startup -P lothal_dock.py -- --out out

or, with the `bpy` package from pip installed, with Python:

    python lothal_dock.py --out out

One unit is one metre. +X is east, +Y is north, and the water level is Z = 0.
Entries in SITE marked "published" are Rao's excavation figures as given at
https://en.wikipedia.org/wiki/Lothal. Everything else is a guess to fill the
frame. Whether the basin was a dock at all is debated by some scholars.
"""

import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

SITE = {
    "basin_length": 215.0,  # published (average, north to south)
    "basin_width": 35.0,  # published (average, east to west)
    "water_depth": 2.25,  # published range at high tide: 2.1 to 2.4
    "inlet_width": 12.8,  # published (another account gives about 7)
    "wharf_length": 220.0,  # published
    "wharf_height": 4.26,  # published (original height)
    "wharf_width": 16.0,  # guess
    "wall_width": 1.8,  # guess
    "warehouse_podium": 3.5,  # published
    "warehouse_block": 3.6,  # published (64 blocks, taken here as 8 x 8)
    "warehouse_passage": 1.2,  # published
    "acropolis": (127.4, 60.9, 3.6),  # published (east-west, north-south, height)
}

# The quay stands this far above high water. Guess: the published wharf height
# less the water depth.
QUAY = SITE["wharf_height"] - SITE["water_depth"]

# A shot is a list of (position along the shot 0..1, camera position, point it
# looks at). Add a shot here and pick it with --shot. The set stays the same,
# which is what keeps separate clips consistent.
SHOTS = {
    "dock_reveal": {
        "lens_mm": 22,
        "keys": [
            (0.0, (-17.0, -114.0, 14.0), (-24.0, -66.0, -1.5)),
            (1.0, (-22.0, -86.0, 9.5), (-16.5, -46.0, -1.0)),
        ],
    },
}

COLORS = {
    "earth": (0.42, 0.31, 0.20),
    "mudbrick": (0.50, 0.36, 0.23),
    "burnt_brick": (0.45, 0.17, 0.09),
    "plaster": (0.62, 0.50, 0.36),
    "wood": (0.16, 0.09, 0.05),
    "sail": (0.70, 0.62, 0.48),
    "water": (0.06, 0.15, 0.16),
    "leaf": (0.10, 0.17, 0.05),
    "skin": (0.25, 0.13, 0.08),
}


# ---------------------------------------------------------------- set building


def material(name):
    found = bpy.data.materials.get(name)
    if found:
        return found
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*COLORS[name], 1.0)
    shader.inputs["Roughness"].default_value = 0.15 if name == "water" else 0.9
    return mat


def mesh(name, verts, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.materials.append(material(mat))
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def prism(name, base, z0, z1, mat, top=None):
    """Solid between a counter-clockwise outline at z0 and `top` (or itself) at z1."""
    top = top or base
    n = len(base)
    verts = [(x, y, z0) for x, y in base] + [(x, y, z1) for x, y in top]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh(name, verts, faces, mat)


def box(name, x0, x1, y0, y1, z0, z1, mat):
    return prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat)


def ring(cx, cy, radius, sides):
    return [
        (cx + radius * math.cos(math.tau * i / sides), cy + radius * math.sin(math.tau * i / sides))
        for i in range(sides)
    ]


def drift(objects, velocity, frames, fps):
    """Move objects at a constant speed (metres per second) through the shot."""
    seconds = (frames - 1) / fps
    for obj in objects:
        start = obj.location.copy()
        obj.keyframe_insert("location", frame=1)
        obj.location = start + Vector((*velocity, 0)) * seconds
        obj.keyframe_insert("location", frame=frames)
        obj.location = start


def boat(x, y, length, heading):
    """Flat-bottomed river boat with raised ends, one mast and a furled sail."""
    beam = length * 0.26
    stations = 9
    verts, faces = [], []
    for i in range(stations):
        t = 2 * i / (stations - 1) - 1  # -1 stern, 1 bow
        half = beam / 2 * (1 - abs(t) ** 2.6) + 0.12
        rise = 1.5 * abs(t) ** 3
        along = t * length / 2
        verts += [
            (-half * 0.6, along * 0.88, -0.4 + rise * 0.6),
            (half * 0.6, along * 0.88, -0.4 + rise * 0.6),
            (half, along, 0.9 + rise),
            (-half, along, 0.9 + rise),
        ]
    for i in range(stations - 1):
        a, b = 4 * i, 4 * (i + 1)
        for j in range(4):
            k = (j + 1) % 4
            faces.append((a + j, a + k, b + k, b + j))
    faces += [(3, 2, 1, 0), tuple(4 * (stations - 1) + j for j in range(4))]
    cabin = length * 0.12
    parts = [
        mesh("boat_hull", verts, faces, "wood"),
        box("boat_cabin", -beam * 0.3, beam * 0.3, -cabin * 2.4, -cabin * 0.6, 0.8, 2.5, "sail"),
        prism("boat_mast", ring(0, length * 0.08, 0.13, 8), 0.8, length * 0.55, "wood"),
        box("boat_yard", -beam * 0.9, beam * 0.9, length * 0.08 + 0.1, length * 0.08 + 0.5,
            length * 0.44, length * 0.44 + 0.45, "sail"),
    ]
    for part in parts:
        part.location = (x, y, 0)
        part.rotation_euler.z = heading
    return parts


def person(x, y, z):
    return [
        prism("person_body", ring(x, y, 0.24, 8), z, z + 1.45, "sail", ring(x, y, 0.19, 8)),
        prism("person_head", ring(x, y, 0.12, 8), z + 1.45, z + 1.72, "skin"),
    ]


def palm(x, y, z, height, rng):
    prism("palm_trunk", ring(x, y, 0.28, 7), z, z + height, "wood", ring(x, y, 0.17, 7))
    crown, faces = [(x, y, z + height)], []
    for i in range(9):
        angle = math.tau * i / 9 + rng.uniform(-0.2, 0.2)
        reach = rng.uniform(2.4, 3.2)
        dx, dy = math.cos(angle), math.sin(angle)
        n = len(crown)
        crown += [
            (x + dx * reach * 0.5 - dy * 0.45, y + dy * reach * 0.5 + dx * 0.45, z + height + 0.55),
            (x + dx * reach * 0.5 + dy * 0.45, y + dy * reach * 0.5 - dx * 0.45, z + height + 0.55),
            (x + dx * reach, y + dy * reach, z + height - 0.9),
        ]
        faces += [(0, n + 1, n), (n, n + 1, n + 2)]
    mesh("palm_crown", crown, faces, "leaf")


def houses(x0, x1, y0, y1, z, rng, step=15.0, street=6.0):
    """Flat-roofed houses with parapets on a street grid."""
    x = x0
    while x + step - street <= x1:
        y = y0
        while y + step - street <= y1:
            if rng.random() < 0.88:
                w, d = (step - street) * rng.uniform(0.8, 1.0), (step - street) * rng.uniform(0.8, 1.0)
                h = rng.choice((3.0, 3.2, 3.4, 5.8))
                box("house", x, x + w, y, y + d, z, z + h, "plaster")
                for px0, px1, py0, py1 in (
                    (x, x + w, y, y + 0.35), (x, x + w, y + d - 0.35, y + d),
                    (x, x + 0.35, y, y + d), (x + w - 0.35, x + w, y, y + d),
                ):
                    box("parapet", px0, px1, py0, py1, z + h, z + h + 0.7, "plaster")
            y += step
        x += step


def build_set(seed, frames, fps):
    rng = random.Random(seed)
    s = SITE
    half_w, half_l = s["basin_width"] / 2, s["basin_length"] / 2
    wall, bed = s["wall_width"], -s["water_depth"]
    gate = s["inlet_width"] / 2

    # One sheet of water. The land around it is raised, so it shows only in the
    # basin, the inlet channel and the river.
    box("water", -900, 900, -900, 900, bed, 0, "water")

    # Land, in blocks that leave the basin, channel and river open.
    west, east = -half_w - wall, half_w + wall
    south, north = -half_l - wall, half_l + wall
    river = north + 110
    ground = QUAY - 0.5
    for name, x0, x1, y0, y1 in (
        ("land_west", -900, west, -900, river),
        ("land_east", east, 900, -900, river),
        ("land_south", west, east, -900, south),
        ("land_north_w", west, -gate, north, river),
        ("land_north_e", gate, east, north, river),
        ("land_far", -900, 900, river + 90, 900),
    ):
        box(name, x0, x1, y0, y1, bed, ground, "earth")

    # Burnt-brick basin walls, with the inlet in the north wall.
    box("wall_west", west, -half_w, south, north, bed, QUAY, "burnt_brick")
    box("wall_east", half_w, east, south, north, bed, QUAY, "burnt_brick")
    box("wall_south", -half_w, half_w, south, -half_l, bed, QUAY, "burnt_brick")
    box("wall_north_w", -half_w, -gate, half_l, north, bed, QUAY, "burnt_brick")
    box("wall_north_e", gate, half_w, half_l, north, bed, QUAY, "burnt_brick")

    # Mud-brick wharf along the west side.
    wharf_w = west - s["wharf_width"]
    box("wharf", wharf_w, west, -s["wharf_length"] / 2, s["wharf_length"] / 2,
        bed, QUAY + 0.02, "mudbrick")

    # Warehouse: 8 x 8 blocks on a podium beside the wharf, under a light roof.
    block, pitch = s["warehouse_block"], s["warehouse_block"] + s["warehouse_passage"]
    span = 8 * pitch - s["warehouse_passage"]
    ware_e, ware_s = wharf_w - 5, -72.0
    ware_w, podium = ware_e - span - 4, ground + s["warehouse_podium"]
    box("warehouse_podium", ware_w, ware_e, ware_s, ware_s + span + 4, ground, podium, "mudbrick")
    for i in range(8):
        for j in range(8):
            x, y = ware_w + 2 + i * pitch, ware_s + 2 + j * pitch
            box("warehouse_block", x, x + block, y, y + block, podium, podium + 1.5, "mudbrick")
            prism("warehouse_post", ring(x + block / 2, y + block / 2, 0.15, 6),
                  podium + 1.5, podium + 4.3, "wood")
    ridge = (ware_w + ware_e) / 2
    mesh(
        "warehouse_roof",
        [(ware_w, ware_s, podium + 4.2), (ridge, ware_s, podium + 7.5), (ware_e, ware_s, podium + 4.2),
         (ware_w, ware_s + span + 4, podium + 4.2), (ridge, ware_s + span + 4, podium + 7.5),
         (ware_e, ware_s + span + 4, podium + 4.2)],
        [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1), (3, 4, 5), (0, 3, 5, 2)],
        "sail",
    )

    # Acropolis platform west of the warehouse, and the lower town to the north.
    aw, ad, ah = s["acropolis"]
    acro_e = ware_w - 8
    box("acropolis", acro_e - aw, acro_e, ware_s, ware_s + ad, ground, ground + ah, "mudbrick")
    houses(acro_e - aw + 5, acro_e - 4, ware_s + 5, ware_s + ad - 4, ground + ah, rng)
    town_s, town_n = ware_s + ad + 12, 108.0
    box("town_platform", acro_e - aw, wharf_w - 8, town_s, town_n, ground, ground + 1.5, "mudbrick")
    houses(acro_e - aw + 5, wharf_w - 11, town_s + 4, town_n - 3, ground + 1.5, rng)

    # Boats: some moored along the wharf, two under way.
    for x, y, length, heading in (
        (-half_w + 3.4, -58, 17, 0.02), (-half_w + 3.2, -30, 15, math.pi + 0.03),
        (-half_w + 3.5, 4, 18, -0.03), (-half_w + 3.1, 42, 14, math.pi), (-half_w + 3.4, 76, 16, 0.02),
        (7.0, -42, 16, 0.12), (4.0, 58, 17, math.pi - 0.1), (half_w - 3.2, 22, 13, 0.0),
    ):
        parts = boat(x, y, length, heading)
        if x > -half_w + 5 and x < half_w - 5:  # in midstream
            drift(parts, (-math.sin(heading), math.cos(heading)), frames, fps)

    # Cargo, people and trees give the video model a sense of scale. A depth
    # video fixes all motion, so people who should walk have to move here.
    for _ in range(46):
        x, y = rng.uniform(wharf_w + 2, west - 5), rng.uniform(-100, 100)
        for _ in range(rng.randint(2, 5)):
            r = rng.uniform(0.3, 0.55)
            prism("jar", ring(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), r, 9),
                  QUAY, QUAY + r * 2.3, "burnt_brick")
    for _ in range(80):
        parts = person(rng.uniform(wharf_w + 1, west - 0.8), rng.uniform(-100, 100), QUAY)
        if rng.random() < 0.6:
            drift(parts, (0, rng.choice((-1, 1)) * rng.uniform(0.9, 1.3)), frames, fps)
    for _ in range(16):
        person(rng.uniform(east + 1, east + 9), rng.uniform(-100, 100), ground)
    for _ in range(110):
        palm(rng.uniform(east + 14, east + 190), rng.uniform(-130, river - 6), ground,
             rng.uniform(7, 12), rng)


# -------------------------------------------------------------- camera and light


def add_camera(shot, frames):
    """Bake the move to one key per frame: eased, and always aimed at the target."""
    cam = bpy.data.objects.new("previz_camera", bpy.data.cameras.new("previz_camera"))
    bpy.context.collection.objects.link(cam)
    cam.data.sensor_fit = "VERTICAL"  # same up-down view in both orientations
    cam.data.sensor_height = 24
    cam.data.lens = shot["lens_mm"]
    cam.data.clip_start, cam.data.clip_end = 0.1, 3000
    cam.rotation_mode = "QUATERNION"
    keys, previous = shot["keys"], None
    for frame in range(1, frames + 1):
        t = (frame - 1) / max(frames - 1, 1)
        t = t * t * (3 - 2 * t)
        a, b = next((p for p in zip(keys, keys[1:]) if t <= p[1][0]), (keys[-2], keys[-1]))
        u = (t - a[0]) / (b[0] - a[0])
        eye = Vector(a[1]).lerp(Vector(b[1]), u)
        target = Vector(a[2]).lerp(Vector(b[2]), u)
        turn = (target - eye).to_track_quat("-Z", "Y")
        if previous:
            turn.make_compatible(previous)
        previous = turn.copy()
        cam.location, cam.rotation_quaternion = eye, turn
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_quaternion", frame=frame)
    bpy.context.scene.camera = cam
    return cam


def add_light():
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 4.0, 0.02, (1.0, 0.86, 0.68)
    sun.rotation_euler = (math.radians(58), 0, math.radians(50))
    bpy.context.collection.objects.link(sun)
    world = bpy.data.worlds.new("previz_sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.50, 0.62, 0.75, 1)
    bpy.context.scene.world = world


def measure_depth(cam, frames):
    """Nearest and farthest surface the camera sees, sampled with rays."""
    scene = bpy.context.scene
    depths = []
    for frame in sorted({1 + round(i * (frames - 1) / 8) for i in range(9)}):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        pose = cam.matrix_world.copy()
        origin, turn = pose.translation, pose.to_3x3()
        tr, br, _, tl = (Vector(c) for c in cam.data.view_frame(scene=scene))
        for i in range(41):
            for j in range(41):
                ray = tl.lerp(tr, i / 40) + (br - tr) * (j / 40)
                hit, point, *_ = scene.ray_cast(graph, origin, (turn @ ray).normalized())
                if hit:
                    depths.append(-(pose.inverted() @ point).z)
    if not depths:
        raise SystemExit("The camera sees nothing. Check the shot's keys.")
    return min(depths) * 0.95, max(depths)


# ------------------------------------------------------------------- rendering


def depth_material(near, far, mode):
    """Emit camera-space depth as brightness: near = 1, far = 0."""
    mat = bpy.data.materials.new("depth")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    camera = tree.nodes.new("ShaderNodeCameraData")
    remap = tree.nodes.new("ShaderNodeMapRange")
    remap.clamp = True
    emit = tree.nodes.new("ShaderNodeEmission")
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    value = camera.outputs["View Z Depth"]
    lo, hi = far, near
    if mode == "inverse":
        # 1/distance, which is what depth estimators such as MiDaS and Depth
        # Anything output, so the video model sees the falloff it is used to.
        invert = tree.nodes.new("ShaderNodeMath")
        invert.operation = "DIVIDE"
        invert.inputs[0].default_value = 1.0
        tree.links.new(value, invert.inputs[1])
        value, lo, hi = invert.outputs[0], 1 / far, 1 / near
    remap.inputs["From Min"].default_value = lo
    remap.inputs["From Max"].default_value = hi
    tree.links.new(value, remap.inputs["Value"])
    tree.links.new(remap.outputs["Result"], emit.inputs["Color"])
    tree.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


def configure(args, width, height):
    scene = bpy.context.scene
    render = scene.render
    render.engine = "CYCLES"
    render.resolution_x, render.resolution_y, render.resolution_percentage = width, height, 100
    render.fps, render.fps_base = args.fps, 1.0
    render.use_persistent_data = True  # the set does not move, so keep it loaded
    scene.frame_start, scene.frame_end = 1, args.frames
    scene.cycles.device = "CPU"
    scene.cycles.max_bounces = 3
    if args.threads:
        render.threads_mode, render.threads = "FIXED", args.threads
    return scene


def can_denoise():
    """False for builds without a denoiser, such as Ubuntu's own `blender` package."""
    try:
        import _cycles
    except ImportError:
        return True
    return getattr(_cycles, "with_openimagedenoise", True)


def set_quality(scene, samples, denoise, transform):
    if denoise and not can_denoise():
        denoise, samples = False, samples * 3
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = denoise
    scene.view_settings.view_transform = transform
    if not denoise:
        return
    # The best denoiser setting takes over three times as long per video frame.
    scene.cycles.denoising_quality = "FAST" if samples < 16 else "HIGH"
    scene.cycles.denoising_prefilter = "NONE" if samples < 16 else "ACCURATE"


def render_still(scene, path):
    settings = scene.render.image_settings
    if hasattr(settings, "media_type"):  # Blender 5.0 and later
        settings.media_type = "IMAGE"
    settings.file_format = "PNG"
    settings.color_mode = "RGB"
    scene.render.filepath = str(path)
    scene.frame_set(1)
    bpy.ops.render.render(write_still=True)


def render_video(scene, path):
    settings = scene.render.image_settings
    if hasattr(settings, "media_type"):
        settings.media_type = "VIDEO"
    settings.file_format = "FFMPEG"
    settings.color_mode = "RGB"
    codec = scene.render.ffmpeg
    codec.format, codec.codec = "MPEG4", "H264"
    codec.constant_rate_factor = "PERC_LOSSLESS"
    codec.audio_codec = "NONE"
    scene.render.use_file_extension = False
    scene.render.filepath = str(path)
    bpy.ops.render.render(animation=True)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if bpy.app.binary_path and "--" not in sys.argv:
        argv = []  # started by Blender with no options for this script
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default="previz_out")
    p.add_argument("--shot", choices=sorted(SHOTS), default="dock_reveal")
    p.add_argument("--orientation", choices=("vertical", "horizontal"), default="vertical")
    p.add_argument("--size", type=int, choices=(480, 720), default=720, help="short side in pixels")
    p.add_argument("--frames", type=int, default=81, help="81 at 16 fps is about 5 seconds")
    p.add_argument("--fps", type=int, default=16)
    p.add_argument("--only", nargs="+", choices=("still", "depth", "clay"),
                   default=["still", "depth", "clay"])
    p.add_argument("--depth-mode", choices=("inverse", "linear"), default="inverse")
    p.add_argument("--near", type=float, help="metres shown as white (default: measured)")
    p.add_argument("--far", type=float, help="metres shown as black (default: measured)")
    p.add_argument("--still-samples", type=int, default=48)
    p.add_argument("--clay-samples", type=int, default=4)
    p.add_argument("--threads", type=int, default=0, help="CPU threads to use (0 = all)")
    p.add_argument("--seed", type=int, default=7)
    return p.parse_args(argv)


def main():
    args = parse_args()
    out = Path(args.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    long_side = {480: 832, 720: 1280}[args.size]
    width, height = args.size, long_side
    if args.orientation == "horizontal":
        width, height = height, width

    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Constant speed between keys, not the default ease in and out.
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    build_set(args.seed, args.frames, args.fps)
    add_light()
    cam = add_camera(SHOTS[args.shot], args.frames)
    scene = configure(args, width, height)
    near, far = measure_depth(cam, args.frames)
    near, far = args.near or near, args.far or far
    if not 0 < near < far:
        raise SystemExit(f"--near ({near:.1f}) must be above 0 and below --far ({far:.1f}).")

    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "scene.blend"))

    seconds = {}

    def timed(name, action, *rest):
        start = time.time()
        action(*rest)
        seconds[name] = round(time.time() - start, 1)

    if "still" in args.only:
        set_quality(scene, args.still_samples, True, "AgX")
        timed("still", render_still, scene, out / "first_frame.png")
    if "clay" in args.only:
        set_quality(scene, args.clay_samples, True, "AgX")
        timed("clay", render_video, scene, out / "clay.mp4")
    if "depth" in args.only:
        # Raw writes the depth value itself to the file, with no display curve.
        set_quality(scene, 4, False, "Raw")
        scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
        bpy.context.view_layer.material_override = depth_material(near, far, args.depth_mode)
        timed("depth", render_video, scene, out / "depth.mp4")

    info = {
        "shot": args.shot, "orientation": args.orientation, "width": width, "height": height,
        "frames": args.frames, "fps": args.fps, "seconds": round(args.frames / args.fps, 2),
        "depth_mode": args.depth_mode, "near_m": round(near, 2), "far_m": round(far, 2),
        "near_is_white": True, "seed": args.seed, "blender": bpy.app.version_string,
        "render_seconds": seconds,
    }
    (out / "shot.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print("Previz done:", json.dumps(info))


if __name__ == "__main__":
    main()
