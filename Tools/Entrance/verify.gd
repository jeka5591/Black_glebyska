extends SceneTree
## Launch against the folder containing the standalone Godot project at 60 physics ticks/s.
const DT := 1.0 / 60.0
const STILL := Vector2.ZERO
var walk
var person: CharacterBody3D
var place
var checks := 0
var issues := 0

func _initialize() -> void:
    call_deferred("_test")

func _require(test: bool, why: String) -> void:
    checks += 1
    if not test:
        push_error(why + " at " + str(person.position))
        issues += 1

func _tick(count: int, intent: Vector2 = STILL) -> void:
    for i in count:
        await physics_frame
        walk.step(intent, DT)

func _move_to(target: Vector2, frames: int) -> void:
    for i in frames:
        var diff := target - Vector2(person.position.x, person.position.z)
        if diff.length() < 0.012 and person.velocity.length() < 0.17:
            break
        await _tick(1, (diff * 4.0).limit_length())
    await _tick(10)
    print("Target ", target, " actual ", person.position)

func _sync() -> void:
    for n in ["LiftALeft", "LiftARight", "Cabin/CarLeft", "Cabin/CarRight", "Leaf"]:
        var node := place.model.get_node(n) as Node3D
        var collider := place.get_node(str(node.name) + "Solid") as AnimatableBody3D
        _require(node.global_transform.is_equal_approx(collider.global_transform), n + " collider lagged")

func _test() -> void:
    var path := "res://location/Walk.tscn" if ResourceLoader.exists("res://location/Walk.tscn") else "res://Walk.tscn"
    var scene := load(path) as PackedScene
    if not scene:
        quit(1)
        return
    walk = scene.instantiate()
    root.add_child(walk)
    walk.set_physics_process(false)
    place = walk.place
    person = walk.visitor
    await _tick(15)
    _require(person.is_on_floor(), "Missing outdoor ground")
    _require(place.model.get_node("AnimationPlayer").has_animation(&"LiftDoors"), "GLB has no LiftDoors")
    _sync()
    await _move_to(Vector2(0.205,-0.6), 300)
    _require(person.position.z > 0.2 and person.position.z < 0.31, "Door should stop visitor")
    _require(absf(person.position.y) < 0.02, "Missing top of ramp")
    await _move_to(Vector2(.205,1.43), 110)
    walk.interact()
    await _tick(80)
    _require(place.entry_open and is_equal_approx(place.model.get_node("Leaf").rotation.y, PI/2), "Entry must open outward")
    _sync()
    await _move_to(Vector2(.205,-1.23), 135)
    _require(person.position.z < -1.02, "Could not cross the entrance threshold")
    walk.interact()
    await _move_to(Vector2(.03,-3.639), 126)
    _require(not place.entry_open, "Cannot close entry from vestibule")
    _require(absf(person.position.z+3.639)<.06, "Wrong lift approach")
    await _move_to(Vector2(-1.83,-3.639), 100)
    _require(person.position.x > -0.91 and person.position.x < -0.82, "Closed lift failed")
    walk.interact()
    await _tick(60)
    _sync()
    var halfway: float = place.model.get_node("LiftALeft").position.z
    _require(halfway > -3.27 and halfway < -3.15, "Not moving after 1 second")
    await _tick(70)
    _sync()
    _require(place.lift_open and not place.lift_moving(), "Lift did not come to a stop")
    _require(absf(place.model.get_node("LiftALeft").position.z + 2.9885) < 0.002, "Only partly open")
    await _move_to(Vector2(-1.15,-3.639), 55)
    walk.interact()
    _require(place.lift_open, "Closing while someone is on the sill")
    await _move_to(Vector2(-1.89,-3.639), 75)
    _require(person.position.x < -1.8, "Blocked on car entry")
    walk.interact()
    await _tick(130)
    _sync()
    _require(not place.lift_open, "Failed to close from inside")
    await _move_to(Vector2(-0.2,-3.639), 75)
    _require(person.position.x < -1.32 and person.position.x > -1.50, "Cannot block closed car from inside")
    walk.interact()
    await _tick(130)
    await _move_to(Vector2(0.174,-3.639), 108)
    _require(absf(person.position.x-0.174)<0.035, "Unable to exit lift")
    # Change direction halfway through the animation. Do not jump to the beginning.
    walk.interact()
    await _tick(47)
    var before: float = place.model.get_node("LiftALeft").position.z
    walk.interact()
    await _tick(2)
    var after: float = place.model.get_node("LiftALeft").position.z
    _require(absf(after-before) < .02, "Mid-travel jump")
    await _tick(65)
    _require(place.lift_open and not place.lift_moving(), "Reversal did not finish")
    await _move_to(Vector2(.18,-1.25), 125)
    walk.interact()
    await _tick(90)
    await _move_to(Vector2(.18,5.51), 286)
    _require(person.position.z > 5.41 and absf(person.position.y+.9)<.02, "Unable to return to the street")
    print("Walkthrough checks ",checks," failures ",issues)
    walk.free()
    quit(1 if issues else 0)
