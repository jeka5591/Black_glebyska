extends Node3D
## Existing attic and character, with staging confined to this scene instance.
const BEDDING := preload("Bedding.gd")
const REST := preload("Rest.gdshader")
const DOOR := Vector3(-1.492, 1.21, 1.305)
const BAG := Vector3(-1.115, .29, .535)
const SUIT := Vector3(-1.221, .802, .019)
const PILLOW := Vector3(1.144,.846,.737)
const REST_Y := .798
const FEET := Vector3(.127, .005, .656)
const AFTER_BREAKFAST := Vector3(-.571, .005, 1.414)

@onready var model: Node3D = $Room
@onready var sleeper: Node3D = $Sleeper/Zhenya
@onready var bag: MeshInstance3D = $Room/Backpack
@onready var uniform: MeshInstance3D = $Room/Uniform
var blanket: MeshInstance3D
var books: Node3D
var bag_solid: StaticBody3D
var _bedtime := 0.0

func _ready() -> void:
	_build_room()
	_night_materials()
	_moonlight()
	# Catch the light from the blinds on the edges of the dark textiles.
	for item: MeshInstance3D in [bag,uniform]:
		for i in item.mesh.get_surface_count():
			var base := item.mesh.surface_get_material(i) as StandardMaterial3D
			if base == null or base.metallic > .4:
				continue
			var fabric := base.duplicate() as StandardMaterial3D
			fabric.rim_enabled = true
			fabric.rim = .19
			fabric.rim_tint = .24
			fabric.albedo_color = base.albedo_color.lightened(.057)
			item.set_surface_override_material(i,fabric)
	_schoolbooks()
	_lay_down()

func _box(body: StaticBody3D, at: Vector3, size: Vector3) -> void:
	var hit := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	hit.shape = shape
	hit.position = at
	body.add_child(hit)

func _build_room() -> void:
	var body := StaticBody3D.new()
	body.name = "Furniture"
	add_child(body)
	_box(body,Vector3(0,-.074,0),Vector3(3.21,.148,4.0))
	for side in [-1,1]:
		_box(body,Vector3(1.562*side,1.3,0),Vector3(.14,2.7,3.98))
		_box(body,Vector3(0,1.3,1.967*side),Vector3(3.28,2.7,.14))
	_box(body,Vector3(1.024,.37,0),Vector3(.91,.74,2.004))
	for side in [-1,1]:
		_box(body,Vector3(1.245,.824,1.27*side),Vector3(.53,1.65,.599))
	_box(body,Vector3(-1.255,1.03,-1.052),Vector3(.55,2.06,1.226))
	_box(body,Vector3(-1.215,.495,.019),Vector3(.458,.99,.492))
	_box(body,Vector3(.411,.417,-1.589),Vector3(1.183,.834,.671))
	_box(body,Vector3(.233,.532,-.915),Vector3(.595,1.065,.552))
	_box(body,Vector3(-.311,.41,-1.802),Vector3(1.26,.84,.231))
	bag_solid = StaticBody3D.new()
	bag_solid.name = "BagSolid"
	add_child(bag_solid)
	_box(bag_solid,Vector3(-1.151,.253,.54),Vector3(.322,.51,.346))

func _lay_down() -> void:
	# Rest on one side, facing the wood panelling (+X). Apply most of the
	# roll to the shoulders and only the remainder at the base of the neck.
	var bed := Basis(Vector3.LEFT, Vector3.BACK, Vector3.UP)
	sleeper.transform = Transform3D(bed * Basis(Vector3.UP,-.88),Vector3(.992,REST_Y,-.874))
	var neck := Vector3(-.004,1.512,.021)
	var turn := Basis(Vector3.UP,-.80)
	for part in sleeper.get_children():
		# This instance is under the quilt. Keep the standing copy intact.
		if part.name.left(2).to_int() in [2,5,6,7]:
			part.hide()
		if part.name.begins_with("04"):
			# The loose padded sleeves flatten against the mattress.
			part.scale = Vector3(.65,1.,.79)
			part.layers = 1 << 16
		if not (part is MeshInstance3D) or part.name.left(2).to_int() > 3:
			continue
		part.layers = 1 << 16
		part.transform = Transform3D(turn, neck - turn*neck) * part.transform
		for surface in part.mesh.get_surface_count():
			var base: Material = part.mesh.surface_get_material(surface)
			if base != null and base.resource_name.begins_with("Eye /"):
				var eyelids := ShaderMaterial.new()
				eyelids.shader = REST
				part.set_surface_override_material(surface, eyelids)
	blanket = BEDDING.new()
	blanket.name = "Quilt"
	blanket.layers = 1 << 16
	$Sleeper.add_child(blanket)
	# Cool window light reflected off the pillow and onto the curl edges.
	var sky := OmniLight3D.new()
	sky.name = "PillowBounce"
	sky.position = Vector3(.704,1.128,.928)
	sky.omni_range = .853
	sky.omni_attenuation = .71
	sky.light_energy = .118
	sky.light_color = Color(.72,.824,1.)
	sky.light_specular = .62
	sky.light_cull_mask = 1 << 16
	$Sleeper.add_child(sky)

func breathe(delta: float) -> void:
	_bedtime += delta
	var inhale := sin(_bedtime*1.496 - 1.45)
	sleeper.position.y = REST_Y + .0021*inhale
	blanket.material_override.set_shader_parameter("breath", inhale)

func get_up() -> void:
	$Sleeper.hide()

func _book_part(parent: Node3D, pos: Vector3, size: Vector3, color: Color) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = .71
	mesh.material = mat
	var item := MeshInstance3D.new()
	item.mesh = mesh
	item.position = pos
	parent.add_child(item)

func _schoolbooks() -> void:
	books = Node3D.new()
	books.name = "Notebooks"
	add_child(books)
	books.position = Vector3(-1.132, .004, .81)
	books.rotation.y = -.092
	for i in 3:
		var book := Node3D.new()
		books.add_child(book)
		book.position = Vector3(.002*i, .008+i*.017, -.006*i)
		book.rotation.y = [-.07,.154,.034][i]
		var paper := Color("ddd3bc")
		var cover: Color = [Color("365574"), Color("a0584d"), Color("397367")][i]
		_book_part(book,Vector3.ZERO,Vector3(.194,.012,.143),paper)
		for side in [-1,1]:
			_book_part(book,Vector3(0,.007*side,0),Vector3(.198,.002,.146),cover)
		_book_part(book,Vector3(0,0,-.074),Vector3(.198,.016,.004),cover)
		_book_part(book,Vector3(-.031,.0086,0),Vector3(.057,.001,.083),Color("eee3cb"))
		for j in 3:
			_book_part(book,Vector3(-.049+.014*j,.0093,0),Vector3(.001,.0005,.064),Color("4b5964"))

func pack(t: float) -> void:
	var f := smoothstep(0.0,.62,t)
	books.position = Vector3(-1.132, .004, .81).lerp(Vector3(-1.158,.36,.532), f)
	books.position.y += .315*sin(PI*f)
	books.rotation.z = f*PI*.5
	books.scale = Vector3.ONE * (1.0-.23*f)
	books.visible = t < .602
	bag.position.y = .029*sin(f*PI) + .446*smoothstep(.72,1.0,t)
	if t >= .98:
		bag.hide()
		bag_solid.collision_layer = 0

func _night_materials() -> void:
	# Leave the original daylight GLB untouched. The fixture itself must also
	# be dark when seen from the pillow, even if the room has no ceiling light.
	for node_name in ["Ceiling fixture","Window","Peripherals","Tower","Closed door","Bed","Walls"]:
		var item := model.get_node(node_name) as MeshInstance3D
		for i in item.mesh.get_surface_count():
			var base := item.mesh.surface_get_material(i) as StandardMaterial3D
			if base == null or not base.emission_enabled:
				continue
			var mat := base.duplicate() as StandardMaterial3D
			match base.resource_name:
				"Opal", "Monitor":
					mat.emission_enabled = false
					if base.resource_name == "Monitor":
						mat.albedo_texture = null
						mat.albedo_color = Color("101520")
						mat.roughness = .33
				"North light", "Roller blind":
					mat.emission_enabled = false
					mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
					mat.albedo_color = Color("385581") if base.resource_name == "North light" else Color("273850")
					mat.cull_mode = BaseMaterial3D.CULL_DISABLED
				"Blue dusk":
					mat.emission_energy_multiplier = .28
				"Phosphor":
					mat.emission_energy_multiplier = .48
				_:
					mat.emission_energy_multiplier *= .18
			item.set_surface_override_material(i,mat)

func _moonlight() -> void:
	# A raking light at the blind. Shadow-only slats shape a few narrow
	# pools of sky light across the side of the bed and the pillow.
	var beam := SpotLight3D.new()
	beam.name = "ThroughBlinds"
	beam.position = Vector3(-.365,2.1,-1.566)
	add_child(beam)
	beam.look_at(Vector3(.93,.853,.682), Vector3.UP)
	beam.light_color = Color(.591,.769,1.)
	beam.light_energy = .313
	beam.light_specular = .41
	beam.spot_range = 4.65
	beam.spot_angle = 33.0
	beam.spot_angle_attenuation = .85
	beam.spot_attenuation = .89
	beam.shadow_enabled = true
	beam.shadow_bias = .012
	beam.shadow_normal_bias = .22
	var slats := MultiMesh.new()
	var strip := BoxMesh.new()
	strip.size = Vector3(1.13,.052,.006)
	slats.transform_format = MultiMesh.TRANSFORM_3D
	slats.mesh = strip
	slats.instance_count = 13
	for i in slats.instance_count:
		slats.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(0,(i-6)*.084-.042,-.612)))
	var blocker := MultiMeshInstance3D.new()
	blocker.name = "Slats"
	blocker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	blocker.multimesh = slats
	beam.add_child(blocker)
