shader_type spatial;
render_mode unshaded, cull_back, fog_disabled, shadows_disabled;

// This mesh lies in its local YZ plane. Its UVs were laid out for brushed
// metal, so use the glass dimensions rather than the imported UV atlas.
uniform sampler2D view_of_car : source_color, filter_linear, repeat_disable;
uniform vec2 glass_size;
uniform vec2 glass_origin;
varying vec2 reflection_uv;

void vertex() {
    reflection_uv = (VERTEX.zy - glass_origin) * vec2(1.0, -1.0) / glass_size + vec2(0.5);
}

void fragment() {
    vec3 incoming = texture(view_of_car, reflection_uv).rgb;
    ALBEDO = incoming * vec3(0.948, 0.977, 0.966);
}
