"""Build the original Wilds World short 'Sinyal' in Blender 4.3+."""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--engine", choices=("eevee", "cycles"), default="eevee")
parser.add_argument("--width", type=int, default=480)
parser.add_argument("--height", type=int, default=270)
parser.add_argument("--samples", type=int, default=8)
parser.add_argument("--denoise", action="store_true")
parser.add_argument("--test-frame", type=int)
parser.add_argument("--build-only", action="store_true", help="Construct the scene for a caller without rendering")
parser.add_argument("--orientation", choices=("landscape", "portrait"), default="landscape")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
output = args.output.resolve()
output.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, color, roughness=0.65, metal=0.0, glow=0.0, grain=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = glow
    if grain:
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 34
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = grain
        bump.inputs["Distance"].default_value = 0.08
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


def finish(obj, name, mat):
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def box(name, loc, size, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = finish(bpy.context.object, name, mat)
    obj.scale = size
    if bevel:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        modifier = obj.modifiers.new("Edge highlights", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def orb(name, loc, scale, mat, subdivisions=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1, location=loc)
    obj = finish(bpy.context.object, name, mat)
    obj.scale = scale
    return obj


def segment(name, start, end, radius, tip, mat):
    origin, target = Vector(start), Vector(end)
    direction = target - origin
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=radius, radius2=tip,
                                  depth=direction.length, location=(origin + target) / 2)
    obj = finish(bpy.context.object, name, mat)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    return obj


def move_segment(obj, start, end, initial_length, frame):
    origin, target = Vector(start), Vector(end)
    direction = target - origin
    obj.location = (origin + target) / 2
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.scale.z = direction.length / initial_length
    for path in ("location", "rotation_quaternion", "scale"):
        obj.keyframe_insert(path, frame=frame)


def attach(obj, parent):
    obj.parent = parent
    return obj


def lamp(name, kind, location, power, color, size, target=None):
    data = bpy.data.lights.new(name, kind)
    data.energy = power
    data.color = color
    if kind == "AREA":
        data.shape = "DISK"
        data.size = size
    else:
        data.shadow_soft_size = size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    if target is not None:
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return data


asphalt = material("Wet speckled basalt", (0.039, 0.059, 0.074), 0.25, 0.35, grain=0.28)
paint = material("Ceramic green enamel", (0.10, 0.21, 0.21), 0.37, 0.4, grain=0.18)
iron = material("Charcoal steel", (0.043, 0.063, 0.081), 0.4, 0.55)
wall = material("Night concrete", (0.085, 0.106, 0.145), grain=0.25)
ochre = material("Ocher markings", (0.68, 0.36, 0.13), grain=0.15)
jacket = material("Vermilion rain shell", (0.59, 0.105, 0.052), 0.43, grain=0.22)
trim = material("Ivory seam tape", (0.73, 0.54, 0.34))
pants = material("Storm-blue woven fabric", (0.06, 0.105, 0.16), grain=0.16)
skin = material("Warm clay skin", (0.45, 0.23, 0.14), 0.59)
hair = material("Ink hair", (0.032, 0.019, 0.031), 0.48)
face_detail = material("Warm umber face details", (0.10, 0.042, 0.028))
eye = material("Eye highlights", (0.82, 0.69, 0.53))
tube = material("Warm overhead strip", (1, 0.51, 0.21), glow=3)
signal = material("Aqua beacon", (0.16, 0.91, 0.73), glow=0.35)
rain = material("Rain glints", (0.27, 0.50, 0.62), glow=0.15)

box("Road", (0, 0, -0.14), (30, 28, 0.22), asphalt)
box("Raised platform", (0, 0.4, 0.06), (5.9, 3.5, 0.18), wall, 0.06)
for index in range(12):
    x = (index - 5.5) * 0.46
    box("Platform edge marking", (x, -1.28, 0.155), (0.29, 0.075, 0.008), ochre)
for x in (-2.42, 2.42):
    for y in (0.02, 1.64):
        box("Shelter post", (x, y, 1.57), (0.115, 0.13, 2.84), iron, 0.018)
box("Shelter roof", (0, 0.79, 3.02), (5.42, 2.24, 0.19), paint, 0.047)
box("Warm light strip", (-0.34, 0.53, 2.901), (2.9, 0.09, 0.04), tube, 0.018)
for index in range(17):
    box("Back wall rib", ((index - 8) * 0.291, 1.62, 1.08), (0.045, 0.10, 1.86), iron)
box("Shelter back", (0, 1.69, 1.12), (4.82, 0.09, 1.94), paint, 0.03)
box("Bench", (-1.34, 1.09, 0.65), (1.62, 0.46, 0.11), iron, 0.03)
for x in (-1.96, -0.73):
    box("Bench foot", (x, 1.11, 0.40), (0.105, 0.29, 0.5), iron)
for index in range(6):
    x = (index - 2.5) * 2.8
    box("Distant structure", (x, 5.7 + index % 2, 1.9), (2.5, 1.2, 4.4 + index % 3), wall)
    for row in range(3):
        for column in range(3):
            if (index + column + row * 2) % 4 == 0:
                box("Distant lit window", (x + (column - 1) * 0.57, 5.07 + index % 2, 1.8 + row * 0.65),
                    (0.22, 0.035, 0.08), tube)
box("Signal kiosk pedestal", (0.85, 0.3, 0.91), (0.52, 0.43, 1.52), paint, 0.07)
box("Kiosk head", (0.85, 0.25, 1.65), (0.72, 0.51, 0.49), iron, 0.09)
box("Kiosk screen bezel", (0.86, -0.021, 1.69), (0.49, 0.027, 0.28), paint, 0.037)
for index in range(7):
    height = (0.035, 0.065, 0.13, 0.09, 0.048, 0.079, 0.04)[index]
    box("Signal waveform", (0.69 + index * 0.055, -0.039, 1.69), (0.024, 0.02, height), signal)
box("Kiosk button", (0.60, -0.045, 1.47), (0.09, 0.043, 0.062), ochre, 0.013)

# Işın, the shelter's night caretaker. Feet are planted during the reach.
for x in (-0.73, -0.29):
    box("Boot", (x, -0.22, 0.29), (0.27, 0.39, 0.25), iron, 0.045)
    segment("Trouser cuff", (x, -0.14, 0.38), (x + 0.016, -0.087, 0.831), 0.104, 0.127, pants)
    segment("Trouser thigh", (x + 0.016, -0.087, 0.80), (x * 0.80 - 0.085, -0.03, 1.14), 0.125, 0.145, pants)

root = bpy.data.objects.new("Upper body pivot", None)
scene.collection.objects.link(root)
attach(orb("Tailored shell", (0, 0, 0.36), (0.39, 0.22, 0.45), jacket), root)
attach(box("Shell hem", (0, 0, 0.106), (0.62, 0.37, 0.17), jacket, 0.08), root)
attach(box("Storm flap", (0, -0.199, 0.37), (0.05, 0.037, 0.48), trim, 0.013), root)
attach(orb("Folded hood", (0, 0.12, 0.69), (0.28, 0.19, 0.22), jacket), root)
attach(segment("Neck", (0, 0, 0.66), (0, 0, 0.89), 0.092, 0.10, skin), root)
head = attach(bpy.data.objects.new("Head pivot", None), root)
scene.collection.objects.link(head)
head.location = (0, -0.025, 0.92)
attach(orb("Faceted head", (0, 0, 0.12), (0.225, 0.191, 0.268), skin), head)
attach(orb("Asymmetric dark hair", (-0.017, 0.026, 0.25), (0.24, 0.2, 0.19), hair), head)
lock = attach(orb("Swept lock", (-0.105, -0.136, 0.244), (0.12, 0.085, 0.077), hair), head)
lock.rotation_euler.y = -0.35
attach(orb("Nose", (0.013, -0.178, 0.098), (0.041, 0.053, 0.052), skin, 1), head)
attach(orb("Mouth", (0.012, -0.164, 0.014), (0.065, 0.026, 0.011), face_detail), head)
eyes = []
for x in (-0.081, 0.081):
    attach(orb("Ear", (x * 2.61, 0.012, 0.096), (0.042, 0.052, 0.075), skin), head)
    eyes.append(attach(orb("Eye", (x, -0.176, 0.145), (0.039, 0.018, 0.020), eye), head))
    eyes.append(attach(orb("Pupil", (x + 0.012, -0.19, 0.146), (0.014, 0.009, 0.017), hair), head))
for obj in eyes:
    open_height = obj.scale.z
    for frame, scale in ((1, 1.0), (14, 1.0), (16, 0.10), (18, 1.0), (72, 1.0)):
        obj.scale.z = open_height * scale
        obj.keyframe_insert("scale", frame=frame)

for side in (-1, 1):
    shoulder = (0.30 * side, -0.01, 0.56)
    elbow = (0.40 * side, -0.07, 0.275)
    wrist = (0.40 * side, -0.14, 0.01)
    upper = attach(segment("Upper sleeve", shoulder, elbow, 0.127, 0.108, jacket), root)
    lower = attach(segment("Lower sleeve", elbow, wrist, 0.106, 0.079, jacket), root)
    hand = attach(orb("Glove", wrist, (0.082, 0.074, 0.085), skin), root)
    poses = [(1, elbow, wrist), (12, elbow, wrist), (72, elbow, wrist)]
    if side == 1:
        poses = [
            (1, elbow, wrist), (12, (0.39, -0.075, 0.27), (0.36, -0.17, 0.03)),
            (22, (0.46, -0.15, 0.32), (0.57, -0.25, 0.55)),
            (32, (0.58, -0.16, 0.43), (0.91, -0.096, 0.40)),
            (37, (0.60, -0.14, 0.42), (0.95, -0.073, 0.37)),
            (41, (0.58, -0.15, 0.43), (0.89, -0.11, 0.43)),
            (55, (0.44, -0.16, 0.32), (0.53, -0.23, 0.20)),
            (72, elbow, wrist),
        ]
    for frame, elbow_pose, wrist_pose in poses:
        move_segment(upper, shoulder, elbow_pose, (Vector(elbow) - Vector(shoulder)).length, frame)
        move_segment(lower, elbow_pose, wrist_pose, (Vector(wrist) - Vector(elbow)).length, frame)
        hand.location = wrist_pose
        hand.keyframe_insert("location", frame=frame)

for frame, x, roll, gaze in ((1, -0.50, 0, 0.19), (12, -0.53, -0.05, 0.23),
                              (22, -0.47, 0.09, 0.38), (37, -0.40, 0.11, 0.53),
                              (46, -0.47, -0.04, 0.29), (61, -0.50, 0, 0.27),
                              (72, -0.50, 0.015, 0.25)):
    root.location = (x, -0.027, 1.07)
    root.rotation_euler.y = roll
    root.keyframe_insert("location", frame=frame)
    root.keyframe_insert("rotation_euler", frame=frame)
    head.rotation_euler = (0.08 * math.sin(frame / 13), -roll * 0.7, gaze)
    head.keyframe_insert("rotation_euler", frame=frame)

lamp("Overhead tungsten", "AREA", (-0.62, 0.26, 2.88), 158, (1, 0.63, 0.39), 1.8, (-0.3, -0.1, 0.5))
lamp("Moon rim", "AREA", (-3.6, 2.6, 4.8), 760, (0.31, 0.49, 1), 4, (0, 0, 1.2))
lamp("Street bounce", "AREA", (1, -4, 2.9), 145, (0.48, 0.63, 0.94), 3, (0, 0, 1.4))
lamp("Kiosk reflection", "AREA", (2.4, -1.75, 1.65), 76, (0.28, 0.75, 0.65), 1.1, (0.6, 0.3, 1.5))
beacon = lamp("Signal light", "POINT", (0.77, -0.30, 1.66), 0, (0.16, 1, 0.67), 0.17)
emission = signal.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
for frame, energy, strength in ((1, 0, 0.28), (36, 0, 0.28), (38, 28, 5),
                                (43, 15, 2.7), (52, 17, 3.1), (72, 15, 2.7)):
    beacon.energy = energy
    beacon.keyframe_insert("energy", frame=frame)
    emission.default_value = strength
    emission.keyframe_insert("default_value", frame=frame)

# A single mesh groups the distant rain, limiting object and memory overhead.
import random

randomizer = random.Random(402)
for layer, y_range in enumerate(((-2.7, -1.4), (2.0, 4.4))):
    vertices, faces = [], []
    for _ in range(105):
        x = randomizer.uniform(-6, 6)
        y = randomizer.uniform(*y_range)
        z = randomizer.uniform(0.4, 9)
        length = randomizer.uniform(0.055, 0.23)
        offset = len(vertices)
        vertices.extend(((x, y, z), (x + 0.009, y, z), (x + 0.035, y, z + length)))
        faces.append((offset, offset + 1, offset + 2))
    mesh = bpy.data.meshes.new("Rain mesh")
    mesh.from_pydata(vertices, [], faces)
    obj = bpy.data.objects.new(f"Rain layer {layer + 1}", mesh)
    finish(obj, obj.name, rain)
    scene.collection.objects.link(obj)
    for frame, z in ((1, 0), (72, -5.4)):
        obj.location = (-0.10 * z, 0, z)
        obj.keyframe_insert("location", frame=frame)
    for curve in obj.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"

camera_data = bpy.data.cameras.new("Shelter camera")
camera = bpy.data.objects.new("Shelter camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera_data.lens = 43
portrait = args.orientation == "portrait"
if portrait:
    camera_data.sensor_fit = "VERTICAL"
for frame, position, target, lens in (
    (1, (3.55, -7.45, 3.03), (0.02, 0.26, 1.56), 42),
    (35, (3.00, -6.55, 2.67), (0.02, 0.22, 1.55), 43),
    (72, (2.55, -6.20, 2.57), (0.13, 0.22, 1.55), 45),
):
    camera.location = position
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.lens = lens * (0.88 if portrait else 1)
    camera.keyframe_insert("location", frame=frame)
    camera.keyframe_insert("rotation_euler", frame=frame)
    camera_data.keyframe_insert("lens", frame=frame)

scene.world = bpy.data.worlds.new("Storm blue world")
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (0.095, 0.135, 0.26, 1)
background.inputs["Strength"].default_value = 0.33
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x = args.width
scene.render.resolution_y = args.height
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_end = 72
scene.render.image_settings.file_format = "PNG"
if args.engine == "eevee":
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = args.samples
else:
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = args.denoise
scene.frame_set(args.test_frame or 1)
scene.render.filepath = str(output / "frame-")
if args.build_only:
    pass
elif args.test_frame is not None:
    scene.render.filepath = str(output / f"test-{args.test_frame:04d}.png")
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "sinyal.blend"))
    bpy.ops.render.render(animation=True)
