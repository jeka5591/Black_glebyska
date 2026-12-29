extends Node3D
## Optional first-person walk through the porch, foyer, landing and parked lift.
## All controls are local to this scene. The location itself has no input bindings.

const START := Vector3(0.205, -0.885, 5.85)
const EYE_ANGLE := -0.064
const ENTRY := 1
const LIFT := 2
const INTRO := "WASD   Ходьба      Мышь   Осмотр      E   Двери      Esc   Курсор"
@onready var place = $Location
@onready var visitor: CharacterBody3D = $Visitor
@onready var eye: Camera3D = $Visitor/Eye
@onready var action: Label = $Hints/Action
var _help_seconds := 6.0
var _captured := true

func _ready() -> void:
    reset_position()
    capture(true)

func reset_position() -> void:
    visitor.position = START
    visitor.rotation = Vector3.ZERO
    eye.rotation = Vector3(EYE_ANGLE, 0.0, 0.0)
    visitor.velocity = Vector3.ZERO
    place.set_entry_open(false)
    place.set_lift_open(false)
    _help_seconds = 6.0

func capture(active: bool) -> void:
    _captured = active
    Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if active else Input.MOUSE_MODE_VISIBLE

func _exit_tree() -> void:
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("ui_cancel"):
        capture(not _captured)
    elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
        if _captured:
            interact()
        else:
            capture(true)
    elif _captured:
        if event is InputEventMouseMotion:
            visitor.rotate_y(-0.00225 * event.relative.x)
            eye.rotation.x = clampf(eye.rotation.x - 0.00225 * event.relative.y, -1.45, 1.45)
        elif event is InputEventKey and event.pressed and not event.echo:
            match event.physical_keycode:
                KEY_E: interact()
                KEY_R: reset_position()
                KEY_H: $Hints.visible = not $Hints.visible

func _nearby() -> int:
    var p := visitor.position
    if absf(p.z) < 1.94 and p.x > -0.78 and p.x < 0.92:
        return ENTRY
    if absf(p.z + place.LIFT_Y) < 1.03 and p.x < 0.54:
        return LIFT
    return 0

func _blocked(which: int) -> bool:
    var p := visitor.position
    if which == ENTRY:
        var offset := Vector2(p.x - 0.641, p.z - 0.017)
        return offset.length() < 1.10 and offset.y > -0.30 and offset.x < 0.29
    if which == LIFT:
        return absf(p.x + 1.146) < 0.33 and absf(p.z + place.LIFT_Y) < 0.67
    return false

func interact() -> void:
    var which := _nearby()
    if _blocked(which) and (which == ENTRY or place.lift_open):
        return
    if which == ENTRY:
        place.set_entry_open(not place.entry_open)
    elif which == LIFT:
        place.set_lift_open(not place.lift_open)

func _message() -> String:
    if not _captured:
        return "Щелчок мышью   Продолжить"
    var which := _nearby()
    if which == ENTRY:
        if _blocked(which):
            return "" if place.entry_open else "Шагните назад, чтобы открыть дверь"
        return "E   Закрыть дверь" if place.entry_open else "E   Открыть дверь"
    if which == LIFT and (not place.lift_open or not _blocked(which)):
        return "E   Закрыть лифт" if place.lift_open else "E   Открыть лифт"
    return INTRO if _help_seconds > 0.0 else ""

func _held(a: Key, b: Key) -> float:
    return float(Input.is_physical_key_pressed(a) or Input.is_physical_key_pressed(b))

func _physics_process(delta: float) -> void:
    _help_seconds -= delta
    var intent := Vector2.ZERO
    if _captured:
        intent = Vector2(_held(KEY_D, KEY_RIGHT) - _held(KEY_A, KEY_LEFT),
            _held(KEY_S, KEY_DOWN) - _held(KEY_W, KEY_UP))
    step(intent, delta)
    action.text = _message()
    action.visible = not action.text.is_empty()

func step(intent: Vector2, delta: float) -> void:
    var local_motion := Vector3(intent.x, 0, intent.y).limit_length(1.0)
    var motion := visitor.basis * local_motion * 1.75
    visitor.velocity.x = move_toward(visitor.velocity.x, motion.x, 13.0 * delta)
    visitor.velocity.z = move_toward(visitor.velocity.z, motion.z, 13.0 * delta)
    visitor.velocity.y = -1.0 if visitor.is_on_floor() else visitor.velocity.y - 12.0 * delta
    visitor.move_and_slide()
    # Limit the walkthrough to the area shown in the source footage.
    if visitor.position.z > 3.76:
        visitor.position.x = clampf(visitor.position.x, -0.69, 3.25)
        visitor.position.z = minf(visitor.position.z, 6.75)
    if visitor.position.y < -1.35:
        reset_position()
    # Reverse a closing door if the visitor walks into its path.
    if not place.lift_open and _blocked(LIFT) and place.lift_moving():
        place.set_lift_open(true)
    if not place.entry_open and _blocked(ENTRY) and place.entry_moving():
        place.set_entry_open(true)
