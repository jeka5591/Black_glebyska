extends Node3D
## First person inspection, separate from the reusable scene.
const START := Vector3(0.55,0.015,-0.36)
const INTRO := "WASD   Ходьба     Мышь   Осмотр     ПКМ   Приблизить     Esc   Курсор"
@onready var place = $Location
@onready var visitor: CharacterBody3D = $Visitor
@onready var eye: Camera3D = $Visitor/Eye
@onready var action: Label = $Hints/Action
var _help_seconds := 5.0
var _captured := true
var _inspect := false

func _ready() -> void:
    reset_position()
    capture(true)

func reset_position() -> void:
    visitor.position = START
    visitor.rotation = Vector3(0,0.332,0)
    visitor.velocity = Vector3.ZERO
    eye.rotation = Vector3(-0.141,0,0)
    _inspect = false
    _help_seconds = 5.0

func capture(active: bool) -> void:
    _captured = active
    _inspect = false
    Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if active else Input.MOUSE_MODE_VISIBLE

func _exit_tree() -> void:
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("ui_cancel"):
        capture(not _captured)
    elif event is InputEventMouseButton:
        if event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
            capture(true)
        if event.button_index == MOUSE_BUTTON_RIGHT:
            _inspect = event.pressed and _captured
    elif event is InputEventMouseMotion and _captured:
        var sensitivity := 0.00092 if _inspect else 0.00225
        visitor.rotate_y(-sensitivity * event.relative.x)
        eye.rotation.x = clampf(eye.rotation.x - sensitivity * event.relative.y, -1.47, 1.47)
    elif event is InputEventKey and event.pressed and not event.echo:
        match event.physical_keycode:
            KEY_R: reset_position()
            KEY_H: $Hints.visible = not $Hints.visible
            KEY_F11:
                var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
                DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)

func _message() -> String:
    if not _captured:
        return "Щелчок мышью   Продолжить"
    if _inspect:
        return ""
    return INTRO if _help_seconds > 0.0 else ""

func _held(a: Key, b: Key) -> float:
    return float(Input.is_physical_key_pressed(a) or Input.is_physical_key_pressed(b))

func _physics_process(delta: float) -> void:
    var intent := Vector2.ZERO
    if _captured:
        _help_seconds = maxf(0.0,_help_seconds-delta)
        intent = Vector2(_held(KEY_D,KEY_RIGHT) - _held(KEY_A,KEY_LEFT),
                _held(KEY_S,KEY_DOWN) - _held(KEY_W,KEY_UP))
    step(intent,delta)
    eye.fov = move_toward(eye.fov,32.0 if _inspect else 69.0,170.0*delta)
    action.text = _message()
    action.visible = not action.text.is_empty()

func step(intent: Vector2, delta: float) -> void:
    var direction := Vector3(intent.x,0,intent.y).limit_length(1.0)
    var motion := visitor.basis * direction * (0.72 if _inspect else 1.73)
    visitor.velocity.x = move_toward(visitor.velocity.x,motion.x,13.0*delta)
    visitor.velocity.z = move_toward(visitor.velocity.z,motion.z,13.0*delta)
    visitor.velocity.y = -1.0 if visitor.is_on_floor() else visitor.velocity.y-12.0*delta
    visitor.move_and_slide()
    if visitor.position.y < -1.5:
        reset_position()
