shader_type spatial;
render_mode cull_disabled;
// Temporary eyelids on the sleeping instance only. The corneas use a common UV atlas.
void fragment() {
    float u = UV.x - 0.5;
    float seam = 0.642 - u*u * 1.35;
    float lash = 1.0 - smoothstep(0.012, 0.041, abs(UV.y - seam));
    vec3 skin = vec3(0.58, 0.273, 0.179) * (1.0 - 0.20 * smoothstep(0.04, 0.35, abs(u)));
    ALBEDO = mix(skin, vec3(0.057, 0.026, 0.018), lash);
    ROUGHNESS = 0.75;
}
