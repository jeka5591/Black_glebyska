extends Control
## Artwork and scalable vector graphics, in 1920 × 1080 design coordinates.

const CREW := preload("res://art/crew.png")
const FALL := preload("res://art/fall.png")
const LABEL := preload("res://fonts/Label.ttf")
const INK := preload("res://fonts/Ink.ttf")
const BOLD := preload("res://fonts/Bold.ttf")
const TALL := preload("res://fonts/Tall.ttf")
const LATIN := preload("res://fonts/Latin.ttf")
const BLACK := Color("180f1e")
const PAPER := Color("fff8ef")
const CHERRY := Color("e60942")
const PALE := Color("ffdde6")
const BACKDROP := Color("fe375a")
const ACTIONS := ["Играть","Настройки","Управление","Выход"]
const FLAT := Transform2D.IDENTITY
var selected := 0
var pressed := -1

func panel(rect: Rect2, color: Color, radius: int = 0, border: int = 0, edge := BLACK):
	if not radius and not border:
		draw_rect(rect, color)
		return
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.set_corner_radius_all(radius)
	box.corner_detail = 18
	box.set_border_width_all(border)
	box.border_color = edge
	draw_style_box(box, rect)

func shape(points: PackedVector2Array, color: Color):
	draw_colored_polygon(points, color)
	draw_polyline(points + PackedVector2Array([points[0]]),color,1.0,true)

func line(points: PackedVector2Array, color: Color, weight: float):
	draw_polyline(points, color, weight, true)
	for pt in points:
		draw_circle(pt,weight*0.5,color,true,-1,true)

func text_at(font: Font, value: String, p: Vector2, height: int, tint: Color, alignment := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0):
	var cap := 0.591 if font == TALL else 0.7
	draw_string(font,p + Vector2(0,round(cap * height * 0.5)),value,alignment,w,height,tint)

func centered(font: Font, value: String, p: Vector2, height: int, tint: Color):
	text_at(font,value,p - Vector2(0.5 * font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,height).x,0),height,tint)

func word(font: Font, value: String, p: Vector2, height: int, color: Color, stroke := 0, edge := BLACK):
	if stroke > 0:
		draw_string_outline(font,p,value,HORIZONTAL_ALIGNMENT_LEFT,-1,height,stroke,edge)
	draw_string(font,p,value,HORIZONTAL_ALIGNMENT_LEFT,-1,height,color)

func logo():
	draw_set_transform_matrix(Transform2D(Vector2(1,-0.107),Vector2(-0.055,1),Vector2(96,169)))
	word(INK,"BLACK",Vector2(9,147),202,BLACK,14)
	word(INK,"BLACK",Vector2(0,131),202,PAPER,10)
	word(INK,"GLEBYSKA",Vector2(11,279),164,BLACK,13)
	word(INK,"GLEBYSKA",Vector2(0,262),164,Color("ffb2cd"),10)
	draw_set_transform_matrix(FLAT)

func streak(start: Vector2, height: float, color: Color):
	var tip := start + Vector2(height*0.26, -height)
	shape([start,tip+Vector2(-1.9,0),tip+Vector2(1.9,0)],color)

func characters():
	# Both cars are part of the original group illustration.
	draw_texture_rect(CREW,Rect2(554,397,1366,683),false)
	shape([Vector2(550,580),Vector2(618,580),Vector2(554,1082),Vector2(550,1082)],BACKDROP)
	# Fixed comic panel. The tilt and the limbs belong to the artwork.
	streak(Vector2(1033,236),70,Color(PAPER,0.82))
	streak(Vector2(1010,161),97,Color(PALE,0.55))
	streak(Vector2(986,280),125,Color(PALE,0.20))
	streak(Vector2(1470,203),70,Color(PAPER,0.97))
	streak(Vector2(1494,129),97,Color(PALE,0.28))
	streak(Vector2(1518,248),125,Color(PALE,0.50))
	draw_texture_rect(FALL,Rect2(996,16,511.5,341),false)

func icon(which: int, origin: Vector2, tone: Color, factor: float = 1.0):
	draw_set_transform(origin,0,Vector2.ONE*factor)
	match which:
		0:
			shape([Vector2(-10,-15),Vector2(15,0),Vector2(-10,15)],tone)
		1:
			for i in 3:
				var y := (i-1)*11.0
				var x := 6.5 if i==1 else (-8.0 if i==0 else -3.0)
				line([Vector2(-15,y),Vector2(x-4,y)],tone,3)
				line([Vector2(x+4,y),Vector2(15,y)],tone,3)
				draw_circle(Vector2(x,y),4,tone,false,3,true)
		2:
			var path := PackedVector2Array([Vector2(-9,-11),Vector2(9,-11),Vector2(14,-9),Vector2(16,-4),Vector2(18,9),Vector2(16,12),Vector2(12,12),Vector2(6,6),Vector2(-6,6),Vector2(-12,12),Vector2(-16,12),Vector2(-18,9),Vector2(-16,-4),Vector2(-14,-9),Vector2(-9,-11)])
			line(path,tone,3.2)
			line([Vector2(-12,-2),Vector2(-5,-2)],tone,2.7)
			line([Vector2(-8.5,-5.5),Vector2(-8.5,1.5)],tone,2.7)
			draw_circle(Vector2(6,0),2,tone,true,-1,true)
			draw_circle(Vector2(11,-4),2,tone,true,-1,true)
		3:
			line([Vector2(0,14),Vector2(-14,14),Vector2(-14,-14),Vector2(0,-14)],tone,3.3)
			line([Vector2(-4,0),Vector2(15,0)],tone,3.3)
			line([Vector2(8,-7),Vector2(15,0),Vector2(8,7)],tone,3.3)
	draw_set_transform_matrix(FLAT)

func arrow(p: Vector2, color: Color, side := 1.0, k := 1.0):
	line([p+Vector2(-5*side,-9)*k,p+Vector2(4*side,0)*k,p+Vector2(-5*side,9)*k],color,3.7*k)

func option_rect(i: int) -> Rect2:
	return Rect2(78,498+i*113,449,88)

func slant(r: Rect2, c: Color):
	var a := r.position
	var b := r.end
	shape([a+Vector2(19,0), Vector2(b.x,a.y), b-Vector2(19,0), Vector2(a.x,b.y)],c)

func option(i: int):
	var r := option_rect(i)
	var active := selected == i
	var down := page == Page.MAIN and pressed == i
	r.position += Vector2(11 if active else 0, 5 if down else 0)
	var base := r.position
	var center := r.get_center()
	var tint := BLACK if active else PAPER
	if not down:
		slant(Rect2(base+Vector2(6,8),r.size),BLACK)
	slant(r.grow(3),BLACK)
	slant(r,PAPER if active else Color("231525"))
	icon(i,Vector2(base.x+57,center.y),tint,1.05)
	draw_set_transform_matrix(Transform2D(Vector2.RIGHT,Vector2(-0.13,1),Vector2(base.x+104,center.y)))
	text_at(TALL,ACTIONS[i].to_upper(),Vector2.ZERO,62,tint)
	if active:
		arrow(Vector2(286,0),CHERRY,1.0,1.45)
		arrow(Vector2(302,0),CHERRY,1.0,1.45)
	draw_set_transform_matrix(FLAT)

const Video := preload("VideoSettings.gd")
var video := Video.new()
var paused_scene := false
enum Page { MAIN, OPTIONS, HELP, CONFIRM, LOADING, WALK, PAUSE, ERROR, VIDEO }
const ROWS := {
	Page.OPTIONS: ["Полный экран", "Графика", "Назад"],
	Page.VIDEO: Video.TITLES,
	Page.HELP: ["Ходьба", "Осмотр", "Действие", "Цифры на панели", "Закрыть панель", "Вернуть позицию", "Подсказки", "Пауза", "Назад"],
	Page.CONFIRM: ["Отмена", "Выйти из игры"],
	Page.PAUSE: ["Продолжить", "Графика", "В главное меню"],
	Page.ERROR: ["В главное меню"],
	Page.LOADING: [],
}
const TITLES := {
	Page.OPTIONS: "Настройки", Page.HELP: "Управление", Page.CONFIRM: "Выйти из игры?",
	Page.PAUSE: "Пауза", Page.ERROR: "Локация недоступна",
}
const KEYS := ["WASD", "Мышь", "E", "0–9 / ЛКМ", "ПКМ", "R", "H", "Esc"]
var page := Page.MAIN
var focus_row := 0
var progress := 0.0

func dialog_box() -> Rect2:
	if page == Page.VIDEO:
		return Rect2(48 if paused_scene else 566,110,788,860)
	var h: int = 170 + 83 * ROWS[page].size()
	return Rect2(555, 540 - h * 0.5, 810, h)

func dialog_row(i: int) -> Rect2:
	if page == Page.VIDEO:
		var corner := dialog_box().position
		if i >= Video.Row.RESET:
			return Rect2(corner + Vector2(36+(i-Video.Row.RESET)*365,747),Vector2(350,76))
		return Rect2(corner + Vector2(36,131+i*88),Vector2(715,76))
	return Rect2(dialog_box().position + Vector2(40, 128 + i * 83), Vector2(730, 72))

func dialog():
	var box := dialog_box()
	draw_rect(Rect2(0, 0, 1920, 1080), Color(BLACK, 0.64))
	panel(Rect2(box.position + Vector2(0, 10), box.size), BLACK, 38)
	panel(box, PAPER, 38, 4)
	text_at(BOLD, TITLES[page], box.position + Vector2(56, 71), 42, BLACK)
	for i in 3:
		slant(Rect2(box.position + Vector2(674+i*24,51),Vector2(34,40)),CHERRY)
	for i in range(ROWS[page].size()):
		var r := dialog_row(i)
		var is_key := page == Page.HELP and i < KEYS.size()
		var is_pref := page == Page.OPTIONS and i == 0
		var active := focus_row == i
		var ink := Color.WHITE if active else BLACK
		if pressed == i:
			r.position.y += 3
		var y := r.get_center().y
		if not is_key:
			panel(r, (Color("bd083b") if pressed == i else CHERRY) if active else PALE, 18)
		if is_key or is_pref:
			text_at(LABEL, ROWS[page][i], Vector2(r.position.x + 23, y), 30, ink)
			if is_pref:
				var x := r.end.x - 156
				var fullscreen := get_window().mode == Window.MODE_FULLSCREEN
				centered(LABEL, "Вкл" if fullscreen else "Выкл", Vector2(x, y), 29, ink)
				arrow(Vector2(x - 118, y), ink, -1.0)
				arrow(Vector2(x + 118, y), ink)
			else:
				var keycap := Rect2(r.end.x - 156, y - 25, 136, 50)
				panel(keycap, BLACK, 13)
				centered(LABEL if i in [1,3,4] else LATIN, KEYS[i], keycap.get_center(), 21 if i == 3 else 26, PAPER)
		else:
			centered(BOLD, ROWS[page][i], r.get_center(), 30, ink)

func loading_screen(seconds: float) -> void:
	draw_rect(Rect2(0,0,1920,1080),Color.BLACK)
	var centre := Vector2(1819, 995)
	draw_arc(centre,18,0,TAU,64,Color("3a3038"),4,true)
	var start := -PI*.5 + seconds*3.1
	draw_arc(centre,18,start,start+lerpf(1.37,5.7,progress),64,Color("ff5275"),4.0,true)
	text_at(LABEL,"Загрузка",Vector2(1510,995),32,Color("faf4f6"),HORIZONTAL_ALIGNMENT_RIGHT,261.)

func video_dialog(in_game: bool) -> void:
	var box := dialog_box()
	var p := box.position
	if not in_game:
		draw_rect(Rect2(0,0,1920,1080),Color(BLACK,.65))
	panel(Rect2(p+Vector2(0,10),box.size),BLACK,38)
	panel(box,PAPER,38,4,BLACK)
	text_at(BOLD,"Графика",p+Vector2(49,67),49,BLACK)
	for i in 3:
		slant(Rect2(p+Vector2(651+i*24,49),Vector2(32,42)),CHERRY)
	for i in Video.TITLES.size():
		var row := dialog_row(i)
		var active := focus_row == i
		var tint := Color.WHITE if active else BLACK
		if pressed == i:
			row.position.y += 3
		var center := row.get_center()
		var bg := Color("bd083b") if active and pressed == i else CHERRY
		if i >= Video.Row.RESET:
			panel(row,bg if active else PALE,19)
			centered(BOLD,Video.TITLES[i],center,27,tint)
			continue
		panel(row,bg if active else PALE,18)
		text_at(BOLD if i == 0 else LABEL,Video.TITLES[i],Vector2(row.position.x+24,center.y),30,tint)
		var anchor := Vector2(row.end.x-158,center.y)
		arrow(anchor-Vector2(118,0),tint,-1.0,1.14)
		arrow(anchor+Vector2(118,0),tint,1.0,1.14)
		centered(BOLD if i == 0 else LABEL,video.display(i),anchor,28,tint)
	var y := 697.
	draw_circle(p+Vector2(52,y),6,CHERRY,true,-1,true)
	text_at(LABEL,Video.TIPS[focus_row],p+Vector2(72,y),24,BLACK)
