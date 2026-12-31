extends Control
## Reusable refracting rectangles. Every layer reads the live scene below
## the UI. No frame processing or allocation while an interface stays still.
const LENS := preload("LiquidGlass.gdshader")
const PAD := 12.0
enum Kind { HINT, SHELL, ROW, SELECTED, KEY, WARNING }
# RGB is dye, alpha is the fraction of light transmitted through the face.
const TINT := [
	Vector4(.044,.045,.086,.36),
	Vector4(.056,.040,.093,.33),
	Vector4(.131,.107,.166,.29),
	Vector4(.685,.018,.157,.27),
	Vector4(.034,.026,.067,.265),
	Vector4(.291,.031,.088,.26),
]
var _layers: Array[ColorRect] = []
var used := 0

func _init(count: int) -> void:
	name = "Lenses"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in count:
		var lens := ColorRect.new()
		lens.name = "Pane%d" % i
		lens.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var shader := ShaderMaterial.new()
		shader.shader = LENS
		lens.material = shader
		lens.hide()
		add_child(lens)
		_layers.append(lens)

func reset() -> void:
	for i in used:
		_layers[i].hide()
	used = 0

func place(rect: Rect2, curve: float, style := Kind.HINT, down := false) -> void:
	var lens := _layers[used]
	used += 1
	var bounds := rect.grow(PAD)
	lens.position = bounds.position
	lens.size = bounds.size
	var shader := lens.material as ShaderMaterial
	shader.set_shader_parameter("extent",rect.size)
	shader.set_shader_parameter("radius",minf(curve,rect.size.y*.5))
	shader.set_shader_parameter("padding",PAD)
	shader.set_shader_parameter("bevel",minf(32.,curve*.66))
	shader.set_shader_parameter("dye",TINT[style])
	shader.set_shader_parameter("gloss",[1.,1.16,.60,1.04,.78,1.][style])
	shader.set_shader_parameter("pressed",float(down))
	lens.show()
