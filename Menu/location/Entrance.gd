extends Node3D
## Drop-in location. Positions are local to the threshold. Call the two setters to open or close.
## The car starts at the entrance. The story controller takes it to the upper landing.

@export var light_fittings := true
@export var solid_walls := true
@export var night := false
const MirrorScript := preload("LiftMirror.gd")
const LIFT_Y := 3.639
const LIFT_TRACK := &"LiftDoors"
var entry_open := false
var lift_open := false
var _angle := 0.0
var _moving_panels: Array[Node3D] = []
var _panel_bodies: Array[AnimatableBody3D] = []
var _entry_body: AnimatableBody3D
var _cabin_light: OmniLight3D
@onready var mirror: MirrorScript = $Mirror
@onready var model: Node3D = $Model
@onready var _animator := model.get_node("AnimationPlayer") as AnimationPlayer
@onready var _leaf := model.get_node("Leaf") as Node3D

func _ready() -> void:
    _animator.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    _animator.play(LIFT_TRACK)
    _animator.seek(0.0, true)
    _animator.pause()
    if solid_walls:
        _make_collisions()
    if light_fittings:
        _make_lighting()

func set_entry_open(value: bool) -> void:
    entry_open = value

func set_lift_open(value: bool) -> void:
    if value == lift_open:
        return
    lift_open = value
    mirror.doors_shut = false
    var playback := _animator.current_animation_position if _animator.is_playing() else (-1.0)
    if value:
        _animator.play(LIFT_TRACK)
    else:
        _animator.play_backwards(LIFT_TRACK)
    if playback >= 0.0:
        _animator.seek(playback, true)

func lift_moving() -> bool:
    return _animator.is_playing()

func entry_moving() -> bool:
    return not is_equal_approx(_angle, 1.0 if entry_open else 0.0)

func _physics_process(delta: float) -> void:
    if _animator.is_playing():
        _animator.advance(delta)
        mirror.doors_shut = not lift_open and not lift_moving()
    var t := 1.0 if entry_open else 0.0
    var previous := _angle
    _angle = move_toward(_angle, t, delta / 1.07)
    if previous != _angle:
        _leaf.rotation.y = smoothstep(0.0, 1.0, _angle) * deg_to_rad(90.0)
    if is_instance_valid(_entry_body):
        _entry_body.transform = _leaf.transform
        for i in _panel_bodies.size():
            _panel_bodies[i].global_transform = _moving_panels[i].global_transform

func _shape(parent_node: Node3D, size: Vector3, center: Vector3, incline = 0.0) -> void:
    var box := BoxShape3D.new()
    box.size = size
    var obstacle := CollisionShape3D.new()
    obstacle.shape = box
    obstacle.position = center
    obstacle.rotation.x = incline
    parent_node.add_child(obstacle)

# Bounds are expressed as X / depth into the building / height to match the Blender file.
func _surface(body: Node3D, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> void:
    var size := Vector3(x1-x0, z1-z0, y1-y0)
    _shape(body, size, Vector3(x0+x1, z0+z1, -y0-y1)*0.5)

func _moving(node: Node3D, size: Vector3, offset: Vector3) -> AnimatableBody3D:
    var body := AnimatableBody3D.new()
    body.name = str(node.name) + "Solid"
    body.sync_to_physics = false
    body.transform = global_transform.affine_inverse() * node.global_transform
    add_child(body)
    _shape(body, size, offset)
    return body

func _make_collisions() -> void:
    # Sloped collision keeps a walking capsule steady over the six visible steps.
    var shell := StaticBody3D.new()
    shell.name = "WallsAndFloor"
    add_child(shell)
    _surface(shell,-2.1,5.98,-7.58,-3.69,-1.06,-0.90)
    _surface(shell,-1.12,3.4,-1.952,0.07,-0.22,0.0)
    var a := atan2(0.9,1.835)
    var normal := Vector3(0,cos(a),sin(a))
    _shape(shell, Vector3(4.05,0.14,Vector2(1.835,0.9).length()),
        Vector3(1.374,-0.45,2.8575) - 0.07*normal, a)
    _surface(shell,-1.183,-0.65,-4.97,-1.76,-1.00,0.74)
    _surface(shell,3.39,3.63,-3.82,-1.67,-1.00,0.25)
    _surface(shell,-1.07,-0.79,-1.98,0.44,-0.99,2.64)
    _surface(shell,3.105,3.45,-1.97,0.41,-0.95,2.60)
    _surface(shell,-0.81,-0.179,-0.076,0.256,0.0,2.45)
    _surface(shell,0.623,3.20,-0.125,0.259,0.0,2.46)
    _surface(shell,-0.20,0.64,-0.10,0.26,2.05,2.49)
    _surface(shell,-1.02,1.06,0.035,6.09,-0.16,0.0)
    _surface(shell,-0.979,-0.722,0.209,1.63,0.0,2.63)
    _surface(shell,0.722,1.11,0.209,1.63,0.0,2.63)
    _surface(shell,0.957,1.09,1.607,6.05,0.0,2.63)
    _surface(shell,-1.20,-0.963,1.607,LIFT_Y-0.422,0.0,2.63)
    _surface(shell,-1.20,-0.963,LIFT_Y+0.422,6.07,0.0,2.63)
    _surface(shell,-1.21,-0.963,LIFT_Y-0.422,LIFT_Y+0.422,1.98,2.63)
    _surface(shell,-1.05,1.05,6.031,6.19,0.0,2.63)
    _surface(shell,-1.18,1.19,0.2,6.17,2.62,2.78)
    _surface(shell,-0.99,-0.802,1.641,2.986,1.08,1.47)
    _surface(shell,0.802,1.00,2.88,5.89,0.62,1.465)
    _surface(shell,-0.728,0.648,5.837,6.05,1.046,1.428)
    # Continuous car floor across the sill and an unobstructed 844 mm opening.
    var car := StaticBody3D.new()
    car.name = "CarAndSill"
    add_child(car)
    _surface(car,-2.432,-0.99,3.082,4.19,-0.12,0.0)
    _surface(car,-2.445,-2.391,3.08,4.17,0.0,2.24)
    _surface(car,-2.43,-1.18,3.08,3.13,0.0,2.24)
    _surface(car,-2.43,-1.18,4.139,4.22,0.0,2.24)
    _surface(car,-2.43,-1.18,3.08,4.22,2.20,2.29)
    _surface(car,-1.23,-0.976,3.072,LIFT_Y-0.422,0.0,2.24)
    _surface(car,-1.23,-0.976,LIFT_Y+0.422,4.221,0.0,2.24)
    _entry_body = _moving(_leaf, Vector3(0.818,2.02,0.052), Vector3(-0.411,1.01,-0.043))
    for title in ["LiftALeft","LiftARight","Cabin/CarLeft","Cabin/CarRight"]:
        var node := model.get_node(title) as Node3D
        _moving_panels.append(node)
        if title.begins_with("Cabin"):
            _panel_bodies.append(_moving(node,Vector3(0.437,2.036,0.028),Vector3.ZERO))
        else:
            _panel_bodies.append(_moving(node,Vector3(0.048,1.982,0.431),Vector3.ZERO))

func _bulb(location: Vector3, energy: float, radius: float, color: Color, shadows: bool, specular := 0.48) -> OmniLight3D:
    var point := OmniLight3D.new()
    point.position = location
    point.light_color = color
    point.light_energy = energy
    point.omni_range = radius
    point.omni_attenuation = 1.28
    point.shadow_enabled = shadows
    point.shadow_bias = 0.034
    point.shadow_normal_bias = 0.36
    point.light_specular = specular
    add_child(point)
    return point

func _make_lighting() -> void:
    _bulb(Vector3(0.711,2.285,-4.07), 0.49, 4.12, Color("fff3dc"),true)
    _bulb(Vector3(-0.60,1.84,-4.73), 0.063, 2.41, Color("ffefdd"), false)
    _bulb(Vector3(0.227,1.51,-0.23),0.09,1.82,Color("d8e9ff"),true)
    _cabin_light = _bulb(Vector3(-1.831,2.065,-3.646),0.285,2.78,Color("edf7ff"),true,0.2)
    if night:
        _bulb(Vector3(0.347,2.251,0.462),0.382,3.96,Color("ffdeaf"),true,0.29)
        _bulb(Vector3(0.57,1.89,2.079),0.07,4.51,Color("cddaff"),false,0.16)
    else:
        _bulb(Vector3(1.03,1.94,1.877),0.86,4.95,Color("e1e9ff"),true)
    _bulb(Vector3(-0.429,1.34,0.051),0.032,0.141,Color("ff0e13"),false)

func depart() -> void:
    # Reuse the complete moving car, sill, mirror, door tracks and jambs.
    # No other lower landing geometry or collision should ride with them.
    assert(not lift_open and not lift_moving())
    for item in model.get_children():
        if item is Node3D and item.name not in [&"Cabin",&"LiftA",&"LiftALeft",&"LiftARight"]:
            item.hide()
    for item in get_children():
        if item is OmniLight3D and item != _cabin_light:
            item.hide()
    if solid_walls:
        $WallsAndFloor.collision_layer = 0
        _entry_body.collision_layer = 0
