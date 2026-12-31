extends "res://Graphics.gd"
## Main menu and story launcher. All hit boxes use the same canvas units as the art.

# Resolve the lightweight scripts and their audio/shader constants on the
# main thread. The four heavy models load in the background on Play.
const Story := preload("res://adventure/Story.gd")
const LOCATION := "res://adventure/Story.tscn"
const PREFS := "user://menu.cfg"
var walk: Story
var hints_visible := true
var pointer_choice := -1
var use_prefs := true
var _loading_time := 0.0

func _ready() -> void:
	set_process(false)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	BOLD.set_fallbacks([LATIN])
	LABEL.set_fallbacks([LATIN])
	use_prefs = not "--demo-test" in OS.get_cmdline_user_args()
	if use_prefs:
		var config := ConfigFile.new()
		if config.load(PREFS) == OK:
			video.read(config)
			if config.get_value("menu","fullscreen",false):
				get_window().mode = Window.MODE_FULLSCREEN
	mount_dialog()
	get_window().focus_exited.connect(_focus_lost)

func _save() -> void:
	if not use_prefs:
		return
	var cfg := ConfigFile.new()
	video.store(cfg)
	cfg.set_value("menu", "fullscreen", get_window().mode == Window.MODE_FULLSCREEN)
	if cfg.save(PREFS) != OK:
		push_warning("Не удалось сохранить настройки меню.")

func _draw() -> void:
	if page == Page.WALK:
		return
	if page == Page.LOADING:
		loading_screen(_loading_time)
		return
	if page != Page.PAUSE and not (page == Page.VIDEO and walk != null):
		draw_rect(Rect2(0, 0, 1920, 1080), BACKDROP)
		characters()
		logo()
		for i in ACTIONS.size():
			option(i)
	if page != Page.MAIN and not (page == Page.VIDEO and walk != null):
		draw_rect(Rect2(0,0,1920,1080),Color(BLACK,.32 if walk != null else .43))

func _show_page(next: Page) -> void:
	page = next
	set_process(page == Page.LOADING)
	pressed = -1
	pointer_choice = -1
	focus_row = KEYS.size() if page == Page.HELP else 0
	mouse_filter = Control.MOUSE_FILTER_IGNORE if page == Page.WALK else Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_ARROW
	refresh_ui()

func _focus_lost() -> void:
	pressed = -1
	pointer_choice = -1
	if page == Page.WALK:
		_pause()
	refresh_ui()

func _focus(index: int) -> void:
	if page == Page.MAIN:
		selected = index
	else:
		focus_row = index
	refresh_ui()

func _toggle_fullscreen() -> void:
	var win := get_window()
	win.mode = Window.MODE_WINDOWED if win.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
	_save()
	refresh_ui()

func _video_back() -> void:
	_show_page(Page.PAUSE if walk != null else Page.OPTIONS)
	_focus(1)

func _adjust_video(row: int, step: int) -> void:
	if row == Video.Row.BACK:
		_video_back()
		return
	video.adjust(row,step)
	if walk != null:
		walk.apply_video()
	_save()
	refresh_ui()

func _activate(index: int, direction := 1) -> void:
	match page:
		Page.MAIN:
			if index == 0:
				_load_location()
			else:
				_show_page([Page.MAIN, Page.OPTIONS, Page.HELP, Page.CONFIRM][index])
		Page.OPTIONS:
			if index == 0:
				_toggle_fullscreen()
			elif index == 1:
				_show_page(Page.VIDEO)
			else:
				_show_page(Page.MAIN)
		Page.VIDEO:
			_adjust_video(index,direction)
		Page.HELP, Page.ERROR:
			_show_page(Page.MAIN)
		Page.CONFIRM:
			if index == 0:
				_show_page(Page.MAIN)
			else:
				get_tree().quit()
		Page.PAUSE:
			if index == 0:
				_resume()
			elif index == 1:
				_show_page(Page.VIDEO)
			else:
				walk.sound.stop_all()
				walk.queue_free()
				walk = null
				paused_scene = false
				_show_page(Page.MAIN)

func _hit(p: Vector2) -> int:
	if page == Page.MAIN:
		for i in ACTIONS.size():
			if option_rect(i).expand(option_rect(i).end + Vector2(11, 6)).has_point(p):
				return i
	elif page != Page.WALK:
		for i in range(ROWS[page].size()):
			if page == Page.HELP and i < KEYS.size():
				continue
			if dialog_row(i).has_point(p):
				return i
	return -1

func _pointer(event: InputEventMouse) -> void:
	var index := _hit(event.position)
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if index >= 0 else Control.CURSOR_ARROW
	if index >= 0 and index != (selected if page == Page.MAIN else focus_row):
		_focus(index)
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			pressed = index
			pointer_choice = index
		else:
			var trigger := index >= 0 and pointer_choice == index
			pressed = -1
			pointer_choice = -1
			if trigger:
				var backwards := page == Page.VIDEO and event.position.x < dialog_row(index).end.x - 212.0 and event.position.x > dialog_row(index).end.x - 312.0
				_activate(index,-1 if backwards else 1)
		refresh_ui()

func _input(event: InputEvent) -> void:
	if page == Page.WALK:
		if event.is_action_pressed("ui_cancel"):
			get_viewport().set_input_as_handled()
			_pause()
		return
	if page == Page.LOADING:
		return
	if event is InputEventMouse:
		_pointer(event)
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.echo:
		return
	if event.is_action_pressed("ui_cancel"):
		if page == Page.PAUSE:
			_resume()
		elif page == Page.VIDEO:
			_video_back()
		else:
			_show_page(Page.CONFIRM if page == Page.MAIN else Page.MAIN)
	elif event.is_action_pressed("ui_accept"):
		_activate(selected if page == Page.MAIN else focus_row)
	elif event.is_action_pressed("ui_up") or event.is_action_pressed("ui_down"):
		var step := 1 if event.is_action_pressed("ui_down") else -1
		if page == Page.MAIN:
			_focus(posmod(selected + step, ACTIONS.size()))
		elif page != Page.HELP:
			_focus(posmod(focus_row + step, ROWS[page].size()))
	elif page == Page.VIDEO and (event.is_action_pressed("ui_left") or event.is_action_pressed("ui_right")):
		var step := 1 if event.is_action_pressed("ui_right") else -1
		if focus_row >= Video.Row.RESET:
			_focus(Video.Row.RESET if focus_row == Video.Row.BACK else Video.Row.BACK)
		else:
			_adjust_video(focus_row,step)
	elif page == Page.OPTIONS and focus_row == 0 and (event.is_action_pressed("ui_left") or event.is_action_pressed("ui_right")):
		_toggle_fullscreen()
	else:
		return
	get_viewport().set_input_as_handled()

func _load_location() -> void:
	_loading_time = 0.0
	progress = 0
	if not ResourceLoader.exists(LOCATION) or ResourceLoader.load_threaded_request(LOCATION, "PackedScene") != OK:
		_show_page(Page.ERROR)
		return
	_show_page(Page.LOADING)

# Only poll while loading. The menu redraws in response to input.
func _process(delta: float) -> void:
	_loading_time += delta
	queue_redraw()
	var values: Array = []
	var state := ResourceLoader.load_threaded_get_status(LOCATION, values)
	if not values.is_empty():
		progress = maxf(progress, clampf(values[0], 0, 1))
	if state == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		return
	if state != ResourceLoader.THREAD_LOAD_LOADED:
		_show_page(Page.ERROR)
		return
	if _loading_time < .78:
		return
	var scene := ResourceLoader.load_threaded_get(LOCATION) as PackedScene
	if scene == null:
		_show_page(Page.ERROR)
		return
	walk = scene.instantiate()
	walk.video = video
	add_child(walk)
	_show_page(Page.WALK)

func _pause() -> void:
	paused_scene = true
	walk.capture(false)
	hints_visible = walk.get_node("Hints").visible
	walk.get_node("Hints").visible = false
	walk.process_mode = Node.PROCESS_MODE_DISABLED
	_show_page(Page.PAUSE)

func _resume() -> void:
	paused_scene = false
	walk.process_mode = Node.PROCESS_MODE_INHERIT
	walk.get_node("Hints").visible = hints_visible
	walk.capture(true)
	_show_page(Page.WALK)
