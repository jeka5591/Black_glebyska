extends MeshInstance3D
## A fitted quilt for the existing 82 × 190 cm mattress.
const COLUMNS := 65
const ROWS := 104
const FABRIC := preload("Blanket.gdshader")

func _point(u: float, v: float) -> Vector3:
	var t := u * 2.0 - 1.0
	var edge := absf(t)
	var x := 1.013 + t * 0.428 + 0.007 * sin(v * 14.0 + t * 2.3)
	var z := lerpf(-0.927, 0.572 + 0.066 * edge - 0.054 * exp(-15*t*t), v)
	z += 0.012 * sin(t * 7.2 + v * 3.0) + .008 * cos(t * 11.8 - v * 4.8)
	var shoulder := smoothstep(-.32, .26, z)
	var roll := exp(-pow((z + .751) * 5.9, 2.0))
	var crest := 0.881 + 0.072 * roll + 0.027 * shoulder + 0.033 * exp(-z*z*11.0)
	var drape := 0.238 * pow(edge, 3.25 + 2.2 * shoulder)
	drape += .097 * smoothstep(.88, 1.0, edge)
	var f := t * 13.5 - sin(7.7*z) + 2.6*z
	var y := crest - drape - 0.031 * exp(-t*t*17.0) * (1.0-shoulder)
	y += 0.012 * sin(f) + 0.009 * sin(18.6*z + t*8.3 + sin(f))
	y += (0.008 * cos(37*t - 14*z + sin(f)) + 0.018 * sin(t*10+12*z)) * edge
	y += .005 * sin(59*t + sin(15*z)*2.1 + z*6) + .0045 * sin(z*52.5 - t*17.7)
	y -= .021 * exp(-pow((v-.919)*110.0, 2.0)) + .018 * smoothstep(.988, 1.0, v)
	return Vector3(x,y,z)

func _ready() -> void:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for row in ROWS + 2:
		var v := clampf(float(row-1)/(ROWS-1), 0.0, 1.0)
		for col in COLUMNS:
			var u := float(col)/(COLUMNS-1)
			var p := _point(u, v)
			# Close the two ends of the quilt against the frame and the pillow.
			if row == 0:
				p.y = .495
				p.z -= .016
			elif row == ROWS + 1:
				p.z += .021
				p.y = .555
			surface.set_uv(Vector2(u,v))
			surface.add_vertex(p)
	for row in ROWS + 1:
		for col in COLUMNS - 1:
			var i := row * COLUMNS + col
			for corner in [i,i+1,i+COLUMNS,i+1,i+COLUMNS+1,i+COLUMNS]:
				surface.add_index(corner)
	surface.generate_normals()
	mesh = surface.commit()
	var cloth := ShaderMaterial.new()
	cloth.shader = FABRIC
	material_override = cloth
