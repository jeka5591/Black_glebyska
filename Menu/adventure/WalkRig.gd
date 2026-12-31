extends Skeleton3D
## Skin only the reflected instance of Chestnut. The sleeping character and
## the source GLB keep their original surfaces, materials and transforms.
## Each pose is a delta in model space. Identity means the imported pose.
const PELVIS := 0
const CHEST := 1
const ARM := 2
const FOREARM := 3
const THIGH := 4
const SHIN := 5
const BOOT := 6
const SIDE := 5

func attach(model: Node3D) -> void:
	name = "WalkRig"
	transform = model.transform
	add_bone("Pelvis")
	add_bone("Chest")
	for side: String in ["Right","Left"]:
		for joint: String in ["Arm","Forearm","Thigh","Shin","Boot"]:
			add_bone(side+joint)
	var skin := create_skin_from_rest_transforms()
	for part: MeshInstance3D in model.get_children():
		var id := part.name.left(2).to_int()
		if id < 4:
			continue
		var copy := ArrayMesh.new()
		for i in part.mesh.get_surface_count():
			var data := part.mesh.surface_get_arrays(i)
			var mat := part.mesh.surface_get_material(i)
			_weight(data,id,mat.resource_name)
			copy.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
			copy.surface_set_material(i,mat)
		part.mesh = copy
		part.skeleton = part.get_path_to(self)
		part.skin = skin
		part.extra_cull_margin = .42

func _weight(data: Array, id: int, fabric: String) -> void:
	var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var joints := PackedInt32Array()
	var weights := PackedFloat32Array()
	joints.resize(4*vertices.size())
	weights.resize(4*vertices.size())
	var sleeves := PackedByteArray()
	if id == 4:
		sleeves = _sleeves(vertices,data[Mesh.ARRAY_INDEX],fabric)
	for i in vertices.size():
		var p := vertices[i]
		var side := SIDE if p.x > 0. else 0
		var a := PELVIS
		var b := CHEST
		var factor := 0.
		if id == 5:
			# Hands and nails follow the same rigid forearm as the cuffs.
			a = side+FOREARM
		elif id == 7:
			a = side+BOOT
		elif id == 6:
			if p.y < .26:
				a = side+BOOT
				b = side+SHIN
				factor = smoothstep(.172,.26,p.y)
			elif p.y < .69:
				a = side+SHIN
				b = side+THIGH
				factor = smoothstep(.408,.597,p.y)
			else:
				b = side+THIGH
				factor = 1.-smoothstep(.72,.846,p.y)
		elif sleeves[i]:
			a = side+ARM
			if p.y > 1.2:
				b = CHEST
				factor = smoothstep(1.26,1.418,p.y)
			else:
				b = side+FOREARM
				factor = 1.-smoothstep(.984,1.146,p.y)
		elif p.y < .846:
			# Let the hem follow each thigh without splitting the centre zip.
			b = side+THIGH
			factor = (1.-smoothstep(.72,.846,p.y))*smoothstep(.006,.069,absf(p.x))
		else:
			factor = smoothstep(.846,1.327,p.y)
		joints[4*i] = a
		joints[4*i+1] = b
		weights[4*i] = 1.-factor
		weights[4*i+1] = factor
	data[Mesh.ARRAY_BONES] = joints
	data[Mesh.ARRAY_WEIGHTS] = weights

# Sleeves brush the coat at the pockets. Work by connected fabric islands
# rather than slicing on X, which would pull the pocket zips out with them.
func _root(roots: PackedInt32Array, i: int) -> int:
	while roots[i] != i:
		roots[i] = roots[roots[i]]
		i = roots[i]
	return i

func _sleeves(points: PackedVector3Array, indices: PackedInt32Array, fabric: String) -> PackedByteArray:
	var result := PackedByteArray()
	result.resize(points.size())
	if fabric not in ["Puffer / navy microfibre","Puffer / edge binding","Collar / brushed lining","Puffer / shadowed seam"]:
		return result
	var roots := PackedInt32Array(range(points.size()))
	for i in range(0,indices.size(),3):
		var root_id := _root(roots,indices[i])
		roots[_root(roots,indices[i+1])] = root_id
		roots[_root(roots,indices[i+2])] = root_id
	var boxes := {}
	for i in points.size():
		var key := _root(roots,i)
		roots[i] = key
		var pos := Vector2(points[i].x,points[i].y)
		var box: Rect2 = boxes.get(key,Rect2(pos,Vector2.ZERO))
		boxes[key] = box.expand(pos)
	for key in boxes:
		var r: Rect2 = boxes[key]
		var sleeve := r.end.x < -.104 or r.position.x > .104
		if fabric == "Puffer / shadowed seam":
			# Bind the complete thread to one surface to prevent stretching.
			var inner := .186-.032*smoothstep(1.05,1.34,r.get_center().y)
			sleeve = absf(r.get_center().x+.005) > inner
		elif fabric == "Puffer / edge binding":
			sleeve = sleeve and (absf(r.get_center().x) > .212 or r.size.y > .38)
		result[key] = int(sleeve)
	for i in points.size():
		result[i] = result[roots[i]]
	return result
