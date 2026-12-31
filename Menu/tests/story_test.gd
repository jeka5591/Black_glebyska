extends SceneTree
## Exercise the same controls and collision path as the playable story.
## Use --fixed-fps 60 --script res://tests/story_test.gd -- --demo-test
const DT := 1.0/60.
var app
var story
var street
var actor: CharacterBody3D
var checks := 0
var failed := 0

func _initialize() -> void:
	if not "--demo-test" in OS.get_cmdline_user_args():
		quit(2)
		return
	call_deferred("_test")

func check(ok: bool, message: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		push_error("%s   %s" % [message, str(actor.position) if actor else "-"])

func key(code: Key) -> void:
	for down in [true,false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = down
		root.push_input(event,true)

func mouse(point: Vector2, button := MOUSE_BUTTON_LEFT) -> void:
	for down in [true,false]:
		var event := InputEventMouseButton.new()
		event.button_index = button
		event.position = point
		event.pressed = down
		root.push_input(event,true)

func wait_steps(count: int, intent := Vector2.ZERO) -> void:
	for i in count:
		await physics_frame
		story.step(intent,DT)

func aim(point: Vector3) -> void:
	var direction: Vector3 = (point-story.eye.global_position).normalized()
	actor.rotation.y = atan2(-direction.x,-direction.z)
	story.pitch = asin(direction.y)
	story.eye.rotation.x = story.pitch

func go(x: float, z: float, limit := 200, reachable := true) -> void:
	var goal := Vector3(x,0,z)
	for i in limit:
		var delta := goal-actor.position
		delta.y = 0.
		if delta.length() < .012:
			break
		var local := actor.basis.inverse()*delta
		await wait_steps(1,Vector2(local.x,local.z)*5.)
	await wait_steps(9)
	var residual := goal-actor.position
	residual.y = 0
	if reachable:
		check(residual.length() < .065,"Cannot reach "+str(goal))
	check(actor.is_on_floor(),"Lost the floor")
	print("Target ",goal," actual ",actor.position)

func pause() -> void:
	var marker: float = story.elapsed
	key(KEY_ESCAPE)
	check(app.page == app.Page.PAUSE and not story.captured,"No pause")
	await wait_steps(4)
	check(is_equal_approx(story.elapsed,marker),"The timeline continued on pause")
	key(KEY_ESCAPE)
	check(app.page == app.Page.WALK and story.captured,"No resume")

func _room(reverse := false) -> void:
	check(story.stage == story.Stage.INTRO,"No opening cutscene")
	var fixture := story.bedroom.model.get_node("Ceiling fixture") as MeshInstance3D
	for i in fixture.mesh.get_surface_count():
		check(not fixture.get_active_material(i).emission_enabled, "Bedroom lamp glows")
	check(not story.bedroom.has_node("Lamp"), "Ceiling light still enabled")
	var moon_energy: float = story.bedroom.get_node("WindowLight").light_energy
	await wait_steps(45)
	check(story.bedroom.sleeper.is_visible_in_tree(),"Missing Zhenya")
	var face: Node3D = story.bedroom.sleeper.get_child(0)
	check(face.global_basis.z.dot(Vector3.RIGHT) > .94,"Sleeper is not facing the wall")
	check(face.global_basis.z.dot(face.global_position.direction_to(story.eye.global_position)) < 0., "Establishing shot shows face")
	await pause()
	await wait_steps(224)
	check(face.global_basis.z.dot(-story.eye.global_basis.z) > .74, "Close-up is not behind Zhenya")
	await wait_steps(145)
	check(story.stage == story.Stage.SLEEP and not story.bedroom.sleeper.is_visible_in_tree(),"Missing first-person view")
	check(story.hud._action == "проснуться","Wake prompt")
	check(story.hud.panes.used == 1 and story.hud._key.visible, "Wake glass or E key is missing")
	check(-story.eye.global_basis.z.x > .8, "Pillow camera faces away from the wall")
	key(KEY_E)
	await wait_steps(95)
	check(story.stage == story.Stage.BREAKFAST and not story.hud._black.visible,"Did not wake up")
	check(story.hud.panes.used == 4 and not story.hud._key.visible, "Goal and movement keycaps")
	check(story.eye.global_basis.z.x > .8, "Camera did not turn towards the door")
	key(KEY_E)
	check(story.stage == story.Stage.BREAKFAST,"Can eat from bed")
	await go(-.65,1.255)
	aim(story.bedroom.DOOR)
	check(story.room_action() == "выйти и покушать","Breakfast prompt")
	key(KEY_E)
	await wait_steps(60)
	check(story.stage == story.Stage.MEAL and story.hud._black.color.a == 1.,"Breakfast not hidden")
	await wait_steps(73)
	check(story.stage == story.Stage.PREPARE,"Did not return to bedroom")
	check(is_equal_approx(moon_energy,story.bedroom.get_node("WindowLight").light_energy), "Breakfast switched to daylight")
	check(story.room_action() == "собрать рюкзак", "The first item is not in view")
	check(story.hud.panes.used == 2, "Packing list or action panel missing")
	var title: String = story.hud.TASKS[1]
	var width: float = story.hud._width(story.hud.NORMAL,title,29)
	check(125.+width+25. < story.hud.panes.get_child(0).get_rect().end.x,"School uniform text overflows")
	aim(story.bedroom.DOOR)
	key(KEY_E)
	check(story.stage == story.Stage.PREPARE,"Can skip both items")
	if reverse:
		key(KEY_R)
		await go(-.458,.198)
		aim(story.bedroom.SUIT)
		key(KEY_E)
		await wait_steps(90)
		check(story.dressed and not story.packed and story.stage == story.Stage.PREPARE,"Must pack after changing")
		key(KEY_R)
		check(story.room_action() == "собрать рюкзак","Reset after changing")
	await go(-.528,.773)
	aim(story.bedroom.BAG)
	key(KEY_E)
	await wait_steps(109)
	check(story.packed and not story.bedroom.bag.visible and not story.bedroom.books.visible,"Backpack still here")
	if not reverse:
		check(not story.dressed and story.stage == story.Stage.PREPARE,"One item unlocks exit")
		await go(-.458,.198)
		aim(story.bedroom.SUIT)
		key(KEY_E)
		await wait_steps(90)
	check(story.dressed and not story.bedroom.uniform.visible,"Suit still on chair")
	check(story.stage == story.Stage.LEAVE,"Door not ready")
	await go(-.628,1.214)
	aim(story.bedroom.DOOR)
	key(KEY_E)
	await wait_steps(80)
	check(story.stage == story.Stage.TRAVEL and story.hud._black.color.a == 1.,"Car transition not covered")
	check(story.sound.CLIPS["drive"].get_length() > 5.0,"Car sound too short")
	await wait_steps(330)
	check(story.stage == story.Stage.TOWN and not story.hud._black.visible,"Could not reach entrance")

func _entry(keyboard := false) -> void:
	street = story.street
	check(street.phase == street.Phase.OUTSIDE,"Incorrect initial street phase")
	check(story.world.background_color.v < .29,"Daytime at the entrance")
	for dx in [-3700,18063]:
		story.turn(Vector2(dx,dx))
		check(absf(actor.rotation.y) < PI*.5 and signf(actor.rotation.y) == -signf(dx),"Can look backwards outside")
		check(absf(story.eye.rotation.x)<.90,"Outdoor pitch")
	key(KEY_R)
	await wait_steps(90,Vector2.DOWN)
	check(actor.position.z <= 5.681 and actor.is_on_floor(),"Can walk off the approach")
	key(KEY_R)
	await go(.185,.0,255,false)
	check(actor.position.z > .19 and not street.place.entry_open,"Opened without code")
	await go(.131,1.362)
	key(KEY_E)
	check(street.phase == street.Phase.KEYPAD and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE,"Panel disabled")
	check(story.hud.panes.used == 5 and story.hud._shortcuts.size() == 3, "Keypad glass and shortcuts")
	await pause()
	check(Input.mouse_mode == Input.MOUSE_MODE_VISIBLE,"Lost the keypad mouse on resume")
	for button in [KEY_1,KEY_9,KEY_4,KEY_0]:
		key(button)
	check(street.error > 0. and not street.place.entry_open,"Wrong code accepted")
	check(story.hud.panes.used == 2 and story.hud._warning, "Glass keypad error did not replace controls")
	await wait_steps(95)
	check(street.digits.is_empty(),"Wrong code left on screen")
	key(KEY_5)
	key(KEY_C)
	check(street.digits.is_empty(), "Clear key failed")
	key(KEY_KP_1)
	key(KEY_KP_9)
	key(KEY_8)
	key(KEY_BACKSPACE)
	check(street.digits == "19","Keypad correction")
	mouse(Vector2(50,90),MOUSE_BUTTON_RIGHT)
	check(street.phase == street.Phase.OUTSIDE and not street.place.entry_open,"Cannot cancel keypad")
	key(KEY_E)
	if keyboard:
		for button in [KEY_KP_1,KEY_9,KEY_5,KEY_KP_0]:
			key(button)
	else:
		for digit in "1950":
			var pixel: Vector2 = story.eye.unproject_position(street.signs.keypad[digit].global_position)
			check(street.signs.at_point(story.eye,pixel,true) == digit,"Keypad projection "+digit)
			mouse(pixel)
	await wait_steps(112)
	check(street.phase == street.Phase.ENTER and street.place.entry_open,"Correct code did not open door")
	story.turn(Vector2(4420,0))
	check(absf(actor.rotation.y)<PI*.5,"Turning unlocked before threshold")
	actor.rotation.y = 0.
	await go(.103,-1.23)
	story.turn(Vector2(1320,0))
	check(absf(actor.rotation.y)>2.6,"Still cannot turn in lobby")
	await wait_steps(76)
	check(street.phase == street.Phase.CALL and not street.place.entry_open,"Door left open")
	await go(.11,-3.635,133)
	await go(-1.70,-3.635,68,false)
	check(actor.position.x>-.938 and not street.place.lift_open,"Walked into uncalled lift")
	key(KEY_E)
	await wait_steps(167)
	check(street.phase == street.Phase.BOARD and street.place.lift_open,"Lift did not arrive")

func _mirror_preview() -> void:
	var mirror = street.place.mirror
	var frozen: Transform3D = actor.global_transform
	var time: float = street.clock
	var lamp: Light3D = street.place._cabin_light
	var key_13: MeshInstance3D = street.signs.floors["13"]
	var rim: int = street.signs._surface(key_13,"Turned chrome")
	var steel := key_13.get_surface_override_material(rim) as ShaderMaterial
	check(steel != null and steel.get_shader_parameter("fittings") == street.signs.ENVIRONMENT_MAP, "No cabin image on chrome")
	check(mirror.reflected.cull_mask & story.scene_look.LAYER == 0, "Recursive screen effect in the mirror")
	check(mirror.target.size == Vector2i(700,1176), "Default reflection resolution")
	key(KEY_ESCAPE)
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(app.page == app.Page.VIDEO and not story.captured, "Could not open graphics inside the car")
	key(KEY_RIGHT)
	check(mirror.target.size == Vector2i(900,1512) and mirror.target.msaa_3d == Viewport.MSAA_4X, "Ultra reflection not applied")
	check(mirror.target.render_target_update_mode == SubViewport.UPDATE_ONCE, "Paused mirror not refreshed after resize")
	key(KEY_RIGHT)
	check(mirror.target.size == Vector2i(350,588) and not lamp.shadow_enabled, "Low graphics did not apply to car")
	check(key_13.get_surface_override_material(rim) == null, "Low profile keeps the steel pass")
	await wait_steps(3,Vector2.UP)
	check(actor.global_transform.is_equal_approx(frozen) and is_equal_approx(street.clock,time), "Video options changed player or lift state")
	key(KEY_LEFT)
	key(KEY_LEFT)
	check(steel != null and key_13.get_surface_override_material(rim) == steel, "Chrome not restored after changing profile")
	check(lamp.shadow_enabled and mirror.target.size == Vector2i(700,1176), "Original shadows or mirror not restored")
	key(KEY_ESCAPE)
	key(KEY_ESCAPE)
	check(app.page == app.Page.WALK and story.captured, "Lost input after video options")
	mirror._process(DT)
	check(mirror.target.render_target_update_mode == SubViewport.UPDATE_ALWAYS, "Reflection frozen after graphics preview")

func _ride(keyboard := false) -> void:
	await go(-1.81,-3.612,108)
	var body = actor.get_node("ReflectionActor")
	aim(street.place.mirror.glass.global_position)
	body._process(DT)
	var visible_in_mirror: bool = body.visible and body.model.get_child_count() == 7
	for part in body.model.get_children():
		visible_in_mirror = visible_in_mirror and part.layers == body.LAYER
	check(visible_in_mirror, "Zhenya missing from mirror")
	check(story.eye.cull_mask & body.LAYER == 0, "Avatar in first person")
	check(street.place.mirror.reflected.cull_mask & body.LAYER != 0, "Reflection excludes player")
	check(body.model.global_basis.z.dot(-actor.global_basis.z) > .975, "Body faces wrong way")
	await _mirror_preview()
	actor.rotation.y = 0.
	key(KEY_E)
	key(KEY_W)
	check(street.phase == street.Phase.BOARD and not story.eye.top_level, "Walking did not dismiss lift keypad")
	key(KEY_E)
	check(street.phase == street.Phase.PANEL,"Did not enter lift panel")
	check(story.hud.panes.used == 5 and not story.hud._warning, "Missing elevator controls")
	var wrong: Vector2 = story.eye.unproject_position(street.signs.floors["9"].global_position)
	mouse(wrong)
	check(street.phase == street.Phase.PANEL and street.error > 0.,"Wrong floor accepted")
	check(story.hud.panes.used == 2 and story.hud._warning,"Invalid floor warning")
	mouse(Vector2(2,2),MOUSE_BUTTON_RIGHT)
	key(KEY_E)
	var correct: Vector2 = story.eye.unproject_position(street.signs.dest_button())
	check(street.signs.at_point(story.eye,correct,false) == "13","Bad button 13 projection")
	var before_press := actor.position
	if keyboard:
		key(KEY_1)
		check(street.digits=="1" and street.phase==street.Phase.PANEL,"Did not wait for second digit")
		key(KEY_KP_3)
	else:
		mouse(correct)
	check(actor.position.is_equal_approx(before_press) and not story.eye.top_level, "Moved player on selection")
	await wait_steps(38,Vector2.RIGHT)
	var at_door: float = story._foot
	await wait_steps(8,Vector2.RIGHT)
	check(is_equal_approx(story._foot,at_door), "Footsteps at closed door while blocked")
	check(actor.position.x > -1.5 and actor.position.x <= street.SAFE_X+.001,"Cannot walk along closing doors or escaped")
	await wait_steps(57,Vector2.LEFT)
	check(actor.position.x < -2.05 and actor.position.x > -2.20,"Back wall blocked too early or escaped through wall")
	await wait_steps(54)
	check(street.phase == street.Phase.RIDE and not street.place.lift_open,"Car moving with open doors")
	check(story.hud.panes.used == 0 and not story.hud._key.visible, "Stale hints while moving")
	check(body.gait.weight == 0., "Walking into the wall keeps the legs moving")
	var animated := false
	var still: float = body.gait.phase
	var numbers := {1:true}
	var last_height := 0.
	var monotonic := true
	var contained := true
	var moves := [Vector2.RIGHT, Vector2.UP, Vector2.LEFT, Vector2.DOWN]
	var lo := Vector2(INF,INF)
	var hi := Vector2(-INF,-INF)
	for i in 517:
		var step_dir: Vector2 = moves[(i/60) % 4] if i < 480 else Vector2.ZERO
		await wait_steps(1,step_dir)
		var pos := Vector2(actor.position.x,actor.position.z)
		if body.gait.weight > .7 and not is_equal_approx(body.gait.phase,still):
			body._process(DT)
			var gait = body.gait
			var moving_hand: Transform3D = gait.get_bone_pose(gait.FOREARM)
			var moving_leg: Transform3D = gait.get_bone_pose(gait.SHIN)
			if not moving_hand.is_equal_approx(Transform3D.IDENTITY) and not moving_leg.is_equal_approx(Transform3D.IDENTITY):
				animated = true
		lo = lo.min(pos)
		hi = hi.max(pos)
		contained = contained and absf(actor.position.y) < .02 and pos.x >= -2.19 and pos.x <= -1.40 and absf(pos.y-street.Z)<.31
		numbers[street.signs.number] = true
		if i == 134:
			var before: float = body.gait.phase
			await pause()
			check(is_equal_approx(before,body.gait.phase),"Paused footsteps changed pose")
		if story.carriage.position.y < last_height:
			monotonic = false
		last_height = story.carriage.position.y
	print("In-car bounds ",lo," to ",hi)
	check(hi.x-lo.x>.65 and hi.y-lo.y>.5,"Cannot walk in both axes during ride")
	check(contained,"Escaped the moving car")
	check(animated, "Moving player did not animate the hands and legs")
	check(body.gait.weight == 0., "Vertical cabin travel was mistaken for a step")
	check(monotonic and numbers.size() == 13,"Incomplete or decreasing floor counter "+str(numbers))
	check(is_equal_approx(story.carriage.position.y,street.RISE),"Lift misaligned vertically")
	var at_arrival := actor.position
	await wait_steps(18,Vector2.UP)
	check(actor.position.distance_to(at_arrival) > .18 and street.phase == street.Phase.ARRIVE,"Cannot walk as doors open")
	await wait_steps(125)
	check(street.phase == street.Phase.EXPLORE and street.place.lift_open,"Not on floor 13")
	check(street.landing.is_visible_in_tree(),"Upper landing hidden")
	var mirror = street.place.get_node("Mirror")
	story.eye.look_at(mirror.glass.global_position)
	mirror._process(DT)
	check(mirror.target.render_target_update_mode == SubViewport.UPDATE_ALWAYS, "Missing mirror on floor 13")
	check(mirror.reflected.global_position.y > street.RISE, "Reflection stuck downstairs")
	body._process(DT)
	check(body.visible and body.global_position.y >= street.RISE-.006, "Zhenya did not reach the upper mirror")
	check(not street.place.model.get_node("NightBlock").visible, "Facade travelled with cabin")
	story.eye.rotation = Vector3(story.pitch,0.,0.)
	check(absf(street.landing.position.z-street.landing.CAR_AXIS-street.Z)<.0001,"Doorway misaligned")
	await go(-1.83,street.Z)
	await go(.251,street.Z,167)
	await go(-.34,street.Z+.45,108)
	var door := street.landing.model.find_child("ServiceDoor",true,false) as Node3D
	var closed := door.global_transform
	for side in [-.435,-.122,.046]:
		await go(side,street.Z+.25)
		key(KEY_E)
		mouse(Vector2(900,521))
		await go(side,street.Z+1.55,98,false)
		check(door.global_transform.is_equal_approx(closed),"Refuse door moved")
		check(actor.position.z < street.Z+.633,"Passed through refuse door")
	await go(-.173,street.Z-1.715,175)
	await go(-1.61,street.Z-1.715,87,false)
	check(actor.position.x>-.78,"Walked into second lift")
	await go(-.23,street.Z-1.715)
	await go(-.23,street.Z-4.34,192)
	await go(2.611,street.Z-4.34,183)
	await go(-2.218,street.Z-4.34,261)
	key(KEY_R)
	await wait_steps(18)
	check(actor.is_on_floor() and street.phase == street.Phase.EXPLORE,"Reset skipped the landing")

func _test() -> void:
	app = load("res://Menu.tscn").instantiate()
	root.add_child(app)
	await process_frame
	key(KEY_ENTER)
	check(app.page == app.Page.LOADING,"No loading screen")
	var limit := Time.get_ticks_msec()+180000
	while app.page == app.Page.LOADING and Time.get_ticks_msec()<limit:
		await process_frame
	if app.page != app.Page.WALK or app.walk == null:
		push_error("Story did not start")
		quit(1)
		return
	story = app.walk
	story.set_physics_process(false)
	actor = story.visitor
	var second := "--reverse" in OS.get_cmdline_user_args()
	await _room(second)
	if story.street != null:
		await _entry(second)
		if street.phase == street.Phase.BOARD:
			await _ride(second)
	key(KEY_ESCAPE)
	key(KEY_UP)
	key(KEY_ENTER)
	await process_frame
	check(app.page == app.Page.MAIN and app.walk == null,"Cannot return to menu")
	print("Story: ",checks," checks, ",failed," failures")
	app.free()
	# The dummy mixer runs in wall time, independent of fixed physics ticks.
	# Let its audio thread release the last playback buffers before shutdown.
	var finish := Time.get_ticks_msec()+220
	while Time.get_ticks_msec() < finish:
		await process_frame
	quit(1 if failed else 0)
