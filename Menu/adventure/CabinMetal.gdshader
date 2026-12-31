shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// The six faces were captured in the original closed cabin. Intersect
// the reflected ray with the physical box so near walls slide correctly.
uniform sampler2D fittings : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D surface : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color = vec4(1.);
uniform float metalness = .86;
uniform float rough = .26;
uniform float pivot_height = 1.1;
uniform float strength = .72;
uniform bool brushed = false;
uniform bool printed = false;
varying vec3 local_point;
varying vec2 key_pos;

void vertex() {
	vec3 pos = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	// XZ are fixed on both floors. Height is measured from the car,
	// keeping the same reflection throughout the full 35.52 m ride.
	local_point = vec3(pos.x+1.8155, VERTEX.y+pivot_height-1.10, pos.z+3.639);
	key_pos = VERTEX.zy;
}

vec3 parallax(vec3 p, vec3 ray) {
	vec3 ext = vec3(.612,1.10,.51);
	p = clamp(p,-ext+.001,ext-.001);
	vec3 dist = (ext-sign(ray)*p)/max(abs(ray),vec3(.0001));
	vec3 hit = p+min(dist.x,min(dist.y,dist.z))*ray;
	return hit*vec3(1.,1.,-1.);
}

// Store faces in a vertical strip for consistent filtering on GL drivers.
// Clamp each sample within its own face at both mip levels.
vec3 environment_at(vec3 dir, float lod) {
	vec3 a = abs(dir);
	vec2 uv;
	float index;
	if (a.x >= max(a.y,a.z)) {
		uv = vec2(-sign(dir.x)*dir.z,-dir.y)/a.x;
		index = dir.x>0.0?0.0:1.0;
	} else if (a.y >= a.z) {
		uv = vec2(dir.x, sign(dir.y)*dir.z)/a.y;
		index = dir.y>0.0?2.0:3.0;
	} else {
		uv = vec2(sign(dir.z)*dir.x,-dir.y)/a.z;
		index = dir.z>0.0?4.0:5.0;
	}
	float pad = exp2(ceil(lod)-8.0);
	uv = clamp(uv*.5+.5,vec2(pad),vec2(1.-pad));
	uv.y = (uv.y+index)/6.;
	return textureLod(fittings,uv,lod).rgb;
}

void fragment() {
	vec3 base = tint.rgb;
	if (brushed || printed) { base *= texture(surface,UV).rgb; }
	vec3 n = normalize(NORMAL);
	float response = rough;
	if (brushed) {
		vec2 grain = (texture(relief,UV).rg-.5)*.49;
		n = normalize(n + grain.x*TANGENT + grain.y*BINORMAL);
		response += (base.r-.56)*.18;
	} else {
		// Subtle concentric tool marks on turned steel, filtered at distance.
		float radius = length(key_pos);
		float grain = sin(radius*28100.)*(1.-smoothstep(.000056,.00019,fwidth(radius)));
		response += .026*grain;
		base *= 1.+.034*grain;
	}
	vec3 ray = mat3(INV_VIEW_MATRIX) * reflect(-VIEW,n);
	vec3 path = parallax(local_point,ray);
	float lod = clamp(.82+response*7.9,1.,5.6);
	vec3 env = environment_at(path,lod);
	vec3 soft = vec3(.16,.18,.21) + vec3(.192,.202,.232)*smoothstep(-.86,.88,ray.y);
	env = env*.89 + soft;
	float edge = pow(1.-clamp(dot(n,VIEW),0.,1.),4.);
	float ink = printed ? smoothstep(.012,.43,base.r) : 1.;
	vec3 silver = env*mix(base,vec3(1.),.43+edge*.50)*strength*ink;
	EMISSION = silver;
	ALBEDO = base;
	NORMAL = n;
	ROUGHNESS = response;
	METALLIC = metalness;
}
