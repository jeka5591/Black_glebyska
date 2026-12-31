shader_type spatial;
render_mode cull_disabled;

// The blanket geometry carries the folds. Bands follow the turned-back edge.
uniform float breath = 0.0;
varying float height_fraction;
varying vec3 local_point;

void vertex() {
    float x = VERTEX.x - 1.019;
    float z = VERTEX.z - 0.295;
    VERTEX.y += breath * 0.0058 * exp(-x*x*15.0 - z*z*13.0);
    local_point = VERTEX;
    height_fraction = 1.0 - UV.y;
}

void fragment() {
    vec2 weave = UV * vec2(0.90, 1.47);
    float v = abs(height_fraction);
    vec3 cotton = vec3(0.21, 0.382, 0.407);
    vec3 border = vec3(0.78, 0.732, 0.615);
    vec3 navy = vec3(0.053, 0.162, 0.23);
    vec2 g = abs(fract(weave * 12.0 + vec2(0.5)) - vec2(0.5));
    float plaid = 1.0 - smoothstep(0.015, 0.028, min(g.x, g.y));
    float stitch = 1.0 - smoothstep(0.017, 0.038, min(abs(g.x-.10), abs(g.y-.10)));
    vec3 base = mix(cotton, navy, .62 * plaid);
    base = mix(base, border, .18 * stitch);
    base *= .93 + .07 * step(0.5, fract(weave.x * 6.0)) + .05 * step(0.5, fract(weave.y * 6.0));
    if (v < 0.080) {
        base = mix(border, vec3(0.39, 0.504, 0.493), smoothstep(.055, .061, v));
        if (abs(v-.062) < .0019 || abs(v-.069) < .0013 || v < .004) { base = navy; }
    }
    float grain = fract(sin(dot(floor(weave * 1024.0), vec2(12.9898, 78.233))) * 43758.53);
    ALBEDO = base * (0.945 + 0.064 * grain);
    ROUGHNESS = .91;
}
