extends SceneTree
const Video := preload("res://VideoSettings.gd")
var menu
var count := 0
var failures := 0

func _initialize():
	if not "--demo-test" in OS.get_cmdline_user_args():
		printerr("Use -- --demo-test to isolate menu settings.")
		quit(2)
		return
	call_deferred("_test")

func check(condition: bool, message: String):
	count += 1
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

func exercise_graphics():
	click(menu.dialog_row(1).get_center())
	check(menu.page == menu.Page.VIDEO and menu.video.preset() == Video.DEFAULT, "High quality at first launch")
	check(menu.panes.used == 9 and menu._labels.visible, "Graphics and eight glass controls")
	await capture("Graphics")
	press(KEY_RIGHT)
	check(menu.video.values == [3,3,2,3,100], "Ultra mode by keyboard")
	press(KEY_LEFT)
	var light: Rect2 = menu.dialog_row(Video.Row.LIGHT)
	click(Vector2(light.end.x-276,light.get_center().y))
	check(menu.video.values == [1,2,1,2,100] and menu.video.preset() == 4, "Left arrow and custom quality")
	click(Vector2(light.end.x-40,light.get_center().y))
	check(menu.video.preset() == Video.DEFAULT, "Right arrow restores matching preset")
	click(menu.dialog_row(Video.Row.AA).get_center())
	check(menu.video.values[2] == 2, "Custom anti-aliasing")
	click(menu.dialog_row(Video.Row.BRIGHTNESS).get_center())
	for i in 10:
		press(KEY_RIGHT)
	check(menu.video.values[4] == 140, "Brightness cap")
	for i in 16:
		press(KEY_LEFT)
	check(menu.video.values[4] == 70, "Brightness floor")
	click(menu.dialog_row(Video.Row.QUALITY).get_center())
	check(menu.video.preset() == Video.DEFAULT and menu.video.values[4] == 70, "Presets preserve brightness")
	var cfg := ConfigFile.new()
	var copy := Video.new()
	menu.video.store(cfg)
	copy.read(cfg)
	check(menu.video.values == copy.values, "Settings round trip")
	cfg.set_value("video","lighting","invalid")
	cfg.set_value("video","mirror",99999)
	cfg.set_value("video","antialiasing",-1)
	cfg.set_value("video","brightness",207)
	copy.read(cfg)
	check(copy.values == [2,2,1,2,140], "Invalid preferences handled safely")
	click(menu.dialog_row(Video.Row.RESET).get_center())
	check(menu.video.values == [2,2,1,2,100], "Restore default")
	press(KEY_ESCAPE)
	check(menu.page == menu.Page.OPTIONS and menu.focus_row == 1, "Back to settings")
	press(KEY_UP)

func exercise_preview():
	var frozen: float = menu.walk.elapsed
	press(KEY_DOWN)
	press(KEY_ENTER)
	check(menu.page == menu.Page.VIDEO and menu.dialog_box().position.x < 100., "Video settings on left during pause")
	check(menu.panes.used == 9 and menu._labels.visible, "Live settings while paused")
	press(KEY_RIGHT)
	await capture("Preview")
	check(menu.walk.video == menu.video and root.msaa_3d == Viewport.MSAA_4X, "Ultra mode applied live")
	check(menu.walk.scene_look.material.get_shader_parameter("quality") == 3, "Full quality lighting active")
	press(KEY_RIGHT)
	check(not menu.walk.scene_look.visible and root.msaa_3d == Viewport.MSAA_DISABLED, "Low mode disables screen pass and MSAA")
	click(menu.dialog_row(Video.Row.RESET).get_center())
	check(root.msaa_3d == Viewport.MSAA_2X and menu.walk.scene_look.visible, "High mode restored")
	click(menu.dialog_row(Video.Row.BACK).get_center())
	check(menu.page == menu.Page.PAUSE and menu.focus_row == 1 and menu.walk.elapsed == frozen, "No time passes in graphics preview")

func _test():
	menu = load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(menu)
	await process_frame
	print("Canvas ", menu.size, " window ",root.size)
	check(menu.page == menu.Page.MAIN, "Main menu")
	await capture("Default")
	check(not menu.is_processing(), "No animation loop")
	var old_choice: int = menu.selected
	for key in [KEY_1,KEY_2,KEY_3,KEY_B]:
		press(key)
	for pos in [Vector2(96,974),Vector2(371,974)]:
		check(menu._hit(pos) == -1, "Removed footer has no click target")
		click(pos)
	check(menu.page == menu.Page.MAIN and menu.selected == old_choice, "No style hotkeys")
	click(menu.option_rect(1).get_center())
	check(menu.page == menu.Page.OPTIONS, "Settings by mouse")
	check(menu.panes.visible and menu.panes.used == 4, "Settings glass")
	check(menu.ROWS[menu.Page.OPTIONS] == ["Полный экран", "Графика", "Назад"], "Fullscreen, graphics and Back")
	await capture("Options")
	await exercise_graphics()
	press(KEY_UP)
	check(menu.focus_row == 2, "Wrap to Back")
	press(KEY_ENTER)
	press(KEY_DOWN)
	press(KEY_ENTER)
	check(menu.page == menu.Page.HELP, "Controls by keyboard")
	check(menu.panes.used == 10, "All hotkeys have keycaps")
	await capture("Help")
	press(KEY_ENTER)
	press(KEY_ESCAPE)
	check(menu.page == menu.Page.CONFIRM and menu.focus_row == 0, "Exit defaults to cancel")
	check(menu.panes.used == 3, "Confirmation glass")
	await capture("Exit")
	press(KEY_ENTER)
	check(menu.page == menu.Page.MAIN, "Back after cancelling")
	check(menu.panes.used == 0 and not menu.panes.visible and not menu._labels.visible, "No glass left on the main menu")
	click(menu.option_rect(0).get_center())
	check(menu.page == menu.Page.LOADING, "Start walk")
	check(not menu.panes.visible and not menu._labels.visible, "Glass hidden during loading")
	await capture("Load")
	var limit := Time.get_ticks_msec() + 180000
	while menu.page == menu.Page.LOADING and Time.get_ticks_msec() < limit:
		await process_frame
	check(menu.page == menu.Page.WALK and menu.walk != null, "Story loaded")
	if menu.page == menu.Page.WALK:
		await capture("Play")
		check(menu.panes.used == 0 and not menu._labels.visible, "No modal in game")
		check(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "Game mouse captured")
		var pos: Vector3 = menu.walk.visitor.position
		press(KEY_ESCAPE)
		check(menu.page == menu.Page.PAUSE and not menu.walk.get_node("Hints").visible and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "Pause")
		await capture("Pause")
		check(menu.panes.used == 4 and menu._labels.visible, "Pause glass")
		await exercise_preview()
		check(menu.walk.visitor.position.is_equal_approx(pos), "Physics paused")
		press(KEY_ESCAPE)
		check(menu.page == menu.Page.WALK and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "Resume")
		press(KEY_H)
		check(not menu.walk.get_node("Hints").visible, "Game receives H")
		press(KEY_ESCAPE)
		press(KEY_ENTER)
		check(not menu.walk.get_node("Hints").visible, "Hidden hints remain hidden")
		press(KEY_ESCAPE)
		press(KEY_UP)
		press(KEY_ENTER)
		await capture("Return")
		check(menu.page == menu.Page.MAIN and menu.walk == null and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "Back to menu")
		check(not menu.is_processing(), "Return to static menu")
	print(count, " checks, ", failures," failures")
	quit(1 if failures else 0)
