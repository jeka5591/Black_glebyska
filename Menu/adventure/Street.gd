extends Node
## First-floor gate, physical panels, moving car and the upper landing.
const NightBlock := preload("NightBlock.gd")
const Panels := preload("Panels.gd")
const Entrance := preload("../location/Entrance.gd")
const Landing := preload("upper/Floor13.gd")
const CODE := "1950"
const DESTINATION := 13
const HEIGHT_PER_FLOOR := 2.96
const RISE := (DESTINATION - 1) * HEIGHT_PER_FLOOR
const TRIP := 8.15
const Z := -3.639
# Leave the player's radius and a small margin in front of the inner doors.
const SAFE_X := -1.405
const PORCH := Vector3(.195,-.885,5.32)
enum Phase { OUTSIDE, KEYPAD, UNLOCK, ENTER, CALL, OPEN, BOARD, PANEL, CLOSE, RIDE, ARRIVE, EXPLORE }

var game
var place: Entrance
var landing: Landing
var person: CharacterBody3D
var eye: Camera3D
var signs: Panels
var phase := Phase.OUTSIDE
var clock := 0.
var digits := ""
var error := 0.
var _pending := false
var _call := false
var _inspect := false
var _pointed := ""

func setup(owner_game: Node3D) -> void:
	game = owner_game
	person = game.visitor
	eye = game.eye
	place = game.entrance.instantiate()
	place.night = true
	game.carriage.add_child(place)
	person.get_node("ReflectionActor").add_car_lighting(game.carriage)
	var block := NightBlock.new()
	block.name = "NightBlock"
	place.model.add_child(block)
	block.attach(place.model)
	signs = Panels.new()
	signs.name = "Indicators"
	place.add_child(signs)
	signs.attach(place.model)
	game.world.background_color = Color("101c36")
	game.world.ambient_light_color = Color(.573,.695,.923)
	game.world.ambient_light_energy = .057
	game.get_node("Moon").show()
	reset_position()

func _begin(which: Phase) -> void:
	phase = which
	clock = 0.
	digits = ""
	error = 0.
	_pending = false
	_pointed = ""
	_inspect = false
	game.hud.point_at(Vector2.ZERO,0.)
	game.cursor()

func in_panel() -> bool:
	return phase in [Phase.KEYPAD,Phase.PANEL]

func cancel_inspection() -> void:
	_inspect = false

func can_turn() -> bool:
	return not in_panel() and phase != Phase.UNLOCK

func limit_look(yaw_delta := 0.0) -> void:
	if phase in [Phase.OUTSIDE,Phase.ENTER]:
		# Keep the entire view on the facade until the threshold is behind us.
		var near := smoothstep(4.65,.85,person.position.z)
		# Clamp the requested angle before Euler wrap, including fast mouse flicks.
		person.rotation.y = clampf(person.rotation.y+yaw_delta,-.32-.36*near,.26+.43*near)
		game.pitch = clampf(game.pitch,-.84-.11*near,.46+.26*near)
		eye.rotation.x = game.pitch
	elif yaw_delta != 0.:
		person.rotate_y(yaw_delta)

func reset_position() -> void:
	if phase == Phase.OUTSIDE:
		game.stand(PORCH,0.,.068,53.)
	elif phase == Phase.ENTER:
		game.stand(Vector3(.092,.01,1.469),0.,-.07,59.)
	elif phase in [Phase.CALL,Phase.OPEN,Phase.BOARD]:
		game.stand(Vector3(.122,.009,-3.267),1.121,-.153)
	elif phase == Phase.EXPLORE:
		game.stand(Vector3(.402,.011,Z+.488),.369,-.175)

func _by_intercom() -> bool:
	var p := person.position
	return p.z < 1.86 and p.x < 1.025 and p.x > -.72 and p.y > -.14

func _by_lift() -> bool:
	var p := person.position
	return p.x < .531 and absf(p.z-Z) < 1.014

func _in_car() -> bool:
	return person.position.x < -1.485 and absf(person.position.z-Z) < .385

func interact() -> void:
	if phase == Phase.OUTSIDE and _by_intercom():
		_begin(Phase.KEYPAD)
		signs.show_code("")
		game.view(Vector3(-.382,1.397,.270),Vector3(-.382,1.397,0),58.)
		eye.near = .011
	elif phase == Phase.CALL and _by_lift():
		_begin(Phase.OPEN)
		signs.call_light(true)
		game.sound.play("key",-8.)
	elif phase == Phase.BOARD and _in_car():
		_begin(Phase.PANEL)
		game.view(Vector3(-1.411,1.144,-3.682),Panels.BUTTONS+Vector3(0,-.048,0),58.)
		eye.near = .018
	else:
		return
	person.velocity = Vector3.ZERO
	game.hud.press()
	_prompt()

func _back() -> void:
	if phase == Phase.KEYPAD:
		signs.show_code("")
		game.stand(person.position,person.rotation.y,game.pitch,59.)
		_begin(Phase.OUTSIDE)
	else:
		game.stand(person.position,person.rotation.y,game.pitch)
		_begin(Phase.BOARD)
	_prompt()

func _hover(at: Vector2) -> String:
	var external := phase == Phase.KEYPAD
	var label := signs.at_point(eye,at,external)
	if label != "":
		var nodes := signs.keypad if external else signs.floors
		var point := eye.unproject_position(nodes[label].global_position)
		game.hud.point_at(point,signs.radius(eye,external)*.88)
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND)
	else:
		game.hud.point_at(Vector2.ZERO,0.)
		Input.set_default_cursor_shape(Input.CURSOR_ARROW)
	_pointed = label
	return label

func handle_panel_input(event: InputEvent) -> bool:
	if not in_panel():
		if phase == Phase.EXPLORE and event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
			_inspect = event.pressed
			return true
		return false
	if event is InputEventMouse:
		var hit := _hover(event.position)
		if event is InputEventMouseButton and event.pressed:
			if event.button_index == MOUSE_BUTTON_RIGHT:
				_back()
			elif event.button_index == MOUSE_BUTTON_LEFT and hit != "":
				choose(hit)
		return true
	if event is InputEventKey and event.pressed and not event.echo:
		var key: int = event.physical_keycode if event.physical_keycode else event.keycode
		if phase == Phase.PANEL and key in [KEY_W,KEY_A,KEY_S,KEY_D,KEY_UP,KEY_LEFT,KEY_DOWN,KEY_RIGHT]:
			_back()
		elif key >= KEY_0 and key <= KEY_9:
			choose(str(key-KEY_0))
		elif key >= KEY_KP_0 and key <= KEY_KP_9:
			choose(str(key-KEY_KP_0))
		elif key == KEY_BACKSPACE:
			choose("back")
		elif key in [KEY_DELETE, KEY_C]:
			choose("C")
		elif key in [KEY_ENTER, KEY_KP_ENTER, KEY_K]:
			choose("K")
		elif key == KEY_E and _pointed != "":
			choose(_pointed)
		elif key == KEY_E and phase == Phase.PANEL:
			choose("13")
	return true

func _deny() -> void:
	error = 1.32
	game.sound.play("denied",-10.)

func choose(label: String) -> void:
	if not in_panel():
		return
	if error > 0.0:
		error = 0.
		digits = ""
	if phase == Phase.KEYPAD:
		if signs.keypad.has(label):
			signs.press(signs.keypad[label])
			game.sound.play("key",-8.)
		if label == "C":
			digits = ""
		elif label == "back":
			digits = digits.left(maxi(0,digits.length()-1))
		elif label != "K" and label.length() == 1 and label.is_valid_int():
			digits += label
		signs.show_code(digits)
		if digits == CODE:
			signs.unlock()
			game.sound.play("latch",-5.)
			_begin(Phase.UNLOCK)
		elif digits.length() >= 4 or label == "K":
			_deny()
	elif phase == Phase.PANEL:
		if label in ["back","C"]:
			digits = ""
			return
		if label == "K":
			_deny()
			return
		if label == "13" or (digits == "1" and label == "3"):
			_select_floor()
			return
		if signs.floors.has(label):
			signs.press(signs.floors[label],Vector3.RIGHT*.0017)
		if label == "1" and digits == "":
			digits = "1"
			game.sound.play("key",-10.)
		else:
			_deny()
	_prompt()

func _select_floor() -> void:
	if not _in_car() or place.lift_moving():
		return
	signs.press(signs.floors["13"],Vector3.RIGHT*.0017)
	signs.destination(true)
	game.sound.play("key",-6.)
	# Drop the close-up immediately. Retain the walker's actual position,
	# heading and pitch instead of teleporting to a fixed mark in the car.
	game.stand(person.position,person.rotation.y,game.pitch)
	_begin(Phase.CLOSE)

func _gate(delta: float) -> void:
	if phase == Phase.OUTSIDE:
		var focus := smoothstep(4.45,1.32,person.position.z)
		eye.fov = move_toward(eye.fov,lerpf(53.,62.,focus),40.*delta)
	elif phase == Phase.UNLOCK and not _pending and clock >= .53:
		_pending = true
		signs.show_code("")
		# The real door swings out. Step clear of its entire swept arc.
		game.stand(Vector3(.093,.01,1.463),0.,-.077,59.)
		place.set_entry_open(true)
		game.sound.play("door",-7.)
	elif phase == Phase.UNLOCK and _pending and not place.entry_moving():
		_begin(Phase.ENTER)
	elif phase == Phase.ENTER and person.position.z < -.48:
		place.set_entry_open(false)
		game.sound.play("door",-9.,.95)
		_begin(Phase.CALL)

func _start_ride() -> void:
	place.depart()
	signs.get_node("Code").hide()
	game.get_node("Moon").hide()
	game.world.background_color = Color(.025,.027,.039)
	game.world.ambient_light_energy = .109
	landing = game.upper.instantiate()
	landing.arriving_car = true
	landing.position = Vector3(0.,RISE,Z+landing.CAR_AXIS)
	landing.hide()
	game.add_child(landing)
	game.apply_video()
	_begin(Phase.RIDE)
	game.sound.play("ride",-6.)

func _lift() -> void:
	if phase == Phase.OPEN:
		if not _call and clock > .52:
			_call = true
			game.sound.play("arrival",-10.)
			place.set_lift_open(true)
			game.sound.play("slide",-11.)
		if _call and not place.lift_moving():
			signs.call_light(false)
			_begin(Phase.BOARD)
	elif phase == Phase.CLOSE:
		if clock >= .367 and not _pending:
			_pending = true
			place.set_lift_open(false)
			game.sound.play("slide",-10.)
		elif _pending and not place.lift_moving():
			_start_ride()
	elif phase == Phase.RIDE:
		# Smooth acceleration and braking with a long constant-speed cruise.
		var u := clampf(clock/TRIP,0.,1.)
		var h := _height(u)
		game.carriage.position.y = h * RISE
		eye.position.y = game.HEIGHT + .0036*sin(clock*20.8)*sin(PI*u)
		signs.set_floor(1+roundi((DESTINATION-1)*h))
		if u >= .951:
			landing.show()
		if u >= 1.0:
			eye.position.y = game.HEIGHT
			game.carriage.position.y = RISE
			signs.set_floor(DESTINATION)
			signs.destination(false)
			game.sound.play("arrival",-7.)
			_begin(Phase.ARRIVE)
	elif phase == Phase.ARRIVE:
		if not _pending and clock >= .41:
			_pending = true
			place.set_lift_open(true)
			game.sound.play("slide",-10.)
		elif _pending and not place.lift_moving():
			_begin(Phase.EXPLORE)

func _height(t: float) -> float:
	const A := .162
	if t < A:
		return .5*t*t/(A*(1.-A))
	if t > 1.-A:
		return 1.-.5*(1.-t)*(1.-t)/(A*(1.-A))
	return (t-.5*A)/(1.-A)

func tick(intent: Vector2, delta: float) -> void:
	clock += delta
	if error > 0.0:
		error = maxf(0.,error-delta)
		if error == 0.0:
			digits = ""
			signs.show_code("")
	if phase in [Phase.CLOSE, Phase.RIDE, Phase.ARRIVE]:
		# The capsule and car share a parent. Keep walking in the car's local
		# frame, with the sill guarded until both pairs of doors have parted.
		game.move(intent,delta,1.23)
		if person.position.x > SAFE_X:
			person.position.x = SAFE_X
			person.velocity.x = minf(person.velocity.x,0.)
	elif phase in [Phase.OUTSIDE,Phase.ENTER,Phase.CALL,Phase.OPEN,Phase.BOARD,Phase.EXPLORE]:
		game.move(intent,delta,.76 if _inspect else 1.79)
		if phase in [Phase.OUTSIDE,Phase.ENTER]:
			# Restrict the approach to the actual steps and porch, even while
			# walking backwards. The camera opens up after crossing the door.
			person.position.x = clampf(person.position.x,-.483,1.019)
			person.position.z = minf(person.position.z,5.68)
			limit_look()
		elif phase in [Phase.CALL,Phase.OPEN,Phase.BOARD]:
			person.position.z = minf(person.position.z,-.47)
			eye.fov = move_toward(eye.fov,69.,delta*26.)
		elif phase == Phase.EXPLORE:
			eye.fov = move_toward(eye.fov,32. if _inspect else 69.,delta*170.)
		if person.position.y < -1.44:
			reset_position()
	_gate(delta)
	_lift()
	_prompt()

func _prompt() -> void:
	var action := ""
	var goal := ""
	var extra := ""
	var key_help := ""
	var aiming := phase in [Phase.OUTSIDE,Phase.ENTER,Phase.CALL,Phase.BOARD,Phase.OPEN]
	match phase:
		Phase.OUTSIDE:
			if _by_intercom():
				action = "набрать код домофона"
			else:
				goal = "Подойти к домофону"
		Phase.KEYPAD:
			goal = "Домофон"
			extra = "Код подъезда   1950"
			key_help = "Цифры или ЛКМ     C   Сброс     ПКМ   Назад"
			if error > 0.:
				key_help = "Неверный код. Попробуйте ещё раз"
		Phase.UNLOCK:
			goal = "Дверь открыта"
		Phase.ENTER:
			goal = "Войти в подъезд"
		Phase.CALL:
			if _by_lift():
				action = "вызвать лифт"
			else:
				goal = "Подойти к первому лифту слева"
		Phase.OPEN:
			goal = "Лифт открывается"
		Phase.BOARD:
			if _in_car():
				action = "выбрать этаж"
			else:
				goal = "Войти в кабину"
		Phase.PANEL:
			goal = "Выбрать 13-й этаж"
			key_help = "Выберите 13 мышью или на клавиатуре     ПКМ   Назад"
			if digits == "1":
				extra = "Набрано   1"
			if error > 0.:
				key_help = "Жене нужен 13-й этаж"
		Phase.ARRIVE, Phase.EXPLORE:
			if phase == Phase.ARRIVE or clock < 3.24:
				goal = "13 этаж"
	game.hud.update_text(action,goal,extra,key_help,false,true,true,aiming,error>0.,in_panel())
