extends Node3D
## Only the night story uses the extended facade. The standalone model
## keeps the original daylight material on the inside of the wired pane.
const FACADE := preload("NightBlock.gdshader")

func _box(center: Vector3, size: Vector3, material: Material) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = material
	var surface := MeshInstance3D.new()
	surface.mesh = mesh
	surface.position = center
	add_child(surface)

func attach(model: Node3D) -> void:
	var blocks := ShaderMaterial.new()
	blocks.shader = FACADE
	# Leave a real opening through to the entrance hall.
	_box(Vector3(0,20.542,-.63),Vector3(52,35.6,.096),blocks)
	_box(Vector3(-14.405,.842,-.061),Vector3(23.19,3.8,.096),blocks)
	_box(Vector3(16.178,.842,-.63),Vector3(19.644,3.8,.096),blocks)
	var asphalt := StandardMaterial3D.new()
	asphalt.albedo_color = Color("373b45")
	asphalt.roughness = .88
	_box(Vector3(0,-1.056,4.),Vector3(54,.24,50),asphalt)
	var pane := model.get_node("Leaf/Glass") as MeshInstance3D
	for i in pane.mesh.get_surface_count():
		var glass := pane.mesh.surface_get_material(i) as StandardMaterial3D
		if glass.resource_name == "Light from outside":
			var night := glass.duplicate() as StandardMaterial3D
			night.emission = Color("455880")
			night.emission_energy_multiplier = .5
			night.albedo_color = Color("24314a")
			pane.set_surface_override_material(i,night)

	# Illuminate the existing bulkhead beneath its metal cage.
	var opal := StandardMaterial3D.new()
	opal.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	opal.albedo_color = Color("ffe6be")
	_box(Vector3(.347,2.399,.34),Vector3(.269,.004,.119),opal)
