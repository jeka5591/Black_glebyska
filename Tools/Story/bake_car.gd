extends SceneTree
## Capture the actual closed cabin once. Used by the steel fittings so
## specular reflections cost a single cubemap lookup while the car moves.
const SIZE := 128
const FACE := [Vector3.RIGHT,Vector3.LEFT,Vector3.UP,Vector3.DOWN,Vector3.FORWARD,Vector3.BACK]
const UP := [Vector3.UP,Vector3.UP,Vector3.BACK,Vector3.FORWARD,Vector3.UP,Vector3.UP]

func _initialize() -> void:
	call_deferred("_capture")

func _capture() -> void:
	if DisplayServer.get_name() == "headless":
		printerr("Capture requires a graphics context.")
		quit(1)
		return
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	root.size = Vector2i(SIZE,SIZE)
	root.msaa_3d = Viewport.MSAA_4X
	var room := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(.025,.027,.039)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(.573,.695,.923)
	env.ambient_light_energy = .109
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	room.environment = env
	root.add_child(room)
	var scene = load("res://location/Entrance.tscn").instantiate()
	scene.night = true
	root.add_child(scene)
	scene.depart()
	var eye := Camera3D.new()
	eye.fov = 90.
	eye.near = .012
	eye.far = 12.
	eye.position = Vector3(-1.8155,1.1125,-3.639)
	scene.add_child(eye)
	eye.make_current()
	var strip := Image.create_empty(SIZE,SIZE*6,false,Image.FORMAT_RGB8)
	for i in FACE.size():
		eye.look_at(eye.global_position+FACE[i],UP[i])
		await process_frame
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		if frame.get_size() != Vector2i(SIZE,SIZE):
			push_error("Square viewport required")
			quit(1)
			return
		frame.convert(Image.FORMAT_RGB8)
		strip.blit_rect(frame,Rect2i(0,0,SIZE,SIZE),Vector2i(0,i*SIZE))
	var err := strip.save_png("res://adventure/CabinRadiance.png")
	print("Cabin environment strip. ",error_string(err))
	quit(err)
