"""Eight- or twenty-second articulated Sinyal pilot using the original scene."""
import math
from pathlib import Path
import runpy
import sys

import bpy
from mathutils import Vector


source = Path(__file__).resolve().parents[2] / "01-sinyal" / "scene.py"
build_only = "--build-only" in sys.argv
extended = "--extended" in sys.argv
if extended:
    sys.argv.remove("--extended")
frame_count = 480 if extended else 192
sys.argv.append("--build-only")
base = runpy.run_path(str(source))
scene, args, output = base["scene"], base["args"], base["output"]
root, head = base["root"], base["head"]
orb, segment, attach = base["orb"], base["segment"], base["attach"]
skin, hair, face = base["skin"], base["hair"], base["face_detail"]
camera, camera_data = base["camera"], base["camera_data"]
beacon, emission = base["beacon"], base["emission"]


def easing(x):
    x = max(0.0, min(1.0, x))
    return x*x*(3-2*x)


def track(t, keys):
    for (a, v), (b, w) in zip(keys, keys[1:]):
        if t <= b:
            f = easing((t-a)/(b-a))
            return v*(1-f)+w*f
    return keys[-1][1]


def joint(origin, target, first, second, pole):
    """Analytic two-segment IK; both links retain their constructed lengths."""
    axis = target-origin
    direction = axis.normalized()
    distance = max(abs(first-second)+0.001, min(axis.length, first+second-0.001))
    endpoint = origin+direction*distance
    along = (distance*distance+first*first-second*second)/(2*distance)
    bend = (pole-direction*direction.dot(pole)).normalized()
    elbow = origin+direction*along+bend*math.sqrt(max(0, first*first-along*along))
    return elbow, endpoint


def orient(obj, start, end, frame):
    obj.location = (start+end)/2
    obj.rotation_quaternion = (end-start).to_track_quat("Z", "Y")
    obj.keyframe_insert("location", frame=frame)
    obj.keyframe_insert("rotation_quaternion", frame=frame)


def keyed(obj, path, frame):
    obj.keyframe_insert(path, frame=frame)


def create_link(name, length, radius, tip, material):
    return segment(name, (0, 0, 0), (0, 0, length), radius, tip, material)


# Preserve original meshes, materials and set; replace only moving limbs and mouth.
for obj in list(bpy.data.objects):
    if obj.name.startswith(("Upper sleeve", "Lower sleeve", "Glove", "Trouser cuff", "Trouser thigh", "Mouth")):
        bpy.data.objects.remove(obj, do_unlink=True)
for obj in [root, head, *base["eyes"], camera, camera_data, beacon]:
    obj.animation_data_clear()
base["signal"].node_tree.animation_data_clear()

boots = sorted([o for o in bpy.data.objects if o.name.startswith("Boot")], key=lambda o:o.location.x)
for boot in boots:
    boot.location.x += 0.25
arms, legs = [], []
for side, boot in zip((-1, 1), boots):
    arms.append((side,
        create_link("Fixed upper sleeve", .33, .121, .101, base["jacket"]),
        create_link("Fixed forearm", .31, .103, .076, base["jacket"]),
        orb("Sleeve elbow", (0,0,0), (.102,.101,.103), base["jacket"]),
        orb("Palm", (0, 0, 0), (.057,.057,.084), skin),
        orb("Index fingertip", (0, 0, 0), (.026,.026,.049), skin),
        orb("Thumb", (0, 0, 0), (.029,.029,.044), skin)))
    legs.append((side, boot,
        create_link("Fixed trouser thigh", .39, .131, .12, base["pants"]),
        create_link("Fixed trouser cuff", .36, .117, .104, base["pants"]),
        orb("Trouser knee", (0,0,0), (.118,.117,.12), base["pants"])))

mouth = attach(orb("Mouth opening", (.01,-.171,.02), (.057,.016,.012), face), head)
brows = [attach(orb("Brow", (x,-.178,.189), (.048,.019,.012), hair), head) for x in (-.081,.081)]
smile = []
smile_pts = [(-.053, 0), (-.027, -.014), (0,-.019), (.027,-.014), (.053,0)]
for i in range(4):
    smile.append(attach(create_link("Smile curve", .032, .009, .009, face), head))

# Extend rain with new staggered repetitions of its original seeded triangles.
for rain in [obj for obj in bpy.data.objects if obj.name.startswith("Rain layer")]:
    rain.animation_data_clear()
    rain.location = (0,0,0)
    mesh = rain.data
    coords = [v.co.copy() for v in mesh.vertices]
    faces = [list(p.vertices) for p in mesh.polygons]
    vertices, polygons = [], []
    for layer in range(9 if extended else 4):
        offset = len(vertices)
        vertices.extend(v+Vector((-layer*.85,0,layer*8.5)) for v in coords)
        polygons.extend([j+offset for j in p] for p in faces)
    replacement = bpy.data.meshes.new("Extended rain")
    replacement.from_pydata(vertices, [], polygons)
    replacement.materials.append(base["rain"])
    rain.data = replacement
    for f, z in [(1,0), (frame_count,-14.4*frame_count/192)]:
        rain.location = (-.1*z,0,z)
        keyed(rain,"location",f)
    for curve in rain.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"


contact_errors = []
def story_time(seconds):
    points = [(0,0),(4,1.2),(8,2.6),(9,3),(11,3.6),(15,5),(20,8)]
    for (a,v),(b,w) in zip(points,points[1:]):
        if seconds <= b:
            return v+(w-v)*(seconds-a)/(b-a)
    return 8


for frame in range(1,frame_count+1):
    seconds = (frame-1)/24
    t = story_time(seconds) if extended else seconds
    reach = track(t, [(0,0),(1.5,0),(2.92,1),(3.15,1),(3.42,.50),(4.8,0),(8,0)])
    lean = track(t, [(0,0),(1.5,.03),(3,1),(3.18,1),(3.7,-.15),(5,0),(8,0)])
    surprise = track(t, [(0,0),(2.95,0),(3.18,1),(4.0,.48),(5,0),(8,0)])
    relief = track(t, [(0,0),(4.8,0),(5.9,1),(8,0.8)])
    breathing = math.sin(t*math.tau/2.5)
    root.location = (-.25+.20*lean, -.035-.04*lean, 1.07+.007*breathing-.025*lean)
    root.rotation_euler = (.03*surprise, .10*lean, .08*lean)
    keyed(root,"location",frame); keyed(root,"rotation_euler",frame)
    head.rotation_euler = (.04*breathing-.12*surprise, -.04*lean-.05*relief,
        track(t,[(0,.12),(.7,.38),(1.6,.57),(3,.77),(3.4,.47),(4.7,.76),(5.6,.4),(8,.2)]))
    keyed(head,"rotation_euler",frame)
    bpy.context.view_layer.update()
    matrix = root.matrix_world

    for side, upper, lower, sleeve_joint, palm, finger, thumb in arms:
        shoulder = matrix @ Vector((.29*side,-.01,.56))
        rest = matrix @ Vector((.38*side,-.13,.015+.025*surprise))
        if side == 1:
            target = Vector((.60,-.212,1.47))
            wrist = rest.lerp(target, reach)
        else:
            wrist = rest + Vector((-.025*surprise,-.08*surprise,.07*surprise))
        elbow, wrist = joint(shoulder,wrist,.33,.31,Vector((.12*side,-.22,-1)))
        orient(upper,shoulder,elbow,frame); orient(lower,elbow,wrist,frame)
        sleeve_joint.location = elbow
        keyed(sleeve_joint,"location",frame)
        hand_dir = (wrist-elbow).normalized()
        if side == 1:
            hand_dir = hand_dir.lerp(Vector((0,1,0)),reach).normalized()
        palm.location = wrist+hand_dir*.045
        palm.rotation_euler = hand_dir.to_track_quat("Z","Y").to_euler()
        finger.location = wrist+hand_dir*.093+Vector((-.012*side,0,.013*(1-reach)))
        finger.rotation_euler = palm.rotation_euler
        thumb.location = palm.location + Vector((side*.052,-.015,.005))
        thumb.rotation_euler = palm.rotation_euler
        for obj in (palm,finger,thumb):
            keyed(obj,"location",frame); keyed(obj,"rotation_euler",frame)
        if side == 1 and 2.92 <= t <= 3.15:
            contact_errors.append((finger.location+hand_dir*.049-Vector((.60,-.067,1.47))).length)

    for side, boot, thigh, shin, knee_joint in legs:
        hip = matrix @ Vector((side*.15,0,-.015))
        ankle = boot.location+Vector((0,.075,.11))
        knee, ankle = joint(hip,ankle,.39,.36,Vector((0,-1,.05)))
        orient(thigh,hip,knee,frame); orient(shin,knee,ankle,frame)
        knee_joint.location = knee
        keyed(knee_joint,"location",frame)

    blink = max((math.exp(-((t-center)/.065)**2) for center in (.62,1.8,3.32,5.76,7.22)))
    opening = max(.07,1-.94*blink+.24*surprise-.13*relief)
    for i,obj in enumerate(base["eyes"]):
        obj.scale.z = (.020 if i%2==0 else .017)*opening
        keyed(obj,"scale",frame)
        if i%2:
            x = -.081 if i==1 else .081
            obj.location.x = x+.011+.012*reach+.008*surprise
            keyed(obj,"location",frame)
    for side,brow in zip((-1,1),brows):
        brow.location.z = .183+.024*surprise+.008*relief+.008*reach
        brow.rotation_euler.y = side*(.20*reach-.25*surprise-.10*relief)
        keyed(brow,"location",frame); keyed(brow,"rotation_euler",frame)
    mouth.scale = (.046*(1-.40*surprise),.016,.008+.023*surprise)
    keyed(mouth,"scale",frame)
    for index,part in enumerate(smile):
        points = [Vector((x+.01,-.183,.023+z*relief + .004*surprise)) for x,z in smile_pts[index:index+2]]
        orient(part,*points,frame)
        part.scale = (max(.001,relief),max(.001,relief),max(.001,relief))
        keyed(part,"scale",frame)

    power = track(t, [(0,0),(2.99,0),(3.08,28),(3.40,15),(4.1,17),(8,15)])
    beacon.energy = power
    keyed(beacon,"energy",frame)
    emission.default_value = .28+power*.15
    emission.keyframe_insert("default_value",frame=frame)
    # The small button physically moves toward its housing under fingertip.
    button = bpy.data.objects["Kiosk button"]
    button.location.y = -.045+.011*track(t,[(0,0),(2.95,0),(3.0,1),(3.12,1),(3.2,0),(8,0)])
    keyed(button,"location",frame)

    push = track(t, [(0,0),(1.5,.14),(3.1,.72),(4.4,1),(8,.9)])
    camera.location = Vector((2.9,-7.1,2.85)).lerp(Vector((1.8,-5.9,2.55)),push)
    aim = Vector((.04,.12,1.52)).lerp(Vector((.14,.04,1.78)),push)
    lens = 43+8*push
    if extended:
        # Wide establishing view, side medium, hand insert, face/reaction, closing wide.
        if seconds < 4:
            camera.location = Vector((2.9,-7.5,3.4)).lerp(Vector((2.4,-7.1,3.1)),seconds/4)
            aim, lens = Vector((.12,.15,1.45)), 40
        elif seconds < 8:
            camera.location = Vector((-3.2,-5.6,2.5)).lerp(Vector((-2.7,-5.1,2.4)),(seconds-4)/4)
            aim, lens = Vector((.05,.1,1.65)), 53
        elif seconds < 11:
            camera.location = Vector((1.65,-2.8,2.12))
            aim, lens = Vector((.54,.03,1.47)), 65
        elif seconds < 15:
            camera.location = Vector((-.8,-3.5,2.12))
            aim, lens = Vector((-.08,-.04,1.8)), 60
        else:
            camera.location = Vector((2.0,-6.1,2.85)).lerp(Vector((2.8,-8.0,3.1)),(seconds-15)/5)
            aim, lens = Vector((.08,.12,1.55)), 42
    camera.rotation_euler = (aim-camera.location).to_track_quat("-Z","Y").to_euler()
    camera_data.lens = lens
    keyed(camera,"location",frame); keyed(camera,"rotation_euler",frame); keyed(camera_data,"lens",frame)

print(f"Contact max error: {max(contact_errors):.4f} m")
scene.frame_end = frame_count
scene.frame_set(args.test_frame or 1)
scene.render.filepath = str(output/"frame-")
if build_only:
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"sinyal-pilot.blend"))
elif args.test_frame is not None:
    scene.render.filepath = str(output/f"test-{args.test_frame:04d}.png")
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"sinyal-pilot.blend"))
    bpy.ops.render.render(animation=True)
