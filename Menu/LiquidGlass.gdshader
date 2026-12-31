shader_type canvas_item;
render_mode unshaded;

// The backdrop is sampled once per channel at full resolution. No mipmap
// chain, neighbourhood filter, or feedback from labels drawn above the lens.
uniform sampler2D backdrop : hint_screen_texture, repeat_disable, filter_linear;
uniform vec2 extent = vec2(550.,86.);
uniform float radius = 30.;
uniform float bevel = 17.;
uniform float padding = 12.;
uniform vec4 dye = vec4(.04,.04,.08,.33);
uniform float gloss = 1.;
uniform float pressed = 0.;

float distance_to_glass(vec2 p, vec2 half_size, float r) {
	vec2 q = abs(p) - half_size + vec2(r);
	return length(max(q,0.)) + min(max(q.x,q.y),0.) - r;
}

void fragment() {
	vec2 dim = extent + 2.*padding;
	vec2 p = (UV-.5)*dim;
	vec2 h = extent*.5;
	vec2 v = p/h;
	vec2 q = abs(p) - h + radius;
	float sd = distance_to_glass(p,h,radius);
	vec2 pixel = max(fwidth(p),vec2(.01));
	float aa = max(.5, .52*length(pixel));
	float cover = 1.-smoothstep(-aa,aa,sd);
	vec2 n = max(q,0.);
	n = (length(n) < .001 ? (q.x>q.y ? vec2(1.,0.) : vec2(0.,1.)) : normalize(n))*sign(p);
	float depth = max(0.,-sd);
	float edge = 1.-smoothstep(0.,bevel,depth);
	// Rounded glass with a gently convex face. Use the refracted ray at
	// the front surface to locate the sharp image behind the plate.
	float slope = edge*(1.31-pressed*.24);
	vec3 normal = vec3(n*sin(slope),cos(slope));
	vec3 ray = refract(vec3(0.,0.,-1.),normal,1./1.48);
	vec2 shift = ray.xy*(1.85*bevel)/max(-ray.z,.15) - v*min(5.,bevel*.25);
	vec2 local_to_uv = SCREEN_PIXEL_SIZE / pixel;
	vec2 offset = shift*local_to_uv;
	vec2 split = edge*n*local_to_uv*.79;
	vec2 uv = SCREEN_UV + offset;
	vec3 scene = textureLod(backdrop,uv,0.).rgb;
	scene.r = textureLod(backdrop,uv-split,0.).r;
	scene.b = textureLod(backdrop,uv+split,0.).b;

	// Keep the centre readable over both night interiors and white metal.
	// Transmission increases at the lip where the light bends most.
	vec3 tint = dye.rgb + scene*dye.a;
	vec3 body = mix(tint,scene*vec3(.88,.9,.98)+dye.rgb*.38,edge*.62);
	body *= 1.-.17*pressed;
	vec3 cool = vec3(.79,.895,1.);
	vec3 warm = vec3(1.,.817,.889);
	float key = dot(n,vec2(-.52,-.854));
	float shine = pow(abs(key),4.);
	float crest = 1.-smoothstep(.24,1.27+.54*aa,depth);
	float caustic = 1.-smoothstep(.0,.97+.67*aa,abs(depth-bevel*.49));
	float top_glow = pow(max(0.,-v.y),4.)*(.74-.26*v.x);
	float base_glow = pow(max(0.,v.y),6.)*(.65+.35*v.x);
	vec3 rim = mix(cool,warm,clamp(.5+.5*key,0.,1.));
	body += (cool*(.017+.054*top_glow)+warm*.044*base_glow)*gloss;
	body += rim*(.20+.42*shine)*crest*gloss;
	body += rim*(.07+.065*shine)*caustic*gloss;
	body += cool*.135*edge*edge*shine*gloss;
	float shadow_dist = distance_to_glass(p-vec2(0.,3.8),h,radius);
	float shadow = (1.-smoothstep(-1.,padding-4.,shadow_dist))*.37;
	COLOR = vec4(body*cover,max(cover,shadow));
}
