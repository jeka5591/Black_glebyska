extends Node3D
## The bedroom and first-person camera persist until the cut to the street.
## All timelines advance in physics time so Esc freezes a transition mid-cut.
const Video := preload("../VideoSettings.gd")
const SceneLook := preload("SceneLook.gd")
const Body := preload("ReflectionActor.gd")
const Street := preload("Street.gd")
const Bedroom := preload("attic/Bedroom.gd")
const Hints := preload("Hints.gd")
const Foley := preload("Foley.gd")
const HEIGHT := 1.555
const INTRO_SECONDS := 5.85
const DRIVE_SECONDS := 5.15
const LOOK := .00225
enum Stage { INTRO, SLEEP, WAKE, BREAKFAST, MEAL, PREPARE, PACKING, DRESSING, LEAVE, TRAVEL, TOWN }

@export var entrance: PackedScene
@export var upper: PackedScene
@onready var bedroom: Bedroom = $Bedroom
@onready var carriage: Node3D = $Carriage
@onready var visitor: CharacterBody3D = $Carriage/Visitor
@onready var reflection: Body = $Carriage/Visitor/ReflectionActor
@onready var eye: Camera3D = $Carriage/Visitor/Eye
@onready var hud: Hints = $Hints/Interface
@onready var sound: Foley = $Foley
@onready var world: Environment = $Sky.environment
var video := Video.new()
var scene_look := SceneLook.new()
var street: Street
var stage := Stage.INTRO
var elapsed := 0.0
var packed := false
var dressed := false
var pitch := 0.0
var captured := true
var _changed := false
var _foot := 0.0
var _step := 0
var _sleep_yaw := 0.0
var _sleep_pitch := 0.0
var _pillow_basis := Basis.IDENTITY

func _ready() -> void:
	eye.add_child(scene_look)
	apply_video()
	visitor.position = Bedroom.FEET
	eye.top_level = true
	eye.near = .026
	hud.blackout(1.0)
	capture(true)
	_intro()
	sound.play("breath",-14.)

func apply_video() -> void:
	scene_look.configure(self,video)

func _exit_tree() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func capture(active: bool) -> void:
	captured = active
	sound.pause_sounds(not active)
	if not active and street != null:
		street.cancel_inspection()
	$Transitions.visible = active
	cursor()

func cursor() -> void:
	var panel: bool = street != null and street.in_panel()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if captured and not panel else Input.MOUSE_MODE_VISIBLE
	if not panel or not captured:
		Input.set_default_cursor_shape(Input.CURSOR_ARROW)

func _begin(which: Stage) -> void:
	stage = which
	elapsed = 0.0
	_changed = false
	visitor.velocity = Vector3.ZERO

func _unhandled_input(event: InputEvent) -> void:
	if not captured:
		return
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_H:
		$Hints.visible = not $Hints.visible
		return
	if stage == Stage.TOWN and street.handle_panel_input(event):
		return
	if event is InputEventMouseMotion:
		turn(event.relative)
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_E: interact()
			KEY_R: reset_position()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		interact()

func turn(motion: Vector2) -> void:
	if stage == Stage.SLEEP:
		_sleep_yaw = clampf(_sleep_yaw-motion.x*LOOK,-.37,.37)
		_sleep_pitch = clampf(_sleep_pitch-motion.y*LOOK,-.26,.32)
		return
	if not (stage in [Stage.BREAKFAST,Stage.PREPARE,Stage.LEAVE] or (stage == Stage.TOWN and street.can_turn())):
		return
	var sensitivity := LOOK * eye.fov/69.
	pitch = clampf(pitch - sensitivity * motion.y, -1.42, 1.42)
	if stage == Stage.TOWN:
		street.limit_look(-sensitivity * motion.x)
	else:
		visitor.rotate_y(-sensitivity * motion.x)
	eye.rotation.x = pitch

func _held(a: Key, b: Key) -> float:
	return float(Input.is_physical_key_pressed(a) or Input.is_physical_key_pressed(b))

func _physics_process(delta: float) -> void:
	var intent := Vector2(_held(KEY_D,KEY_RIGHT) - _held(KEY_A,KEY_LEFT),
		_held(KEY_S,KEY_DOWN) - _held(KEY_W,KEY_UP))
	step(intent,delta)

# The integration test drives the very same movement, collision and timeline.
func step(intent: Vector2, delta: float) -> void:
	if not captured:
		return
	elapsed += delta
	match stage:
		Stage.INTRO:
			_intro()
			bedroom.breathe(delta)
			if elapsed >= INTRO_SECONDS:
				_begin(Stage.SLEEP)
				bedroom.sleeper.hide()
				hud.letterbox(0.)
				_pillow_view()
		Stage.SLEEP:
			bedroom.breathe(delta)
			_pillow_view()
			hud.blackout(1.-smoothstep(.06,.68,elapsed))
		Stage.WAKE:
			_wake()
		Stage.BREAKFAST, Stage.PREPARE, Stage.LEAVE:
			move(intent,delta,1.51)
			if visitor.position.y < -1.0:
				reset_position()
		Stage.MEAL:
			_breakfast()
		Stage.PACKING:
			bedroom.pack(minf(elapsed/1.26,1.0))
			hud.blackout(smoothstep(.88,1.16,elapsed) - smoothstep(1.26,1.63,elapsed))
			if elapsed >= 1.63:
				packed = true
				_after_item()
		Stage.DRESSING:
			hud.blackout(smoothstep(0,.27,elapsed)-smoothstep(.83,1.22,elapsed))
			if elapsed > .38:
				bedroom.uniform.hide()
			if elapsed >= 1.23:
				dressed = true
				_after_item()
		Stage.TRAVEL:
			_travel()
		Stage.TOWN:
			var old := visitor.position
			street.tick(intent,delta)
			if not eye.top_level:
				reflection.gait.track_step(visitor.position-old,delta,(_step%2)+_foot/Body.Gait.STEP)
			return
	_room_prompt()

func move(intent: Vector2, delta: float, speed: float, max_x := INF) -> void:
	var input := Vector3(intent.x,0,intent.y).limit_length()
	var motion := visitor.basis * input * speed
	visitor.velocity.x = move_toward(visitor.velocity.x,motion.x,delta*13.0)
	visitor.velocity.z = move_toward(visitor.velocity.z,motion.z,delta*13.0)
	visitor.velocity.y = -1.0 if visitor.is_on_floor() else visitor.velocity.y - delta*12.0
	var old := visitor.position
	visitor.move_and_slide()
	# Count steps only after the closed sill has stopped forward motion.
	if visitor.position.x > max_x:
		visitor.position.x = max_x
		visitor.velocity.x = minf(visitor.velocity.x,0.)
	var dist := Vector2(visitor.position.x-old.x,visitor.position.z-old.z).length()
	if visitor.is_on_floor():
		_foot += dist
		var length := Body.Gait.STEP if stage == Stage.TOWN else .73
		if _foot >= length:
			_foot -= length
			_step += 1
			sound.play("step",-14.5 if stage == Stage.TOWN else -17.,.89 + .041*(_step % 5))

func view(point: Vector3, target: Vector3, degrees: float, roll := 0.) -> void:
	eye.top_level = true
	eye.global_position = point
	eye.look_at(target,Vector3.UP)
	eye.rotate_object_local(Vector3.BACK,roll)
	eye.fov = degrees

func stand(point: Vector3, yaw: float, look_down: float, degrees := 69.) -> void:
	reflection.gait.reset()
	visitor.position = point
	visitor.rotation = Vector3(0,yaw,0)
	visitor.velocity = Vector3.ZERO
	pitch = look_down
	eye.top_level = false
	eye.position = Vector3(0,HEIGHT,0)
	eye.rotation = Vector3(pitch,0,0)
	eye.fov = degrees
	eye.near = .035

func _intro() -> void:
	# Two dolly shots. Keep the workstation in view before moving to the pillow.
	hud.letterbox(.78)
	hud.blackout(maxf(1.-smoothstep(.0,.63,elapsed),smoothstep(INTRO_SECONDS-.43,INTRO_SECONDS,elapsed)))
	if elapsed < 2.8:
		var t := smoothstep(-1.25,4.4,elapsed)
		view(Vector3(-.801,1.589,1.717).lerp(Vector3(-.42,1.424,1.302),t),
			Vector3(.29,1.037,-.252).lerp(Vector3(.724,.888,.133),t),60.-6.*t)
	else:
		var t := smoothstep(1.32,6.34,elapsed)
		view(Vector3(.146,1.242,1.027).lerp(Vector3(.34,1.161,.898),t),
			Vector3(.971,.831,.622).lerp(Vector3(1.012,.817,.697),t),38.-5.2*t,-.035)

func _pillow_view() -> void:
	var origin := Bedroom.PILLOW
	var dir := Vector3(1.,.303,-.129).normalized()
	var right := dir.cross(Vector3.UP).normalized()
	dir = dir.rotated(right,_sleep_pitch).rotated(Vector3.UP,_sleep_yaw)
	view(origin,origin+dir,69.,-.475)
	_pillow_basis = eye.global_basis

func _wake() -> void:
	hud.blackout(0.)
	var t := smoothstep(.0,1.49,elapsed)
	var upright := Bedroom.FEET + Vector3.UP*HEIGHT
	var pos := Bedroom.PILLOW.lerp(upright,t)
	pos.y += .199*sin(t*PI)
	# Roll upright and look past the window, even if the player looked
	# around on the pillow. A shortest-arc rotation can flip mid-turn here.
	var start := -_pillow_basis.z
	var end := (Bedroom.DOOR-upright).normalized()
	var yaw := lerpf(atan2(-start.x,-start.z),atan2(-end.x,-end.z),t)
	var tilt := lerpf(asin(start.y),asin(end.y),t)+.297*sin(t*PI)
	var look := Basis(Vector3.UP,yaw) * Basis(Vector3.RIGHT,tilt)
	eye.global_transform = Transform3D(look*Basis(Vector3.BACK,-.475*(1.-t)),pos)
	if t >= 1.0:
		bedroom.get_up()
		reset_to_door()
		_begin(Stage.BREAKFAST)

func reset_to_door() -> void:
	var d := Bedroom.DOOR-(Bedroom.FEET+Vector3.UP*HEIGHT)
	stand(Bedroom.FEET,atan2(-d.x,-d.z),asin(d.normalized().y))

func _breakfast() -> void:
	hud.blackout(smoothstep(.0,.34,elapsed)-smoothstep(1.49,1.98,elapsed))
	if not _changed and elapsed >= .63:
		_changed = true
		stand(Bedroom.AFTER_BREAKFAST,.525,-.719)
	if elapsed >= 2.03:
		_begin(Stage.PREPARE)

func _after_item() -> void:
	hud.blackout(0.)
	_begin(Stage.LEAVE if packed and dressed else Stage.PREPARE)

func _travel() -> void:
	hud.blackout(smoothstep(0.,.39,elapsed)-smoothstep(DRIVE_SECONDS+.59,DRIVE_SECONDS+1.23,elapsed))
	if not _changed and elapsed >= .43:
		_changed = true
		bedroom.queue_free()
		sound.play("drive",-4.)
	if street == null and elapsed > .89:
		street = Street.new()
		street.name = "Building"
		add_child(street)
		street.setup(self)
		apply_video()
	if elapsed >= DRIVE_SECONDS+1.24:
		hud.blackout(0.)
		_begin(Stage.TOWN)

func reset_position() -> void:
	match stage:
		Stage.BREAKFAST, Stage.LEAVE: reset_to_door()
		Stage.PREPARE: stand(Bedroom.AFTER_BREAKFAST,.525,-.719)
		Stage.TOWN: street.reset_position()

func _can_use(point: Vector3, reach: float, angle: float) -> bool:
	var ray := point - eye.global_position
	return Vector2(ray.x,ray.z).length() < reach and (-eye.global_basis.z).dot(ray.normalized()) > angle

enum Action { NONE, WAKE, EAT, PACK, DRESS, LEAVE }
const PROMPT := ["", "проснуться", "выйти и покушать", "собрать рюкзак", "надеть школьную форму", "выйти из комнаты"]

func room_action() -> String:
	return PROMPT[_target()]

func _target() -> Action:
	if stage == Stage.SLEEP:
		return Action.WAKE
	if stage in [Stage.BREAKFAST,Stage.LEAVE] and _can_use(Bedroom.DOOR,1.18,.39):
		return Action.EAT if stage == Stage.BREAKFAST else Action.LEAVE
	if stage != Stage.PREPARE:
		return Action.NONE
	var bag := not packed and _can_use(Bedroom.BAG,1.40,.851)
	var suit := not dressed and _can_use(Bedroom.SUIT,1.45,.828)
	if bag and suit:
		var look := -eye.global_basis.z
		var to_bag := (Bedroom.BAG-eye.global_position).normalized()
		var to_suit := (Bedroom.SUIT-eye.global_position).normalized()
		bag = look.dot(to_bag) > look.dot(to_suit)
	if bag:
		return Action.PACK
	if suit:
		return Action.DRESS
	return Action.NONE

func interact() -> void:
	if stage == Stage.TOWN:
		street.interact()
		return
	var action := _target()
	if action == Action.NONE:
		return
	hud.press()
	match action:
		Action.WAKE:
			_begin(Stage.WAKE)
			sound.play("cloth",-9.)
		Action.EAT:
			_begin(Stage.MEAL)
			sound.play("door",-8.)
		Action.PACK:
			_begin(Stage.PACKING)
			sound.play("zip",-6.)
		Action.DRESS:
			_begin(Stage.DRESSING)
			sound.play("cloth",-5.)
		Action.LEAVE:
			_begin(Stage.TRAVEL)
			sound.play("door",-10.)

func _room_prompt() -> void:
	var prompt := room_action()
	var goal := ""
	var keys := Hints.NONE
	if stage == Stage.BREAKFAST and prompt == "":
		goal = "Подойти к двери"
		if elapsed < 6.0:
			keys = Hints.MOVE
	if stage == Stage.LEAVE and prompt == "":
		goal = "Вернуться к двери"
	var aiming := stage in [Stage.BREAKFAST,Stage.PREPARE,Stage.LEAVE]
	hud.update_text(prompt,goal,"",keys,stage==Stage.PREPARE,packed,dressed,aiming,false,false)
