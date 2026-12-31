extends SceneTree
## Run against the standalone floor project with --fixed-fps 60.
const DT := 1.0 / 60.0
var walk
var body: CharacterBody3D
var place
var checks := 0
var failures := 0

func _initialize() -> void:
    call_deferred("_test")

func _require(test: bool, why: String) -> void:
    checks += 1
    if not test:
        push_error(why + " at " + str(body.position))
        failures += 1

func _tick(n: int, intent := Vector2.ZERO) -> void:
    for i in n:
        await physics_frame
        walk.step(intent,DT)

func _go(x: float, z: float, steps: int, arrive := true) -> void:
    var target := Vector3(x,0,z)
    for i in steps:
        var diff := target-body.position
        diff.y = 0
        if diff.length() < 0.012 and body.velocity.length() < 0.17:
            break
        var local := body.basis.inverse()*diff
        await _tick(1,Vector2(local.x,local.z)*4.0)
    await _tick(10)
    if arrive:
        _require(body.position.distance_to(target)<0.052,"Cannot reach "+str(target))
    _require(body.is_on_floor(),"Lost the floor")
    print("Target ",target," actual ",body.position)

func _test() -> void:
    var scene = load("res://Walk.tscn")
    if scene == null:
        quit(1)
        return
    walk = scene.instantiate()
    root.add_child(walk)
    walk.set_physics_process(false)
    body = walk.visitor
    place = walk.place
    await _tick(12)
    _require(body.is_on_floor(),"Missing hall floor")
    var door = place.model.find_child("ServiceDoor",true,false)
    var closed: Transform3D = door.global_transform
    for title in ["Lift_A_Left","Lift_B_Left","GalleryDoor","Hydrant_PK13","Meter_1","Meter_4","Hopper","West_Arch","East_Veneer"]:
        var node := place.model.find_child(title,true,false) as MeshInstance3D
        _require(node != null and node.mesh != null, "Missing mesh "+title)
    await _go(-0.2,-0.87,84)
    await _go(-1.6,-0.87,60,false)
    _require(body.position.x > -0.78 and body.position.x < -0.705,"First lift collision")
    await _go(-0.22,-2.576,100)
    await _go(-1.8,-2.576,60,false)
    _require(body.position.x > -0.78 and body.position.x < -0.705,"Second lift collision")
    await _go(-0.245,-3.591,95)
    await _go(-0.245,-5.151,103)
    await _go(-2.282,-5.151,129)
    await _go(2.716,-5.151,225)
    await _go(1.235,-5.553,110)
    await _go(-0.191,-5.051,110)
    await _go(-0.191,-1.62,182)
    body.rotation.y=PI
    await _go(-0.191,0.865,117,false)
    _require(body.position.z<-.21 and body.position.z>-.34,"Shut refuse door failed")
    var press := InputEventKey.new()
    press.physical_keycode=KEY_E
    press.pressed=true
    var click := InputEventMouseButton.new()
    click.button_index=MOUSE_BUTTON_LEFT
    click.pressed=true
    for px in [-0.43,-0.21,0.05]:
        await _go(px,-1.62,110)
        walk._unhandled_input(press)
        walk._unhandled_input(click)
        await _tick(65)
        _require(door.global_transform.is_equal_approx(closed),"Door should stay locked")
        _require(not walk._message().contains("дверь"),"Misleading interaction hint")
        await _go(px,1.14,105,false)
        _require(body.position.z<-.24 and body.position.z>-.34,"Service threshold crossed")
    walk.reset_position()
    await _tick(10)
    _require(body.is_on_floor() and body.position.distance_to(walk.START)<0.04,"Reset failed")
    print("Floor13 walkthrough: ",checks," checks, ",failures," failures")
    walk.free()
    quit(1 if failures else 0)
