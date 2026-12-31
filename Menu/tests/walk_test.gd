extends SceneTree
## Inspect the transforms used by the real mirror, including short steps
## between the control panel and mirror. Does not require a graphics device.
const Actor := preload("res://adventure/ReflectionActor.gd")
const HERO := preload("res://adventure/attic/Chestnut_Lite.glb")
const DT := 1./60.
var checks := 0
var failures := 0
var player := CharacterBody3D.new()
var body := Actor.new()

func _initialize() -> void:
	call_deferred("_test")

func check(ok: bool, message: String) -> void:
	checks += 1
	print("OK  " if ok else "FAIL ",message)
	if not ok:
		failures += 1

func _test() -> void:
	root.add_child(player)
	var eye := Camera3D.new()
	eye.position.y = 1.555
	eye.name = "Eye"
	player.add_child(eye)
	var hero := HERO.instantiate()
	hero.name = "Zhenya"
	body.add_child(hero)
	player.add_child(body)
	player.position = Vector3(-1.78,0.,-3.68)
	player.rotation.y = PI
	var rig := body.gait
	var skin_ok := rig.get_bone_count() == 12
	for i in range(3,7):
		var part := hero.get_child(i) as MeshInstance3D
		skin_ok = skin_ok and part.get_node(part.skeleton) == rig and part.skin.get_bind_count() == 12
		for surface in part.mesh.get_surface_count():
			var data := part.mesh.surface_get_arrays(surface)
			var weights: PackedFloat32Array = data[Mesh.ARRAY_WEIGHTS]
			skin_ok = skin_ok and weights.size() == data[Mesh.ARRAY_VERTEX].size()*4
			for j in range(0,weights.size(),4):
				skin_ok = skin_ok and absf(weights[j]+weights[j+1]-1.) < .0001
	check(skin_ok,"Each reflected limb has normalised skin weights")
	for half in 2:
		for i in 12:
			rig.track_step(Vector3.BACK*.02,DT,half)
		body._process(DT)
		var a := half*rig.SIDE
		var b := (1-half)*rig.SIDE
		var lead := rig.get_bone_pose(rig.BOOT+a)*Vector3(0.,.122,0.)
		var rear := rig.get_bone_pose(rig.BOOT+b)*Vector3(0.,.122,0.)
		var hand := rig.get_bone_pose(rig.FOREARM+a)*Vector3(0.,.70,.04)
		var other := rig.get_bone_pose(rig.FOREARM+b)*Vector3(0.,.70,.04)
		check(lead.z > rear.z+.23 and hand.z < other.z-.17,"Opposing arms and legs, step %d"%half)
		check(not rig.get_bone_pose(rig.SHIN+b).basis.is_equal_approx(rig.get_bone_pose(rig.THIGH+b).basis),"Knee bends on push-off")
	# Test both feet and the actual sole outlines at each end of the cabin.
	var inside := true
	var above := true
	var soles := PackedVector3Array()
	var boots := hero.get_child(6) as MeshInstance3D
	for i in boots.mesh.get_surface_count():
		if boots.mesh.surface_get_material(i).resource_name == "Boots / crepe sole":
			soles = boots.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
	check(soles.size() > 0,"Sole geometry found")
	for x in [-2.177,-1.412]:
		for z in [-3.919,-3.35]:
			player.position = Vector3(x,0.,z)
			for angle in 8:
				player.rotation.y = angle*PI/4.
				for phase in [0.,.4,1.,1.4]:
					for i in 15:
						rig.track_step(-player.basis.z*.021,DT,phase)
					body._process(DT)
					var left := rig.global_transform*rig.get_bone_pose(rig.SIDE+rig.BOOT)
					var right := rig.global_transform*rig.get_bone_pose(rig.BOOT)
					for p in soles:
						var at := (right if p.x < 0. else left)*p
						inside = inside and body.CAR.has_point(Vector2(at.x,at.z))
						above = above and at.y >= -.0005
	check(inside,"Heels and toes clear both walls at every tested corner")
	check(above,"Soles do not sink below the cabin floor")
	var frozen := rig.phase
	for i in 20:
		rig.track_step(Vector3.UP*.1,DT,1.)
		body._process(DT)
	check(rig.phase == frozen and rig.weight == 0., "Riding the lift in place is not a step")
	var neutral := true
	for i in rig.get_bone_count():
		neutral = neutral and rig.get_bone_pose(i).is_equal_approx(Transform3D.IDENTITY)
	check(neutral,"Arms and legs settle after a stop")
	rig.track_step(Vector3(1.,0.,0.),DT,.7)
	check(rig.weight == 0.,"Reset or teleport is not a stride")
	player.free()
	print(checks," checks, ",failures," failures")
	quit(1 if failures else 0)
