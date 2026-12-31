extends Node3D
## A second instance of Zhenya's original standing mesh. The main view
## excludes this layer, while the planar camera sees it in the actual car.
const Gait := preload("WalkCycle.gd")
const LAYER := 1 << 18
const EYES := Vector3(-.00625, 1.58625, .139)
const NECK := Gait.NECK
const MIRROR_WALL := -3.131
const PANEL_WALL := -4.139
const REAR_WALL := -2.391
const DOOR_PLANE := -1.179
const CAR := Rect2(REAR_WALL,PANEL_WALL,DOOR_PLANE-REAR_WALL,MIRROR_WALL-PANEL_WALL)

@onready var model: Node3D = $Zhenya
@onready var player: CharacterBody3D = get_parent()
@onready var eye: Camera3D = $"../Eye"
var _head: Array[MeshInstance3D] = []
var _rest: Array[Transform3D] = []
var _scale := 1.0
var gait := Gait.new()

func _ready() -> void:
	eye.cull_mask &= ~LAYER
	_scale = eye.position.y / EYES.y
	model.scale = Vector3.ONE * _scale
	for part in model.get_children():
		if part is MeshInstance3D:
			part.layers = LAYER
			if part.name.left(2).to_int() in [1,2,3]:
				_head.append(part)
				_rest.append(part.transform)
	add_child(gait)
	gait.attach(model)
	# Resolve the final camera pose before the off-axis mirror is rendered.
	process_priority = 60

func _process(_delta: float) -> void:
	# Player coordinates are relative to the moving floor on both landings.
	var p := player.position
	visible = not eye.top_level and p.x < .85 and absf(p.z + 3.639) < 1.65
	if not visible:
		return
	var look := -eye.global_basis.z
	var yaw := atan2(look.x,look.z)
	var pitch := clampf(asin(clampf(look.y,-1.,1.)),-.62,.49)
	var nod := Basis(Vector3.RIGHT,-pitch)
	var tilt := Transform3D(nod,NECK - nod*NECK)
	var facing := Basis(Vector3.UP, yaw)
	var offset := facing * (tilt * EYES) * _scale
	var center := p - Vector3(offset.x, 0., offset.z)
	if p.x < -1.35:
		# The shoulders are wider than the walking capsule. Keep the coat
		# tucked inside the car when the camera is right against a wall.
		var width := .31+.062*gait.weight
		var depth := .164+.144*gait.weight
		var size_x := width*absf(facing.x.x) + depth*absf(facing.z.x)
		var size_z := width*absf(facing.x.z) + depth*absf(facing.z.z)
		center.x = clampf(center.x,REAR_WALL+size_x,DOOR_PLANE-size_x)
		center.z = clampf(center.z,PANEL_WALL+size_z,MIRROR_WALL-size_z)
	gait.pose(facing,center,CAR if p.x < -1.35 else Rect2())
	for i in _head.size():
		_head[i].transform = gait.head * tilt * _rest[i]
	transform = player.transform.affine_inverse() * Transform3D(facing,center)

func add_car_lighting(car: Node3D) -> void:
	# Two broad, low-specular returns from the mirror and silver rear wall.
	# Restrict them to the player. The cabin already has its own ceiling lamp.
	_bounce(car, Vector3(-1.61,1.70,-2.86), Color("fff3e8"), .32)
	_bounce(car, Vector3(-2.51,1.41,-3.69), Color("dceaff"), .142)

func _bounce(car: Node3D, at: Vector3, color: Color, strength: float) -> void:
	var source := OmniLight3D.new()
	source.name = "CabinBounce"
	source.light_color = color
	source.light_energy = strength
	source.light_specular = .18
	source.light_cull_mask = LAYER
	source.omni_attenuation = .54
	source.omni_range = 2.45
	source.position = at
	car.add_child(source)
