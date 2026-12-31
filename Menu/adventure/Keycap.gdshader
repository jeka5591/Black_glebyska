shader_type canvas_item;
render_mode unshaded;

// Sample the live scene at full resolution. The rounded centre magnifies
// gently while the steeper bevel bends the light towards the inside.
uniform sampler2D background : hint_screen_texture, repeat_disable, filter_linear;
uniform float pressure : hint_range(0.0, 1.0) = 0.0;

float rounded_square(vec2 p) {
    vec2 d = abs(p) - vec2(.492);
    return length(max(d, vec2(0.0))) + min(0.0, max(d.x, d.y)) - .347;
}

void fragment() {
    vec2 p = UV * 2.0 - vec2(1.0);
    float s = rounded_square(p);
    float aa = max(fwidth(s), .005);
    float inside = 1.0 - smoothstep(-aa, aa, s);
    vec2 delta = abs(p) - vec2(.492);
    vec2 slope = max(delta, vec2(0.0));
    vec2 axis = slope * sign(p) / max(length(slope), 0.001);
    float edge = 1.0 - smoothstep(.01, .286, -s);
    float bend = sin(1.56 * edge) * (1.0 - .28 * pressure);
    vec2 radius = .5 / vec2(max(length(dFdx(UV)),0.00001), max(length(dFdy(UV)),0.00001));
    vec2 lens = (p * .146 + axis * .318 * bend) * radius * SCREEN_PIXEL_SIZE;
    vec3 incoming = textureLod(background, SCREEN_UV-lens, 0.0).rgb;
    // A very fine dispersive edge, with no blurred taps or mip levels.
    incoming.r = textureLod(background, SCREEN_UV-lens*1.042, 0.0).r;
    incoming.b = textureLod(background, SCREEN_UV-lens*.956, 0.0).b;
    vec3 color = incoming * vec3(.79,.824,.90) + vec3(.106,.115,.129);
    color += vec3(.065,.073,.086) * (.5-.52*p.y);
    float rim = 1.0 - smoothstep(.01, .042+aa, -s);
    float glint = pow(abs(dot(axis, normalize(vec2(.44,.9)))),6.);
    color += vec3(.76,.849,1.) * (.23 + .66 * glint) * rim;
    color += vec3(.56,.68,.87) * .19 * exp(-pow((s+.095)*23.0,2.0)) * glint;
    color += vec3(1.,.927,.948)*.27*smoothstep(.57,.84,-p.y)*(.63-p.x*.37);
    color += vec3(1.,.235,.40) * (.23 * pressure);
    float shadow = (1.-smoothstep(-.05,.14,rounded_square(p-vec2(.0,.061))))*.49;
    COLOR = vec4(color*inside, max(inside,shadow));
}
