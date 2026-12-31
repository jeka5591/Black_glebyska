extends SceneTree
## Render a moving calibration pattern behind a real lens. Test in physical
## pixels at the chosen window size, including a subpixel edge at 720p.
const Glass := preload("res://LiquidGlass.gd")
const DESIGN := Vector2(1920,1080)
var checks := 0
var failures := 0

func _initialize() -> void:
	call_deferred("_test")

func check(ok: bool, message: String) -> void:
	checks += 1
	print("OK  " if ok else "FAIL ",message)
	if not ok:
		failures += 1

func rect(x: float, width: float, color: Color) -> ColorRect:
	var c := ColorRect.new()
	c.position = Vector2(x,0.)
	c.size = Vector2(width,1080.)
	c.color = color
	root.add_child(c)
	return c

func frame() -> Image:
	await process_frame
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()

func value(img: Image, x: float) -> float:
	var p := Vector2(x,540.)*Vector2(img.get_size())/DESIGN
	return img.get_pixel(int(p.x),int(p.y)).g

func _test() -> void:
	var background := rect(0.,DESIGN.x,Color.BLACK)
	var rim := rect(390.,22.,Color.WHITE)
	var middle := rect(930.,60.,Color.WHITE)
	var bare := await frame()
	var lenses := Glass.new(1)
	root.add_child(lenses)
	lenses.place(Rect2(360.,280.,1200.,520.),54.)
	var lit := await frame()
	rim.hide()
	middle.position.x += 160.
	var shifted := await frame()
	check(value(bare,367.) < .02 and value(bare,398.) > .98, "Reference stripe location")
	check(value(lit,367.)-value(shifted,367.) > .21, "Bevel refracts a stripe from inside the pane")
	check(value(lit,960.)-value(shifted,960.) > .2, "Centre follows the scene")
	check(value(shifted,1120.)-value(lit,1120.) > .2, "Moving image stays live")
	check(absf(value(lit,320.)-value(bare,320.)) < .01, "Uncovered scene unchanged")
	var lo := value(lit,887.)
	var hi := value(lit,960.)
	var mixed := 0
	var actual := lit.get_width()/DESIGN.x
	for x in range(int(884.*actual),int(1036.*actual)):
		var blend := inverse_lerp(lo,hi,lit.get_pixel(x,lit.get_height()/2).g)
		if blend > .05 and blend < .95:
			mixed += 1
	check(mixed <= 4 and hi-lo > .22, "No blur across the two hard transitions (%d mixed pixels)"%mixed)
	lenses.reset()
	background.color = Color.WHITE
	var cleared := await frame()
	check(value(cleared,960.) > .97 and not lenses.get_child(0).visible,"No residue after closing")
	print(checks," checks, ",failures," failures")
	quit(1 if failures else 0)
