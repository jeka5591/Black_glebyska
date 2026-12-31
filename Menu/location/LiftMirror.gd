extends Node
## Off-axis planar reflection for the lift, also available in GL Compatibility.
const GLASS_LAYER := 1 << 19
const MIRROR_SHADER := preload("LiftMirror.gdshader")
const VIEW_SIZE := Vector2i(600, 1008) # Same aspect as the 700 × 1176 mm glass.
const HALF_CABIN := 0.62 # Metres from the centre of the mirror to the door.

@export_node_path("MeshInstance3D") var glass_path: NodePath
@onready var glass: MeshInstance3D = get_node(glass_path)
var doors_shut := true
var target: SubViewport
var reflected: Camera3D
var _center: Vector3
var _size: Vector2

func _ready() -> void:
    # Let animation, player movement and look input settle first.
    process_priority = 80
    var surface := -1
    for i in glass.mesh.get_surface_count():
        var m := glass.mesh.surface_get_material(i)
        if m != null and m.resource_name == "Polished mirror":
            surface = i
            break
    if surface == -1:
        push_error("Could not locate the polished surface in the lift")
        set_process(false)
        return
    # The silvered rectangle is narrower than its trim. Find the front of
    # that surface, not the bounding box of the entire framed object.
    var vertices: PackedVector3Array = glass.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
    var bounds := AABB(vertices[0], Vector3.ZERO)
    for vertex in vertices:
        bounds = bounds.expand(vertex)
    _center = bounds.get_center()
    _center.x = bounds.end.x
    _size = Vector2(bounds.size.z, bounds.size.y)
    target = SubViewport.new()
    target.name = "CabinReflection"
    target.size = VIEW_SIZE
    target.msaa_3d = Viewport.MSAA_2X
    target.gui_disable_input = true
    target.render_target_update_mode = SubViewport.UPDATE_DISABLED
    add_child(target)
    # Share the player's world and lights. Only the mirror is on layer 20,
    # excluded from this pass to prevent the texture from sampling itself.
    target.world_3d = glass.get_world_3d()
    reflected = Camera3D.new()
    reflected.name = "ReflectedEye"
    reflected.keep_aspect = Camera3D.KEEP_HEIGHT
    reflected.cull_mask &= ~GLASS_LAYER
    target.add_child(reflected)
    reflected.make_current()
    glass.layers = GLASS_LAYER
    var material := ShaderMaterial.new()
    material.shader = MIRROR_SHADER
    material.set_shader_parameter("glass_origin", Vector2(_center.z, _center.y))
    material.set_shader_parameter("glass_size", _size)
    material.set_shader_parameter("view_of_car", target.get_texture())
    glass.set_surface_override_material(surface, material)

func _notification(what: int) -> void:
    if what == NOTIFICATION_DISABLED or what == NOTIFICATION_PAUSED:
        if is_instance_valid(target):
            target.render_target_update_mode = SubViewport.UPDATE_DISABLED

func _process(_delta: float) -> void:
    var eye := get_viewport().get_camera_3d()
    if eye == null or not glass.is_visible_in_tree() or not (eye.cull_mask & GLASS_LAYER):
        target.render_target_update_mode = SubViewport.UPDATE_DISABLED
        return
    var center := glass.to_global(_center)
    var normal := glass.global_basis.x.normalized()
    var up := glass.global_basis.y.normalized()
    var right := normal.cross(up).normalized()
    var delta := eye.get_camera_transform().origin - center
    var distance := delta.dot(normal)
    var side := delta.dot(right)
    var scale_z := glass.global_basis.z.length()
    if distance <= 0.01 or delta.length_squared() > 25.0 or (doors_shut and side > HALF_CABIN * scale_z):
        target.render_target_update_mode = SubViewport.UPDATE_DISABLED
        return
    # Reject only when the entire rectangle misses the view, including when
    # the player is very close and none of the four corners are on screen.
    var width := _size.x * scale_z
    var height := _size.y * glass.global_basis.y.length()
    for plane in eye.get_frustum():
        var radius := 0.5 * (absf(plane.normal.dot(right)) * width + absf(plane.normal.dot(up)) * height)
        if plane.distance_to(center) > radius:
            target.render_target_update_mode = SubViewport.UPDATE_DISABLED
            return
    var origin := center + delta - 2.0 * distance * normal
    reflected.global_transform = Transform3D(Basis(right, up, -normal), origin)
    # The edges of the mirror define an off-centre near plane. Start 3 mm
    # inside the car, clipping the glass backing and the wall of the shaft.
    var clip := distance + 0.003
    var offset := Vector2(-side, -delta.dot(up))
    reflected.set_frustum(height * clip / distance, offset * clip / distance, clip, eye.far)
    target.render_target_update_mode = SubViewport.UPDATE_ALWAYS
