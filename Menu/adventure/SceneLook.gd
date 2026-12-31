extends MeshInstance3D
## A small, camera-local color and depth pass. It never renders into the
## mirror or onto the HUD. All preferences can be applied while paused.
const FINISH := preload("Finish.gdshader")
const Settings := preload("../VideoSettings.gd")
const LAYER := 1 << 17
const ATLAS := [1024,2048,4096,4096]
const MIRROR_SIZE := [Vector2i(350,588),Vector2i(500,840),Vector2i(700,1176),Vector2i(900,1512)]
var material := ShaderMaterial.new()

func _init() -> void:
	name = "SceneLook"
	material.shader = FINISH
	material.render_priority = -127
	var quad := QuadMesh.new()
	quad.size = Vector2(2.,2.)
	mesh = quad
	material_override = material
	layers = LAYER
	extra_cull_margin = 8.
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	position.z = -.36

func configure(game: Node3D, video: Settings) -> void:
	var v := video.values
	var view := get_viewport()
	# The main framebuffer is shared with the static menu. Rendering the
	# UI stays at native resolution at every setting.
	view.msaa_3d = v[2]
	view.positional_shadow_atlas_size = ATLAS[v[1]]
	view.anisotropic_filtering_level = [1,2,3,4][v[0]]
	visible = v[0] != 0 or v[4] != 100
	material.set_shader_parameter("quality",v[0])
	material.set_shader_parameter("brightness",v[4]*.01)
	material.set_shader_parameter("bedroom",game.street == null)
	for source: Light3D in game.find_children("*","Light3D",true,false):
		if not source.has_meta("casts"):
			source.set_meta("casts",source.shadow_enabled)
		if source.get_meta("casts"):
			source.shadow_enabled = v[1] > 0
			source.shadow_opacity = .84 if v[1] > 1 else .92
			source.shadow_blur = [1.,1.,1.4,1.85][v[1]]
			if source.name == &"ThroughBlinds":
				source.visible = v[1] > 0
	if game.street != null:
		game.street.signs.polish(v[0] >= 2)
		var mirror = game.street.place.mirror
		mirror.reflected.cull_mask &= ~LAYER
		mirror.target.size = MIRROR_SIZE[v[3]]
		mirror.target.msaa_3d = [0,0,1,2][v[3]]
		mirror.target.positional_shadow_atlas_size = mini(ATLAS[v[1]],2048)
		if not game.captured:
			# Resizing invalidates the last frame. Refresh just once for a
			# paused preview, keeping the simulation itself completely still.
			mirror._process(0.)
			if mirror.target.render_target_update_mode == SubViewport.UPDATE_ALWAYS:
				mirror.target.render_target_update_mode = SubViewport.UPDATE_ONCE
