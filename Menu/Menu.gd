extends "res://Graphics.gd"
## Main menu and local walkthrough. All hit boxes use the same canvas units as the art.

const LOCATION := "res://location/Walk.tscn"
const PREFS := "user://menu.cfg"
const STYLE_KEY := 10
const BUTTON_KEY := 13
var walk: Node3D
var hints_visible := true
var pointer_choice := -1
var pointer_direction := 1
var use_prefs := true

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	BOLD.set_fallbacks([LATIN])
	use_prefs = not "--demo-test" in OS.get_cmdline_user_args()
	if use_prefs:
		var config := ConfigFile.new()
		if config.load(PREFS) == OK:
			look = clampi(int(config.get_value("menu", "theme", COMIC)), 0, STYLES.size() - 1)
			design = clampi(int(config.get_value("menu", "buttons", look)), 0, STYLES.size() - 1)
			animation_on = bool(config.get_value("menu", "flight", true))
			if config.get_value("menu", "fullscreen", false):
				get_window().mode = Window.MODE_FULLSCREEN
	get_window().focus_exited.connect(_focus_lost)

func _save() -> void:
	if not use_prefs:
		return
	var cfg := ConfigFile.new()
	cfg.set_value("menu", "theme", look)
	cfg.set_value("menu", "buttons", design)
	cfg.set_value("menu", "flight", animation_on)
	cfg.set_value("menu", "fullscreen", get_window().mode == Window.MODE_FULLSCREEN)
	if cfg.save(PREFS) != OK:
		push_warning("Не удалось сохранить настройки меню.")

func _draw() -> void:
	if gallery:
		button_sheet()
		return
	if page == Page.WALK:
		return
	if page != Page.PAUSE:
		draw_rect(Rect2(0, 0, 1920, 1080), BACKDROPS[look])
		characters()
		logo()
		for i in ACTIONS.size():
			option(option_rect(i), i, highlight[i], design, page == Page.MAIN and pressed == i)
		selectors()
	if page != Page.MAIN:
		dialog()

func _process(delta: float) -> void:
	if page == Page.LOADING:
		_poll_location()
		return
	if page != Page.MAIN:
		return
	if animation_on:
		anim_time += delta
		queue_redraw()
	for i in highlight.size():
		var target := 1.0 if i == selected else 0.0
		if highlight[i] != target:
			highlight[i] = move_toward(highlight[i], target, 8.5 * delta)
			queue_redraw()

func _show_page(next: Page) -> void:
	page = next
	pressed = -1
	pointer_choice = -1
	focus_row = KEYS.size() if page == Page.HELP else 0
	mouse_filter = Control.MOUSE_FILTER_IGNORE if page == Page.WALK else Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_ARROW
	queue_redraw()

func _focus_lost() -> void:
	pressed = -1
	pointer_choice = -1
	if page == Page.WALK:
		_pause()
	queue_redraw()

func _focus(index: int) -> void:
	if page == Page.MAIN:
		selected = index
	else:
		focus_row = index
	queue_redraw()

func _change(index: int, step: int = 1) -> void:
	match index:
		0:
			look = posmod(look + step, STYLES.size())
			design = look
		1:
			design = posmod(design + step, STYLES.size())
		2:
			animation_on = not animation_on
			anim_time = 0.0
		3:
			var win := get_window()
			win.mode = Window.MODE_WINDOWED if win.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
	_save()
	queue_redraw()

func _activate(index: int, step: int = 1) -> void:
	match page:
		Page.MAIN:
			if index >= STYLE_KEY and index < BUTTON_KEY:
				_change(0, index - STYLE_KEY - look)
			elif index == BUTTON_KEY:
				_change(1)
			elif index == 0:
				_load_location()
			else:
				_show_page([Page.MAIN, Page.OPTIONS, Page.HELP, Page.CONFIRM][index])
		Page.OPTIONS:
			if index < 4:
				_change(index, step)
			else:
				_show_page(Page.MAIN)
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
			else:
				walk.queue_free()
				walk = null
				_show_page(Page.MAIN)

func _hit(p: Vector2) -> int:
	if page == Page.MAIN:
		for i in ACTIONS.size():
			if option_rect(i).expand(option_rect(i).end + Vector2(11, 6)).has_point(p):
				return i
		for i in 3:
			if Rect2(74 + 49*i, 944, 49, 60).has_point(p):
				return STYLE_KEY + i
		if Rect2(221, 944, 106, 60).has_point(p):
			return STYLE_KEY + (look + 1) % 3
		if Rect2(342, 944, 180, 60).has_point(p):
			return BUTTON_KEY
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
	if index >= 0 and index < STYLE_KEY:
		_focus(index)
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			pressed = index
			pointer_choice = index
			pointer_direction = 1
			if page == Page.OPTIONS and index >= 0 and index < 4:
				var x := dialog_row(index).end.x - event.position.x
				if x >= 156 and x <= 318:
					pointer_direction = -1
		else:
			var trigger := index >= 0 and pointer_choice == index
			pressed = -1
			pointer_choice = -1
			if trigger:
				_activate(index, pointer_direction)
		queue_redraw()

func _input(event: InputEvent) -> void:
	if page == Page.WALK:
		if event.is_action_pressed("ui_cancel"):
			get_viewport().set_input_as_handled()
			_pause()
		return
	if page == Page.LOADING or gallery:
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
	elif page == Page.OPTIONS and focus_row < 4 and (event.is_action_pressed("ui_left") or event.is_action_pressed("ui_right")):
		_change(focus_row, 1 if event.is_action_pressed("ui_right") else -1)
	elif page == Page.MAIN and event is InputEventKey and event.pressed:
		if event.keycode >= KEY_1 and event.keycode <= KEY_3:
			_activate(STYLE_KEY + event.keycode - KEY_1)
		elif event.physical_keycode == KEY_B or event.keycode == KEY_B:
			_activate(BUTTON_KEY)
		else:
			return
	else:
		return
	get_viewport().set_input_as_handled()

func _load_location() -> void:
	progress = 0
	if not ResourceLoader.exists(LOCATION) or ResourceLoader.load_threaded_request(LOCATION, "PackedScene") != OK:
		_show_page(Page.ERROR)
		return
	_show_page(Page.LOADING)

func _poll_location() -> void:
	var values: Array = []
	var state := ResourceLoader.load_threaded_get_status(LOCATION, values)
	if not values.is_empty():
		progress = clampf(values[0], 0, 1)
		queue_redraw()
	if state == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		return
	if state != ResourceLoader.THREAD_LOAD_LOADED:
		_show_page(Page.ERROR)
		return
	var scene := ResourceLoader.load_threaded_get(LOCATION) as PackedScene
	if scene == null:
		_show_page(Page.ERROR)
		return
	walk = scene.instantiate()
	add_child(walk)
	_show_page(Page.WALK)

func _pause() -> void:
	walk.capture(false)
	hints_visible = walk.get_node("Hints").visible
	walk.get_node("Hints").visible = false
	walk.process_mode = Node.PROCESS_MODE_DISABLED
	_show_page(Page.PAUSE)

func _resume() -> void:
	walk.process_mode = Node.PROCESS_MODE_INHERIT
	walk.get_node("Hints").visible = hints_visible
	walk.capture(true)
	_show_page(Page.WALK)
