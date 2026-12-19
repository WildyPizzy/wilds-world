extends SceneTree

const SIZE := Vector2i(480, 270)

func _initialize() -> void:
	call_deferred("capture")

func add_spot(stage: Node3D, position: Vector3, target: Vector3, color: Color, energy: float, spread: float) -> void:
	var light := SpotLight3D.new()
	stage.add_child(light)
	light.position = position
	light.look_at(target)
	light.light_color = color
	light.light_energy = energy
	light.spot_range = 14.0
	light.spot_angle = spread
	light.spot_attenuation = 0.35
	light.shadow_enabled = true

func capture() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2 and args.size() != 3:
		printerr("Usage: capture.gd -- /path/sinyal.glb /path/output [inspect]")
		quit(2)
		return
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	var error := document.append_from_file(args[0], state)
	if error != OK:
		printerr("GLB loading error: ", error)
		quit(1)
		return
	var imported := document.generate_scene(state, 24.0, false)
	var cameras := imported.find_children("*", "Camera3D", true, false)
	var players := imported.find_children("*", "AnimationPlayer", true, false)
	if cameras.size() != 1 or players.size() != 1:
		printerr("Expected one camera and one animation player")
		imported.free()
		quit(1)
		return
	var camera := cameras[0] as Camera3D
	var player := players[0] as AnimationPlayer
	var metadata = JSON.parse_string(FileAccess.get_file_as_string(args[0].get_basename() + ".json"))
	if metadata == null or metadata.frames.size() != 72:
		printerr("Missing exact 72-frame camera and beacon metadata")
		imported.free()
		quit(1)
		return
	var combined := Animation.new()
	combined.length = 71.0 / 24.0
	for clip_name in player.get_animation_list():
		if clip_name == "RESET":
			continue
		var clip := player.get_animation(clip_name)
		for track_index in range(clip.get_track_count()):
			clip.copy_track(track_index, combined)
	print("Imported camera ", camera.name, ", ", player.get_animation_list().size(), " clips, ", combined.get_track_count(), " animation tracks")
	if args.size() == 3 and args[2] == "inspect":
		imported.free()
		quit(0)
		return
	var library := AnimationLibrary.new()
	library.add_animation("timeline", combined)
	player.add_animation_library("comparison", library)
	var viewport := SubViewport.new()
	viewport.size = SIZE
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	viewport.msaa_3d = Viewport.MSAA_4X
	root.add_child(viewport)
	var stage := Node3D.new()
	viewport.add_child(stage)
	stage.add_child(imported)
	var world := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.026, 0.045, 0.09)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.36, 0.47, 0.72)
	environment.ambient_light_energy = 0.42
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	world.environment = environment
	stage.add_child(world)
	# Rebuild Blender area-light roles as wide Godot spotlights (Y-up).
	add_spot(stage, Vector3(-0.62, 2.88, -0.26), Vector3(-0.3, 0.5, 0.1), Color(1.0, 0.63, 0.39), 3.5, 64)
	add_spot(stage, Vector3(-3.6, 4.8, -2.6), Vector3(0, 1.2, 0), Color(0.31, 0.49, 1), 7.5, 60)
	add_spot(stage, Vector3(1, 2.9, 4), Vector3(0, 1.4, 0), Color(0.48, 0.63, 0.94), 3.4, 60)
	add_spot(stage, Vector3(2.4, 1.65, 1.75), Vector3(0.6, 1.5, -0.3), Color(0.28, 0.75, 0.65), 2.8, 45)
	var beacon := OmniLight3D.new()
	beacon.position = Vector3(0.77, 1.66, 0.30)
	beacon.light_color = Color(0.16, 1.0, 0.67)
	beacon.omni_range = 2.3
	stage.add_child(beacon)
	var signal_materials: Array[StandardMaterial3D] = []
	for node in imported.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		for index in range(mesh.get_surface_override_material_count()):
			var material := mesh.get_active_material(index)
			if material is StandardMaterial3D and material.resource_name == "Aqua beacon" and not signal_materials.has(material):
				signal_materials.append(material)
	camera.make_current()
	player.play("comparison/timeline")
	player.pause()
	DirAccess.make_dir_recursive_absolute(args[1])
	for frame in range(72):
		player.seek(frame / 24.0, true)
		camera.fov = rad_to_deg(metadata.frames[frame].camera_fov_y)
		beacon.light_energy = metadata.frames[frame].signal_energy / 8.0
		for material in signal_materials:
			material.emission_enabled = true
			material.emission_energy_multiplier = metadata.frames[frame].signal_emission
		await process_frame
		await RenderingServer.frame_post_draw
		var image := viewport.get_texture().get_image()
		var filename := args[1].path_join("frame-%04d.png" % (frame + 1))
		if image.save_png(filename) != OK:
			printerr("Unable to write ", filename)
			quit(1)
			return
	print("Captured 72 frames at ", SIZE, ", signal materials: ", signal_materials.size())
	quit()
