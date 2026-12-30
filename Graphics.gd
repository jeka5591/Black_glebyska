extends Control
## Artwork and scalable vector graphics, in 1920 × 1080 design coordinates.

const CREW := [preload("res://art/crew0.png"), preload("res://art/crew1.png"), preload("res://art/crew2.png")]
const FLIGHT := preload("res://art/flight.png")
const LABEL := preload("res://fonts/Label.ttf")
const BLOCK := preload("res://fonts/Block.ttf")
const INK := preload("res://fonts/Ink.ttf")
const JELLY := preload("res://fonts/Jelly.ttf")
const BOLD := preload("res://fonts/Bold.ttf")
const SOFT := preload("res://fonts/Soft.ttf")
const TALL := preload("res://fonts/Tall.ttf")
const LATIN := preload("res://fonts/Latin.ttf")
const BLACK := Color("180f1e")
const PAPER := Color("fff8ef")
const CHERRY := Color("e60942")
const PALE := Color("ffdde6")
const BACKDROPS := [Color("ffacc2"), Color("fe375a"), Color("ffc5dd")]
const ACTIONS := ["Играть","Настройки","Управление","Выход"]
const FLAT := Transform2D.IDENTITY
const STYLES := ["Спорт", "Комикс", "Карамель"]
const COMIC := 1
var look := COMIC
var design := COMIC
var anim_time := 0.0
var animation_on := true
var selected := 0
var pressed := -1
var highlight := [1.0,0.0,0.0,0.0]
var gallery := false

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

func checker(p: Vector2, n: int, rows: int, k: float, color: Color):
	for j in rows:
		for i in n:
			if (j+i)%2 == 0:
				draw_rect(Rect2(p.x+i*k,p.y+j*k,k+0.25,k+0.25),color)

func logo():
	# The wordmarks are live text. The car chequers share the angle of the lettering.
	match look:
		0:
			draw_set_transform_matrix(Transform2D(Vector2(1,-0.05),Vector2(-0.15,1),Vector2(103,112)))
			word(BLOCK,"BLACK",Vector2(0,138),164,BLACK)
			checker(Vector2(398,45),5,4,23,CHERRY)
			word(BLOCK,"GLEBYSKA",Vector2(1,269),136,CHERRY)
		1:
			draw_set_transform_matrix(Transform2D(Vector2(1,-0.107),Vector2(-0.055,1),Vector2(96,133)))
			word(INK,"BLACK",Vector2(9,147),202,BLACK,14)
			word(INK,"BLACK",Vector2(0,131),202,PAPER,10)
			word(INK,"GLEBYSKA",Vector2(11,279),164,BLACK,13)
			word(INK,"GLEBYSKA",Vector2(0,262),164,Color("ffb2cd"),10)
		2:
			draw_set_transform(Vector2(81,126),-0.053)
			var red := Color("a70b46")
			word(JELLY,"BLACK",Vector2(54,128),156,red,16,red)
			word(JELLY,"GLEBYSKA",Vector2(0,224),122,red,16,red)
			word(JELLY,"BLACK",Vector2(54,115),156,BLACK,11,PAPER)
			word(JELLY,"GLEBYSKA",Vector2(0,211),122,Color("f20a56"),11,PAPER)
	draw_set_transform_matrix(FLAT)

func characters():
	var bg: Color = BACKDROPS[look]
	var left := [560.0,554.0,584.0][look] as float
	var w := 1920.0-left
	var h := w/2.0
	var group := Rect2(left,1080-h,w,h)
	draw_texture_rect(CREW[look],group,false)
	# Cut the taxi edge at the same angle as the controls.
	shape([Vector2(left-4,580),Vector2(left+64,580),Vector2(left,1082),Vector2(left-4,1082)],bg)
	var rows := [Rect2(0,0,1024,528), Rect2(0,529,1024,503), Rect2(0,1032,1024,504)]
	var src: Rect2 = rows[look]
	var fly_h := 350.0
	var fly_w := fly_h * src.size.x/src.size.y
	var at := Vector2(left+w*0.50, (1080-h)*0.493)
	if animation_on:
		at += Vector2(45.0*sin(anim_time*0.83),11.0*sin(anim_time*1.92))
	var dst := Rect2(at-Vector2(fly_w,fly_h)*0.5,Vector2(fly_w,fly_h))
	draw_texture_rect_region(FLIGHT,dst,src)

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
	return Rect2(78,452+i*111,449,88)

func slant(r: Rect2, c: Color):
	var a := r.position
	var b := r.end
	shape([a+Vector2(19,0), Vector2(b.x,a.y), b-Vector2(19,0), Vector2(a.x,b.y)],c)

func option(r: Rect2, i: int, t: float, variant: int, down: bool):
	r.position += Vector2(11*t, 5 if down else 0)
	var base := r.position
	var center := r.get_center()
	var p := Vector2(base.x+52,center.y)
	var tint: Color
	match variant:
		0:
			# Sport — a sharply separated icon field, minimal unselected rows.
			var fill := Color("fff0f4").lerp(Color("d6063b"),t)
			tint = BLACK.lerp(Color.WHITE,t)
			panel(r,fill,16)
			draw_line(Vector2(base.x+99,base.y+23),Vector2(base.x+99,base.y+65),Color(tint,0.25),2,true)
			icon(i,p,tint)
			text_at(BOLD,ACTIONS[i].to_upper(),Vector2(base.x+126,center.y),32,tint)
			if t>0.02: arrow(Vector2(r.end.x-34,center.y),Color(tint,t))
		1:
			# Comic — staggered ink print and contrasting racing chequers.
			var fill := Color("231525").lerp(PAPER,t)
			tint = PAPER.lerp(BLACK,t)
			if not down: slant(Rect2(base+Vector2(6,8),r.size),BLACK)
			slant(r.grow(3),BLACK)
			slant(r,fill)
			icon(i,p+Vector2(5,0),tint,1.05)
			draw_set_transform_matrix(Transform2D(Vector2.RIGHT,Vector2(-0.13,1),Vector2(base.x+104,center.y)))
			text_at(TALL,ACTIONS[i].to_upper(),Vector2.ZERO,62,tint)
			if t>0.02: checker(Vector2(276,-22),4,4,11,Color(CHERRY,t))
			draw_set_transform_matrix(FLAT)
		2:
			# Candy — raised, rounded keys with highlights and recessed round icons.
			var rim := Color("b82b60").lerp(Color("a20b3b"),t)
			var fill := Color("fff3f4").lerp(Color("f20b53"),t)
			tint = Color("5b1238").lerp(Color.WHITE,t)
			if not down: panel(Rect2(base+Vector2(0,7),r.size),rim,44)
			panel(r,rim,44)
			panel(r.grow(-3),fill,42,3,fill.lightened(0.36))
			draw_circle(p,30,Color("ffc7db").lerp(Color("bf003b"),t),true,-1,true)
			icon(i,p,tint,0.9)
			text_at(SOFT,ACTIONS[i],Vector2(base.x+104,center.y-1),38,tint)
			line([base+Vector2(52,10),base+Vector2(102,10)],Color(Color.WHITE,0.72),4)
			draw_circle(base+Vector2(114,10),2.6,Color.WHITE,true,-1,true)
			if t>0.02: arrow(Vector2(r.end.x-39,center.y),Color(tint,t))

func selectors():
	var f := Color("54122e") if look!=1 else BLACK
	for i in 3:
		var r := Rect2(78+49*i,955,41,38)
		panel(r,f if i==look else Color(f,0.035),9,2,f)
		centered(LATIN,str(i+1),r.get_center(),22,PAPER if i==look else f)
	text_at(LABEL,"Стиль",Vector2(231,973),22,f)
	panel(Rect2(352,955,41,38), Color(f,0.035),9,2,f)
	centered(LATIN,"B",Vector2(372,974),22,f)
	text_at(LABEL,"Кнопки",Vector2(406,973),22,f)

func button_sheet():
	draw_rect(Rect2(0,0,1920,1080),Color("ffbed3"))
	for j in 3:
		var x := 106+j*618
		var title: String = STYLES[j]
		text_at(LATIN,"0"+str(j+1),Vector2(x,222),34,CHERRY)
		text_at(BOLD,title,Vector2(x+80,221),50,BLACK)
		for i in 4:
			option(Rect2(x,328+122*i,449,88),i,1.0 if i==0 else 0.0,j,false)

enum Page { MAIN, OPTIONS, HELP, CONFIRM, LOADING, WALK, PAUSE, ERROR }
const ROWS := {
	Page.OPTIONS: ["Стиль меню", "Кнопки", "Полёт Глеба", "Полный экран", "Назад"],
	Page.HELP: ["Ходьба", "Осмотр", "Открыть дверь", "Вернуться к крыльцу", "Подсказки", "Пауза", "Назад"],
	Page.CONFIRM: ["Отмена", "Выйти из игры"],
	Page.PAUSE: ["Продолжить", "В главное меню"],
	Page.ERROR: ["В главное меню"],
	Page.LOADING: [],
}
const TITLES := {
	Page.OPTIONS: "Настройки", Page.HELP: "Управление", Page.CONFIRM: "Выйти из игры?",
	Page.PAUSE: "Пауза", Page.ERROR: "Локация недоступна", Page.LOADING: "Загружаем подъезд",
}
const KEYS := ["WASD", "Мышь", "E", "R", "H", "Esc"]
var page := Page.MAIN
var focus_row := 0
var progress := 0.0

func dialog_box() -> Rect2:
	var h: int = 170 + 83 * ROWS[page].size()
	if page == Page.LOADING:
		h += 44
	return Rect2(555, 540 - h * 0.5, 810, h)

func dialog_row(i: int) -> Rect2:
	return Rect2(dialog_box().position + Vector2(40, 128 + i * 83), Vector2(730, 72))

func preference(i: int) -> String:
	match i:
		0: return STYLES[look]
		1: return STYLES[design]
		2: return "Вкл" if animation_on else "Выкл"
		_: return "Вкл" if get_window().mode == Window.MODE_FULLSCREEN else "Выкл"

func dialog():
	var box := dialog_box()
	draw_rect(Rect2(0, 0, 1920, 1080), Color(BLACK, 0.64))
	panel(Rect2(box.position + Vector2(0, 10), box.size), BLACK, 38)
	panel(box, PAPER, 38, 4)
	text_at(BOLD, TITLES[page], box.position + Vector2(56, 71), 42, BLACK)
	checker(box.position + Vector2(680, 49), 5, 3, 15, CHERRY)
	if page == Page.LOADING:
		var bar := Rect2(box.position + Vector2(56, 130), Vector2(698, 23))
		panel(bar, PALE, 12)
		bar.size.x = maxf(23, bar.size.x * progress)
		panel(bar, CHERRY, 12)
		return
	for i in range(ROWS[page].size()):
		var r := dialog_row(i)
		var is_key := page == Page.HELP and i < KEYS.size()
		var is_pref := page == Page.OPTIONS and i < 4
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
				centered(LABEL, preference(i), Vector2(x, y), 29, ink)
				arrow(Vector2(x - 118, y), ink, -1.0)
				arrow(Vector2(x + 118, y), ink)
			else:
				var keycap := Rect2(r.end.x - 156, y - 25, 136, 50)
				panel(keycap, BLACK, 13)
				centered(LABEL if i == 1 else LATIN, KEYS[i], keycap.get_center(), 26, PAPER)
		else:
			centered(BOLD, ROWS[page][i], r.get_center(), 30, ink)
