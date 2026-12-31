extends Node3D
## Drop-in scene in metres. The mesh contains no gameplay state or animation tracks.
@export var light_fittings := true
@export var solid_walls := true
# The separate floor viewer leaves both portals sealed. Only an arriving
# cabin replaces the first portal, never the second one or the refuse door.
@export var arriving_car := false
const CAR_AXIS := 0.871
const CAR_CLEARANCE := 0.422

@onready var model: Node3D = $Model
var _slab: StaticBody3D

func _ready() -> void:
    if arriving_car:
        _receive_car()
    if solid_walls:
        _setup_collision()
    if light_fittings:
        _lighting()

func _shape(body: Node3D, size: Vector3, center: Vector3, yaw := 0.0) -> void:
    var box := BoxShape3D.new()
    box.size = size
    var child := CollisionShape3D.new()
    child.shape = box
    child.position = center
    child.rotation.y = yaw
    body.add_child(child)

# Same axis order as in the Blender generator.
func _wall(x0: float, x1: float, y0: float, y1: float, lower := 0.0, upper := 2.625) -> void:
    _shape(_slab, Vector3(x1-x0,upper-lower,y1-y0), Vector3(x1+x0,upper+lower,-y1-y0)*0.5)

func _setup_collision() -> void:
    _slab = StaticBody3D.new()
    _slab.name = "Architecture"
    add_child(_slab)
    _wall(-1.0,1.0,-1.73,4.38,-0.17,0.0)
    _wall(-2.77,3.13,4.38,5.935,-0.17,0.0)
    _wall(-1.0,1.0,-1.73,4.38,2.625,2.75)
    _wall(-2.77,3.13,4.38,5.935,2.625,2.75)
    if arriving_car:
        _wall(-1.16,-0.965,-1.74,CAR_AXIS-CAR_CLEARANCE)
        _wall(-1.16,-0.965,CAR_AXIS+CAR_CLEARANCE,4.38)
        _wall(-1.16,-0.965,CAR_AXIS-CAR_CLEARANCE,CAR_AXIS+CAR_CLEARANCE,1.98)
    else:
        _wall(-1.16,-0.965,-1.74,4.38)
    _wall(0.986,1.16,-1.74,4.38)
    _wall(-2.84,-0.755,4.205,4.38)
    _wall(0.30,3.20,4.205,4.38)
    _wall(-0.756,0.30,4.205,4.38,2.09)
    _wall(-2.90,-2.682,4.38,5.935)
    _wall(3.045,3.24,4.38,5.935)
    _wall(-2.77,3.13,5.875,6.09)
    _wall(2.84,3.085,4.38,4.634)
    _wall(-1.0,1.0,-1.81,-1.715)
    _wall(-1.0,-0.664,-0.16,0.025)
    _wall(0.299,1.0,-0.16,0.036)
    _wall(-0.665,0.3,-0.16,0.03,2.06)
    _wall(-0.61,-0.184,-1.56,-0.945,0.0,2.625)
    _wall(0.13,0.87,-1.73,-1.56,0.58,1.46)
    # Decorative glass and frame remain in the open position.
    var yaw := -0.91
    var hinge := Vector3(0.295,1.047,-4.167)
    _shape(_slab, Vector3(1.069,2.06,0.054), hinge+Vector3(0.5345,0,0).rotated(Vector3.UP,yaw),yaw)
    # Permanently closed, including the pane and both side posts.
    _wall(-0.67,0.301,-0.009,0.053,0.0,2.079)

func _bulb(location: Vector3, power: float, radius: float, tint: Color, shadows: bool) -> void:
    var point := OmniLight3D.new()
    point.position = location
    point.light_color = tint
    point.light_energy = power
    point.omni_range = radius
    point.omni_attenuation = 1.18
    point.shadow_enabled = shadows
    point.shadow_bias = 0.028
    point.shadow_normal_bias = 0.38
    point.light_specular = 0.48
    add_child(point)

func _lighting() -> void:
    _bulb(Vector3(0.49,2.312,-2.803),0.37,4.25,Color("eff5ff"),true)
    _bulb(Vector3(0.106,1.78,-0.695),0.068,2.39,Color("ebf1ff"),false)
    _bulb(Vector3(0.802,2.14,-5.576),0.319,4.28,Color("fff0d4"),true)
    _bulb(Vector3(-1.65,2.06,-5.074),0.146,2.78,Color("f8ece0"),true)
    _bulb(Vector3(2.48,1.82,-4.76),0.073,2.22,Color("ffead5"),false)
    _bulb(Vector3(0.46,2.211,0.862),0.13,2.55,Color("dde9ff"),true)

func _receive_car() -> void:
    for label in ["Lift_A_Portal","Lift_A_Left","Lift_A_Right"]:
        var part := model.find_child(label,true,false) as MeshInstance3D
        part.hide()
    # The upper plaster reveal is 38 mm wider than the lower steel frame.
    # Back both side seams so grazing views cannot look into the shaft.
    var enamel := StandardMaterial3D.new()
    enamel.albedo_color = Color("c2c2bd")
    enamel.roughness = 0.46
    enamel.metallic = 0.14
    for side in [-1,1]:
        var strip := MeshInstance3D.new()
        var trim := BoxMesh.new()
        trim.size = Vector3(0.126,2.236,0.044)
        trim.material = enamel
        strip.mesh = trim
        strip.position = Vector3(-1.054,1.112,-CAR_AXIS+side*0.568)
        add_child(strip)
