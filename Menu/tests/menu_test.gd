extends SceneTree
var menu
var failures := 0

func _initialize():
	if not "--demo-test" in OS.get_cmdline_user_args():
		printerr("Use -- --demo-test to isolate menu settings.")
		quit(2)
		return
	call_deferred("_test")

func check(condition: bool, message: String):
	print("OK  " if condition else "FAIL ", message)
	if not condition:
		failures += 1

func press(key: Key):
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = key
		ev.physical_keycode = key
		ev.pressed = down
		root.push_input(ev, true)

func click(p: Vector2):
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = p
		event.pressed = down
		root.push_input(event, true)

func capture(name: String):
	await process_frame
	await RenderingServer.frame_post_draw
	var dir := OS.get_environment("MENU_SHOTS")
	if not dir.is_empty():
		root.get_texture().get_image().save_png(dir.path_join(name + ".png"))

func _test():
	menu = load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(menu)
	await process_frame
	print("Canvas ", menu.size, " window ",root.size)
	check(menu.page == menu.Page.MAIN, "Main menu")
	check(menu.look == 1 and menu.design == 1, "Default theme and buttons are both Comic")
	await capture("Default")
	var started: float = menu.anim_time
	await process_frame
	check(menu.anim_time > started, "Flight is animated")
	for i in 3:
		press([KEY_1, KEY_2, KEY_3][i])
		for j in 3:
			check(menu.look == i and menu.design == (i+j)%3, "Theme %s + button style %s" % [i+1, 1+(i+j)%3])
			await process_frame
			press(KEY_B)
	click(Vector2(96, 974))
	click(Vector2(371, 974))
	check(menu.look == 0 and menu.design == 1, "Clickable footer, independent button style")
	click(Vector2(266,597))
	check(menu.page == menu.Page.OPTIONS, "Settings by mouse")
	await capture("Options")
	press(KEY_RIGHT)
	press(KEY_DOWN)
	press(KEY_LEFT)
	check(menu.look == 1 and menu.design == 0, "Settings arrows")
	click(Vector2(1051, menu.dialog_row(0).get_center().y))
	check(menu.look == 0 and menu.design == 0, "Previous style by mouse")
	press(KEY_DOWN)
	press(KEY_DOWN)
	press(KEY_ENTER)
	check(not menu.animation_on, "Freeze flight")
	press(KEY_ENTER)
	press(KEY_ESCAPE)
	press(KEY_DOWN)
	press(KEY_ENTER)
	check(menu.page == menu.Page.HELP, "Controls by keyboard")
	await capture("Help")
	press(KEY_ENTER)
	press(KEY_ESCAPE)
	check(menu.page == menu.Page.CONFIRM and menu.focus_row == 0, "Exit defaults to cancel")
	await capture("Exit")
	press(KEY_ENTER)
	check(menu.page == menu.Page.MAIN, "Back after cancelling")
	press(KEY_2)
	click(Vector2(244,490))
	check(menu.page == menu.Page.LOADING, "Start walk")
	await capture("Load")
	var limit := Time.get_ticks_msec() + 60000
	while menu.page == menu.Page.LOADING and Time.get_ticks_msec() < limit:
		await process_frame
	check(menu.page == menu.Page.WALK and menu.walk != null, "Entrance loaded")
	if menu.page == menu.Page.WALK:
		await capture("Play")
		check(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "Game mouse captured")
		var pos: Vector3 = menu.walk.visitor.position
		press(KEY_ESCAPE)
		check(menu.page == menu.Page.PAUSE and not menu.walk.get_node("Hints").visible and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "Pause")
		await capture("Pause")
		check(menu.walk.visitor.position.is_equal_approx(pos), "Physics paused")
		press(KEY_ESCAPE)
		check(menu.page == menu.Page.WALK and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "Resume")
		press(KEY_H)
		check(not menu.walk.get_node("Hints").visible, "Game receives H")
		press(KEY_ESCAPE)
		press(KEY_ENTER)
		check(not menu.walk.get_node("Hints").visible, "Hidden hints remain hidden")
		press(KEY_ESCAPE)
		press(KEY_DOWN)
		press(KEY_ENTER)
		await capture("Return")
		check(menu.page == menu.Page.MAIN and menu.walk == null and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "Back to menu")
		check(menu.look == 1 and menu.design == 1, "Appearance retained")
	print("FAILED CHECKS: ", failures)
	quit(1 if failures else 0)
