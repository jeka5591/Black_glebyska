extends Node3D
## Bind to the buttons in the original GLB. The plates, key legends and
## mounting hardware all stay in the model, including in the reflection.
const POLISH := preload("CabinMetal.gdshader")
const ENVIRONMENT_MAP := preload("CabinRadiance.png")
const INTERCOM := Vector3(-.382,1.414,0.)
const BUTTONS := Vector3(-1.408,1.192,-4.132)
const CALL := Vector3(-.948,1.143,-4.136)
const KEY_ORDER := "1234567890KC"
const SEGMENTS := ["abcdef","bc","abged","abgcd","fgbc","afgcd","afgecd","abc","abcdefg","abcdfg"]
const TYPE := [
	["01110","10001","10011","10101","11001","10001","01110"],
	["00100","01100","10100","00100","00100","00100","11111"],
	["01110","10001","00001","00110","01000","10000","11111"],
	["11110","00001","00001","01110","00001","00001","11110"],
	["00010","00110","01010","10010","11111","00010","00010"],
	["11111","10000","11110","00001","00001","10001","01110"],
	["00110","01000","10000","11110","10001","10001","01110"],
	["11111","00001","00010","00100","01000","01000","01000"],
	["01110","10001","10001","01110","10001","10001","01110"],
	["01110","10001","10001","01111","00001","00010","01100"],
]
var _metal: Array[Dictionary] = []
var keypad := {}
var floors := {}
var _panel: MeshInstance3D
var _entry_digits: MeshInstance3D
var _car_digits: MeshInstance3D
var _landing_digits: MeshInstance3D
var _call_light: MeshInstance3D
var _call_button: MeshInstance3D
var _dark: StandardMaterial3D
var _halo := -1
var _reader := -1
var _pressed: Node3D
var _rest := Vector3.ZERO
var _age := 0.
var number := 0

func _material(tint: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = tint
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

func _surface(item: MeshInstance3D, match_name: String) -> int:
	for i in item.mesh.get_surface_count():
		if item.mesh.surface_get_material(i).resource_name == match_name:
			return i
	push_error("Missing surface " + match_name + " in " + item.name)
	return -1

func _display(title: String, at: Vector3, color: Color) -> MeshInstance3D:
	var display := MeshInstance3D.new()
	display.name = title
	display.position = at
	display.material_override = _material(color)
	display.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(display)
	return display

func attach(model: Node3D) -> void:
	_panel = model.get_node("Intercom")
	_reader = _surface(_panel,"Panel | Red light pipe")
	for label in KEY_ORDER:
		keypad[label] = _panel.get_node("Key_"+label)
	for floor_number in range(1,14):
		floors[str(floor_number)] = model.get_node("Cabin/CarKey_%02d" % floor_number)
	_dark = _material(Color("223048"))
	_halo = _surface(floors["13"],"Floor 13 • blue halo")
	destination(false)
	_call_button = model.get_node("LiftACall")
	_call_light = _display("CallLight",CALL+Vector3(.0019,0,0),Color("8ce7ff"))
	var ring := TorusMesh.new()
	ring.inner_radius = .0136
	ring.outer_radius = .0161
	ring.rings = 28
	ring.ring_segments = 8
	_call_light.mesh = ring
	_call_light.rotation.z = PI/2.
	_call_light.hide()
	_entry_digits = _display("Code",INTERCOM+Vector3(.0002541,.0091476,.01579),Color("ff5529"))
	_car_digits = _display("InsideNumber",Vector3(-1.4095,1.9405,-4.13158),Color("d4f4ff"))
	_landing_digits = _display("LandingNumber",Vector3(-.93712,2.123,-3.639),Color("70d3ff"))
	_landing_digits.rotation.y = PI*.5
	var inside := model.get_node("Cabin/CarPanel") as MeshInstance3D
	var outside := model.get_node("LiftA") as MeshInstance3D
	# Cover the two baked digits only. Other parts of the panel remain metal.
	inside.set_surface_override_material(_surface(inside,"LED segments"), _material(Color("091db0")))
	outside.set_surface_override_material(_surface(outside,"Ice blue LED"), _dark)
	set_floor(1)
	for piece: MeshInstance3D in model.get_node("Cabin").find_children("Car*","MeshInstance3D",false,false):
		if piece.name.begins_with("CarKey_") or piece == inside:
			_finish(piece)

func _finish(piece: MeshInstance3D) -> void:
	for i in piece.mesh.get_surface_count():
		var base := piece.mesh.surface_get_material(i) as StandardMaterial3D
		if base == null or base.resource_name not in ["Button rim","Turned chrome","Brushed stainless steel","Printed key legends"]:
			continue
		var steel := ShaderMaterial.new()
		steel.shader = POLISH
		steel.set_shader_parameter("fittings",ENVIRONMENT_MAP)
		steel.set_shader_parameter("pivot_height",piece.position.y)
		steel.set_shader_parameter("tint", base.albedo_color)
		steel.set_shader_parameter("metalness",base.metallic)
		if base.resource_name == "Brushed stainless steel":
			steel.set_shader_parameter("surface",base.albedo_texture)
			steel.set_shader_parameter("relief",base.normal_texture)
			steel.set_shader_parameter("brushed",true)
			steel.set_shader_parameter("strength",.39)
			steel.set_shader_parameter("rough",.457)
		elif base.resource_name == "Printed key legends":
			steel.set_shader_parameter("printed",true)
			steel.set_shader_parameter("surface",base.albedo_texture)
			steel.set_shader_parameter("strength",.48)
			steel.set_shader_parameter("rough",base.roughness)
		else:
			steel.set_shader_parameter("strength",.88 if base.resource_name == "Turned chrome" else .671)
			steel.set_shader_parameter("rough",base.roughness)
		_metal.append({"mesh":piece,"surface":i,"shader":steel})

func polish(enabled: bool) -> void:
	# Printed faces use their existing ink texture. The separately animated
	# selected-floor halo and the painted operator icon stay independent.
	for part in _metal:
		part.mesh.set_surface_override_material(part.surface,part.shader if enabled else null)

func unlock() -> void:
	_panel.set_surface_override_material(_reader,_material(Color("5bffab")))
	_entry_digits.material_override = _material(Color("adffac"))

func dest_button() -> Vector3:
	return floors["13"].global_position

func destination(active: bool) -> void:
	floors["13"].set_surface_override_material(_halo,null if active else _dark)

func call_light(active: bool) -> void:
	_call_light.visible = active
	if active:
		press(_call_button,Vector3.LEFT*.00175)

func press(button: Node3D, offset := Vector3.FORWARD*.00158) -> void:
	if _pressed:
		_pressed.position = _rest
	_pressed = button
	_rest = button.position
	_age = 0.
	button.position = _rest+offset

func _process(delta: float) -> void:
	if _pressed != null:
		_age += delta
		if _age > .127:
			_pressed.position = _rest
			_pressed = null

func _quad(mesh: ImmediateMesh, p: Vector2, width: float, height: float) -> void:
	var a := Vector3(p.x-width/2.,p.y+height/2.,0)
	var b := a+Vector3.RIGHT*width
	var d := a+Vector3.DOWN*height
	var c := d+Vector3.RIGHT*width
	for pt in [a,b,c,a,c,d]:
		mesh.surface_add_vertex(pt)

func show_code(text: String) -> void:
	if text == "":
		_entry_digits.mesh = null
		return
	var mesh := ImmediateMesh.new()
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in text.length():
		var segments: String = SEGMENTS[text[i].to_int()]
		for k in 7:
			if "abcdefg"[k] not in segments:
				continue
			var x: int = [0,1,1,0,-1,-1,0][k]
			var y: int = [2,1,-1,-2,-1,1,0][k]
			var center := Vector2(i*.0108416+x*.002956,y*.002705)
			if x == 0:
				_quad(mesh,center,.00482,.00094)
			else:
				_quad(mesh,center,.00096,.00424)
	mesh.surface_end()
	_entry_digits.mesh = mesh

func set_floor(value: int) -> void:
	if number == value:
		return
	number = value
	var led := ImmediateMesh.new()
	var text := str(value)
	led.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in text.length():
		var pixels: Array = TYPE[text[i].to_int()]
		for row in 7:
			for col in 5:
				if pixels[row][col] == "1":
					var dx := col-2.+(i-(text.length()-1)*.5)*6.5
					_quad(led,Vector2(dx,3.-row)*.0046,.00346,.00348)
	led.surface_end()
	_car_digits.mesh = led
	_landing_digits.mesh = led
	_landing_digits.scale = Vector3(1.69,1.69,1.)

func at_point(camera: Camera3D, point: Vector2, intercom: bool) -> String:
	# Project the buttons through the actual camera. The same hit test works
	# in fullscreen and in a resized, letterboxed window.
	var buttons := keypad if intercom else floors
	var nearest := ""
	var best := INF
	var reach := radius(camera,intercom)
	for key in buttons:
		var center := camera.unproject_position(buttons[key].global_position)
		var d := point.distance_to(center)
		if d < best and d <= reach:
			nearest = key
			best = d
	return nearest

func radius(camera: Camera3D, intercom: bool) -> float:
	var p: Vector3 = keypad["5"].global_position if intercom else floors["9"].global_position
	var q := p + Vector3.UP*(.0102 if intercom else .0249)
	return camera.unproject_position(p).distance_to(camera.unproject_position(q))
