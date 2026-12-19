"""Export the saved Sinyal scene and non-glTF animation channels for comparison."""
import json
import math
from pathlib import Path
import sys

import bpy


output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
output.parent.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
camera = scene.camera
beacon = bpy.data.lights["Signal light"]
signal = bpy.data.materials["Aqua beacon"]
emission = signal.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
frames = []
for frame in range(scene.frame_start, scene.frame_end + 1):
    scene.frame_set(frame)
    frames.append({
        "camera_fov_y": 2 * math.atan(math.tan(camera.data.angle_x / 2) * scene.render.resolution_y / scene.render.resolution_x),
        "signal_energy": beacon.energy,
        "signal_emission": emission.default_value,
    })
scene.frame_set(scene.frame_start)
bpy.ops.export_scene.gltf(
    filepath=str(output), export_format="GLB", export_cameras=True,
    export_lights=False, export_animations=True, export_animation_mode="SCENE",
    export_force_sampling=True, export_anim_slide_to_zero=True,
)
output.with_suffix(".json").write_text(json.dumps({"fps": scene.render.fps, "frames": frames}, indent=2), encoding="utf8")
