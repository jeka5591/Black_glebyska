extends Control
## Interface in the same 1920 × 1080 reference space as the main menu.
const NORMAL := preload("res://fonts/Label.ttf")
const BOLD := preload("res://fonts/Bold.ttf")
const LATIN := preload("res://fonts/Latin.ttf")
const LENS := preload("Keycap.gdshader")
const INK := Color("12121b")
const WHITE := Color("fffdfa")
const ROSE := Color("ff5476")
const ACTION_Y := 951.0
const KEY_SIZE := 102
var _key: ColorRect
var _key_letter: Label
var _glass: ShaderMaterial
var _black: ColorRect
var _pressure := 0.0
var _action := ""
var _goal := ""
var _extra := ""
var _keys := ""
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

func update_text(action: String, goal: String, extra: String, keys: String, packing: bool,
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
	queue_redraw()

func point_at(center: Vector2, radius: float) -> void:
	if center.is_equal_approx(_highlight) and is_equal_approx(radius,_radius):
		return
	_highlight = center
	_radius = radius
	queue_redraw()

func _panel(r: Rect2, tone: Color, radius: int) -> void:
	var box := StyleBoxFlat.new()
	box.bg_color = tone
	box.set_corner_radius_all(radius)
	box.corner_detail = 14
	box.set_border_width_all(1)
	box.border_color = Color(1,1,1,.14)
	draw_style_box(box, r)

func _write(font: Font, value: String, pos: Vector2, h: int, color: Color, stroke := 0) -> void:
	var line := pos + Vector2(0, roundf(.36*h))
	if stroke > 0:
		draw_string_outline(font, line, value, HORIZONTAL_ALIGNMENT_LEFT, -1, h, stroke, Color(INK,.86))
	draw_string(font, line, value, HORIZONTAL_ALIGNMENT_LEFT, -1, h, color)

func _width(font: Font, value: String, h: int) -> float:
	return font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,h).x

func _check(y: float, title: String, done: bool) -> void:
	var p := Vector2(91,y)
	draw_circle(p, 11., ROSE if done else Color(WHITE,.88), done, -1.0 if done else 2.1, true)
	if done:
		draw_polyline([p+Vector2(-5,0),p+Vector2(-1,4),p+Vector2(6,-4)],Color.WHITE,2.7,true)
	_write(NORMAL,title,p+Vector2(29,0),29,Color(WHITE,.65) if done else WHITE)

func _draw() -> void:
	if _letterbox > 0.0:
		var h := _letterbox * 97.
		draw_rect(Rect2(0,0,1920,h),Color.BLACK)
		draw_rect(Rect2(0,1080-h,1920,h),Color.BLACK)
	if _eye:
		draw_circle(Vector2(960,540),4.4,Color(0,0,0,.52),true,-1,true)
		draw_circle(Vector2(960,540),2.65,WHITE,true,-1,true)
	if _pack_list:
		_panel(Rect2(54,52,495,133),Color(INK,.79),22)
		_check(94.0,"Собрать рюкзак",_bag)
		_check(143.0,"Надеть школьную форму",_dressed)
	elif _goal != "":
		var width := maxf(_width(BOLD,_goal,30),_width(NORMAL,_extra,25)) + 79
		var height := 81 if _extra == "" else 122
		_panel(Rect2(54,52,width,height),Color(INK,.79),21)
		draw_circle(Vector2(84,92),6.5,ROSE,true,-1,true)
		_write(BOLD,_goal,Vector2(107,92),30,WHITE)
		if _extra != "":
			_write(NORMAL,_extra,Vector2(107,139),25,Color("eae5ef"))
	if _keys != "":
		var width := _width(NORMAL,_keys,27)
		var y := 1007. if not _scope else 949.
		_panel(Rect2(960.-width/2.-28,y-32,width+56,65),Color(INK,.84),21)
		_write(NORMAL,_keys,Vector2(960.-width/2.,y),27,Color("ff8a9b") if _warning else WHITE)
	if _radius > 0.0:
		draw_arc(_highlight,_radius,0,TAU,56,Color(0,0,0,.67),5.0,true)
		draw_arc(_highlight,_radius,0,TAU,56,WHITE,2.65,true)
	if _action.is_empty():
		return
	# Keep the area behind the lens free of any opaque UI so the underlying
	# room and the panel markings visibly bend along its glass edge.
	var prefix := "Нажмите"
	var suffix := "чтобы " + _action
	var a := _width(BOLD,prefix,37)
	var b := _width(BOLD,suffix,37)
	var x := roundf(960.0-(a+116+b)*.5)
	var key_x := x+a+58.
	var y := ACTION_Y
	_key.position = Vector2(key_x,y)-Vector2.ONE*KEY_SIZE*.5
	for i in 2:
		var pos := Vector2(x if i == 0 else key_x+58.,y)
		var msg := prefix if i == 0 else suffix
		_write(BOLD,msg,pos+Vector2(0,3),37,Color(INK,.84),9)
		_write(BOLD,msg,pos,37,WHITE,6)
