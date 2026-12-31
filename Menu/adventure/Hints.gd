extends Control
## Interface in the same 1920 × 1080 reference space as the main menu.
const NORMAL := preload("res://fonts/Label.ttf")
const BOLD := preload("res://fonts/Bold.ttf")
const LATIN := preload("res://fonts/Latin.ttf")
const LENS := preload("Keycap.gdshader")
const Glass := preload("../LiquidGlass.gd")
# Shortcuts are semantic key/description pairs. Standalone messages
# (e.g. validation errors) have no key and use a single ruby lens.
const NONE := []
const MOVE := [["WASD","Ходьба"],["Мышь","Осмотр"]]
const KEYPAD := [["0–9 / ЛКМ","Ввод"],["C","Сброс"],["ПКМ","Назад"]]
const LIFT := [["0–9 / ЛКМ","Ввод"],["WASD","Отойти"],["ПКМ","Назад"]]
const WRONG_CODE := [["","Неверный код. Попробуйте ещё раз"]]
const WRONG_FLOOR := [["","Жене нужен 13-й этаж"]]
const TASKS := ["Собрать рюкзак", "Надеть школьную форму"]
const PREFIX := "Нажмите"
const AFTER := "чтобы "
const INK := Color("12121b")
const WHITE := Color("fffdfa")
const ROSE := Color("ff5476")
const ACTION_Y := 951.0
const KEY_SIZE := 102
var panes := Glass.new(6)
var _shortcuts: Array[Dictionary] = []
var _start_x := 0.
var _key: ColorRect
var _key_letter: Label
var _glass: ShaderMaterial
var _black: ColorRect
var _pressure := 0.0
var _action := ""
var _goal := ""
var _extra := ""
var _keys: Array = NONE
var _pack_list := false
var _bag := false
var _dressed := false
var _eye := false
var _highlight := Vector2(-1,-1)
var _radius := 0.0
var _warning := false
var _scope := false
var _letterbox := 0.0

func _ready() -> void:
	NORMAL.set_fallbacks([LATIN])
	BOLD.set_fallbacks([LATIN])
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	panes.show_behind_parent = true
	add_child(panes)
	_key = ColorRect.new()
	_key.name = "LiquidGlass"
	_key.size = Vector2.ONE*KEY_SIZE
	_key.pivot_offset = _key.size*.5
	_key.mouse_filter = MOUSE_FILTER_IGNORE
	_glass = ShaderMaterial.new()
	_glass.shader = LENS
	_key.material = _glass
	add_child(_key)
	_key_letter = Label.new()
	_key_letter.name = "E"
	_key_letter.text = "E"
	_key_letter.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_key_letter.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_key_letter.mouse_filter = MOUSE_FILTER_IGNORE
	_key_letter.add_theme_font_override("font", LATIN)
	_key_letter.add_theme_font_size_override("font_size", 49)
	_key_letter.add_theme_color_override("font_color", WHITE)
	_key_letter.add_theme_color_override("font_outline_color", Color(INK,.66))
	_key_letter.add_theme_constant_override("outline_size", 5)
	_key_letter.add_theme_constant_override("shadow_offset_y", 2)
	_key_letter.add_theme_color_override("font_shadow_color", Color(INK,.83))
	_key.add_child(_key_letter)
	_key_letter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_key.hide()
	_black = ColorRect.new()
	_black.name = "Cut"
	_black.mouse_filter = MOUSE_FILTER_IGNORE
	_black.color = Color.BLACK
	get_node("../../Transitions").add_child(_black)
	_black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func blackout(amount: float) -> void:
	_black.color.a = clampf(amount,0,1)
	_black.visible = amount > .001

func letterbox(amount: float) -> void:
	if not is_equal_approx(_letterbox, amount):
		_letterbox = amount
		queue_redraw()

func press() -> void:
	_pressure = 1.0

func _process(delta: float) -> void:
	if _pressure > 0.0:
		_pressure = maxf(0.0,_pressure-delta*5.7)
		_glass.set_shader_parameter("pressure", _pressure)
		_key.scale = Vector2.ONE*(1.0-.087*_pressure)

func update_text(action: String, goal: String, extra: String, keys: Array, packing: bool,
		bag: bool, dressed: bool, aiming: bool, warning: bool, scope: bool) -> void:
	if action == _action and goal == _goal and extra == _extra and keys == _keys \
			and packing == _pack_list and bag == _bag and dressed == _dressed \
			and aiming == _eye and warning == _warning and scope == _scope:
		return
	_action = action
	_goal = goal
	_extra = extra
	_keys = keys
	_pack_list = packing
	_bag = bag
	_dressed = dressed
	_eye = aiming
	_warning = warning
	_scope = scope
	_key.visible = not action.is_empty()
	_layout()
	queue_redraw()

func point_at(center: Vector2, radius: float) -> void:
	if center.is_equal_approx(_highlight) and is_equal_approx(radius,_radius):
		return
	_highlight = center
	_radius = radius
	queue_redraw()

func _layout() -> void:
	panes.reset()
	_shortcuts.clear()
	if _pack_list:
		var longest := maxf(_width(NORMAL,TASKS[0],29),_width(NORMAL,TASKS[1],29))
		panes.place(Rect2(54,48,107.+longest,143),39.)
	elif _goal != "":
		var width := maxf(_width(BOLD,_goal,30),_width(NORMAL,_extra,25)) + 95.
		var height := 87. if _extra == "" else 131.
		panes.place(Rect2(54,49,width,height),minf(height*.5,42.))
	if not _keys.is_empty():
		_layout_keys()
	if _action != "":
		var first := _width(BOLD,PREFIX,37)
		var total := first + 124. + _width(BOLD,AFTER+_action,37)
		_start_x = roundf(960.-total*.5)
		panes.place(Rect2(_start_x-48.,ACTION_Y-58.,total+96.,116.),58.)
		_key.position = Vector2(_start_x+first+62.,ACTION_Y)-Vector2.ONE*KEY_SIZE*.5

func _layout_keys() -> void:
	var y := 1002. if not _scope else 951.
	var width := 0.
	for item in _keys:
		var cap := maxf(52.,_width(BOLD,item[0],23)+31.) if item[0] != "" else 0.
		var span := cap+_width(NORMAL,item[1],27)+(16. if cap>0. else 0.)
		_shortcuts.append({"key":item[0],"meaning":item[1],"width":span,"cap":cap})
		width += span
	width += 42.*(_keys.size()-1)
	var x := 960.-width*.5
	var pad := 36. if _warning else 23.
	panes.place(Rect2(x-pad,y-42.,width+2.*pad,84.),42.,Glass.Kind.WARNING if _warning else Glass.Kind.HINT)
	for item in _shortcuts:
		if item.cap > 0.:
			var r := Rect2(x,y-25.,item.cap,50.)
			panes.place(r,21.,Glass.Kind.KEY)
			item.cap_position = Vector2(r.get_center().x-_width(BOLD,item.key,23)*.5,y)
		item.text_position = Vector2(x+item.cap+(16. if item.cap > 0. else 0.),y)
		x += item.width+42.

func _write(font: Font, value: String, pos: Vector2, h: int, color: Color, stroke := 0) -> void:
	var line := pos + Vector2(0, roundf(.36*h))
	if stroke > 0:
		draw_string_outline(font, line, value, HORIZONTAL_ALIGNMENT_LEFT, -1, h, stroke, Color(INK,.86))
	draw_string(font, line, value, HORIZONTAL_ALIGNMENT_LEFT, -1, h, color)

func _width(font: Font, value: String, h: int) -> float:
	return font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,h).x

func _check(y: float, title: String, done: bool) -> void:
	var p := Vector2(96,y)
	draw_circle(p, 11., ROSE if done else Color(WHITE,.88), done, -1.0 if done else 2.1, true)
	if done:
		draw_polyline([p+Vector2(-5,0),p+Vector2(-1,4),p+Vector2(6,-4)],Color.WHITE,2.7,true)
	_write(NORMAL,title,p+Vector2(29,0),29,Color(WHITE,.79) if done else WHITE,3)

func _draw() -> void:
	if _letterbox > 0.0:
		var h := _letterbox * 97.
		draw_rect(Rect2(0,0,1920,h),Color.BLACK)
		draw_rect(Rect2(0,1080-h,1920,h),Color.BLACK)
	if _eye:
		draw_circle(Vector2(960,540),4.4,Color(0,0,0,.52),true,-1,true)
		draw_circle(Vector2(960,540),2.65,WHITE,true,-1,true)
	if _pack_list:
		_check(94.0,TASKS[0],_bag)
		_check(144.0,TASKS[1],_dressed)
	elif _goal != "":
		draw_circle(Vector2(90,92),7.5,Color("ff7595"),true,-1,true)
		_write(BOLD,_goal,Vector2(113,92),30,WHITE,3)
		if _extra != "":
			_write(NORMAL,_extra,Vector2(113,137),25,Color("ffe5ee"),3)
	for item in _shortcuts:
		if item.cap>0.:
			_write(BOLD,item.key,item.cap_position,23,Color("ffecf2"),2)
		_write(NORMAL,item.meaning,item.text_position,27,WHITE,3)
	if _radius > 0.0:
		draw_arc(_highlight,_radius,0,TAU,56,Color(0,0,0,.67),5.0,true)
		draw_arc(_highlight,_radius,0,TAU,56,WHITE,2.65,true)
	if _action.is_empty():
		return
	_write(BOLD,PREFIX,Vector2(_start_x,ACTION_Y),37,WHITE,4)
	_write(BOLD,AFTER+_action,Vector2(_key.position.x+KEY_SIZE*.5+62.,ACTION_Y),37,WHITE,4)
