extends SceneTree
## Check the live game camera, not only the imported metallic material.
var errors := 0
var checks := 0

func _initialize() -> void:
    call_deferred("_test")

func _require(test: bool, message: String) -> void:
    checks += 1
    if not test:
        push_error(message)
        errors += 1

func _test() -> void:
    var scene := "res://location/Walk.tscn" if ResourceLoader.exists("res://location/Walk.tscn") else "res://Walk.tscn"
    var walk = load(scene).instantiate()
    root.add_child(walk)
    walk.set_physics_process(false)
    walk.capture(false)
    await process_frame
    var m = walk.place.get_node("Mirror")
    var eye: Camera3D = walk.eye
    var pane: MeshInstance3D = m.glass
    _require(m.target != null,"Missing reflection viewport")
    if m.target == null:
        walk.free()
        quit(1)
        return
    var reflected: Camera3D = m.reflected
    var normal := pane.global_basis.x
    var center := pane.to_global(Vector3(0.007925,0,0))
    _require(m.target.world_3d == pane.get_world_3d(),"Mirror must see this cabin")
    _require((pane.layers & reflected.cull_mask)==0,"Recursive mirror")
    _require((pane.layers & eye.cull_mask)!=0,"Main camera cannot see mirror")
    for pos in [Vector3(-1.8165,1.4255,-3.872),Vector3(-2.127,1.55,-3.845),
                Vector3(-1.467,1.553,-3.832),Vector3(-1.815,1.531,-3.374)]:
        eye.global_position=pos
        eye.look_at(center)
        m._process(0.016)
        _require(m.target.render_target_update_mode!=SubViewport.UPDATE_DISABLED,"Inactive visible mirror")
        var reflected_pos: Vector3 = pos-2*normal*(pos-center).dot(normal)
        _require(reflected_pos.distance_to(reflected.global_position)<0.0001,"Incorrect reflection of camera position")
        _require(reflected.near>reflected_pos.distance_to(Plane(normal,center).project(reflected_pos)),"Did not clip the back of the mirror")
        for u in [-1,1]:
            for v in [-1,1]:
                var corner := pane.to_global(Vector3(0.007925,0.588*v,0.35*u))
                var pixel := reflected.unproject_position(corner)
                var expected := Vector2(m.target.size)*Vector2(0.5+0.5*u,0.5-0.5*v)
                _require(pixel.distance_to(expected)<1.5,"Bad corner at %s: %s vs %s" % [pos,pixel,expected])
    walk.process_mode = Node.PROCESS_MODE_DISABLED
    _require(m.target.render_target_update_mode == SubViewport.UPDATE_DISABLED, "Camera kept running during pause")
    walk.process_mode = Node.PROCESS_MODE_INHERIT
    m._process(0.016)
    _require(m.target.render_target_update_mode != SubViewport.UPDATE_DISABLED, "Mirror did not resume")
    eye.global_position = Vector3(-0.15, 1.49, -3.86)
    eye.look_at(center)
    m._process(0.016)
    _require(m.target.render_target_update_mode == SubViewport.UPDATE_DISABLED, "Rendering behind closed doors")
    walk.place.set_lift_open(true)
    walk.place._physics_process(2.15)
    m._process(0.016)
    _require(m.target.render_target_update_mode != SubViewport.UPDATE_DISABLED, "No reflection through open doors")
    walk.place.set_lift_open(false)
    walk.place._physics_process(0.51)
    m._process(0.016)
    _require(m.target.render_target_update_mode != SubViewport.UPDATE_DISABLED, "Reflection lost during closing")
    walk.place._physics_process(2.15)
    m._process(0.016)
    _require(m.target.render_target_update_mode == SubViewport.UPDATE_DISABLED, "Render still active after closing")
    eye.global_position = Vector3(-1.83, 1.554, -3.79)
    eye.look_at(center)
    m._process(0.016)
    _require(m.target.render_target_update_mode != SubViewport.UPDATE_DISABLED, "Invisible inside closed cabin")
    eye.look_at(eye.global_position+normal)
    m._process(0.016)
    _require(m.target.render_target_update_mode==SubViewport.UPDATE_DISABLED,"Hidden glass still renders")
    eye.global_position = center - normal*0.2
    eye.look_at(center)
    m._process(0.016)
    _require(m.target.render_target_update_mode==SubViewport.UPDATE_DISABLED,"Showing reflection on back")
    print("Lift mirror: ",checks," checks, ",errors," failures")
    walk.free()
    quit(1 if errors else 0)
