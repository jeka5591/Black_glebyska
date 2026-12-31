shader_type spatial;
render_mode unshaded, depth_draw_never, depth_test_disabled, cull_disabled, fog_disabled, shadows_disabled;

// A 3D-only pass. Canvas UI and the liquid-glass key are drawn afterwards.
// The depth buffer uses reverse Z. Compatibility also uses OpenGL clip space.
uniform sampler2D scene_color : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D scene_depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform float brightness = 1.0;
uniform int quality = 2;
uniform bool bedroom = true;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

vec3 position_at(vec2 uv, mat4 inv) {
	float depth = textureLod(scene_depth,uv,0.0).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	depth = depth * 2.0 - 1.0;
#endif
	vec4 view = inv * vec4(uv * 2.0 - 1.0, depth, 1.0);
	return view.xyz / view.w;
}

// Estimate the surface normal with the closer of the two differences on
// each axis. A depth discontinuity must not shade the foreground silhouette.
float contact(vec2 uv, vec2 px, mat4 inv, vec2 projection, int samples) {
	vec3 p = position_at(uv,inv);
	vec3 r = position_at(uv+vec2(px.x,0.0),inv)-p;
	vec3 l = p-position_at(uv-vec2(px.x,0.0),inv);
	vec3 u = position_at(uv+vec2(0.0,px.y),inv)-p;
	vec3 d = p-position_at(uv-vec2(0.0,px.y),inv);
	vec3 normal = normalize(cross(abs(r.z)<abs(l.z)?r:l, abs(u.z)<abs(d.z)?u:d));
	if (dot(normal,p)>0.0) { normal = -normal; }
	// Stable radius in metres. A fixed spiral keeps flat walls smooth and
	// avoids noisy screen-space patterns or flicker during motion.
	float radius = min(.296, -p.z * .24);
	vec2 spread = projection * (.5*radius/max(.02,-p.z));
	vec2 ray = vec2(.894427,.447214);
	mat2 turn = mat2(vec2(-.737369,.675490),vec2(-.675490,-.737369));
	float total = 0.0;
	for(int i=0;i<32;i++) {
		if (i>=samples) { break; }
		float t = (float(i)+.68)/float(samples);
		vec2 q = uv+ray*spread*(.041+.959*t*t);
		ray = turn * ray;
		vec3 v = position_at(q,inv)-p;
		float len = max(.0001,length(v));
		float falloff = 1.0-smoothstep(.04,1.04,len/radius);
		total += max(0.0,(dot(normal,v)-.0018)/len-.083)*falloff;
	}
	return min(.435,total*(2.05/float(samples)));
}

float luma(vec3 x) {
	return dot(x,vec3(.2126,.7152,.0722));
}

// Single-scattering approximation. Integrate along the visible part of
// the view ray only, so the bed, shelves and camera can cross the light.
// Coordinates are relative to the actual ThroughBlinds spot and slats.
vec3 window_air(vec3 eye, vec3 end_point, int steps) {
	vec3 beam = normalize(vec3(1.295,-1.247,2.248));
	vec3 across = normalize(cross(beam,vec3(0.,1.,0.)));
	vec3 up = cross(across,beam);
	mat3 to_beam = transpose(mat3(across,up,beam));
	vec3 start = to_beam * (eye-vec3(-.365,2.10,-1.566));
	vec3 delta = to_beam * (end_point-eye);
	float length_m = length(delta);
	float accum = 0.0;
	vec3 step_vec = delta/float(steps);
	vec3 pos = start + step_vec*.5;
	for (int i=0; i<24; ++i) {
		if (i>=steps) { break; }
		float z = max(.16,pos.z);
		vec2 aperture = pos.xy / z;
		float beam_shape = 1.0-smoothstep(.04,.41,dot(aperture,aperture));
		float falloff = smoothstep(.08,.57,z) / (1.0+z*z*.71);
		// Filter narrow bright stripes analytically where the ray crosses
		// multiple slats per step, even at grazing angles.
		float cycles = .612/.084;
		float freq = cycles*abs(step_vec.y-aperture.y*step_vec.z)/z;
		float transmittance = .54+.45*cos(aperture.y*cycles*6.2831853)*(1.-smoothstep(.15,.83,freq));
		accum += beam_shape * falloff * transmittance;
		pos += step_vec;
	}
	float forward = max(0.0,-delta.z/max(.001,length_m));
	return vec3(.093,.155,.238)*(accum*length_m/float(steps))*(.79+forward*forward*1.72);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec3 c = textureLod(scene_color,uv,0.0).rgb;
	if (quality > 0) {
		float light = luma(c);
		vec3 close_color = textureLod(scene_color,uv,1.0).rgb;
		vec3 medium = textureLod(scene_color,uv,3.0).rgb;
		vec3 wide = textureLod(scene_color,uv,5.0).rgb;
		if (quality >= 2) {
			float occlusion = contact(uv,1.0/VIEWPORT_SIZE,INV_PROJECTION_MATRIX,vec2(PROJECTION_MATRIX[0][0],PROJECTION_MATRIX[1][1]),quality==3?32:16);
			c *= 1.0-occlusion*(1.0-smoothstep(.72,.99,light));
			// A bounded, local contrast boost avoids bright outlines on type.
			c += clamp(c-close_color,-.067,.067)*.23;
		}
		float ambient = bedroom ? .146 : .082;
		c += (vec3(1.0)-c)*sqrt(max(c,vec3(0.0)))*ambient*(1.0-smoothstep(.07,.55,light));
		c = mix(vec3(luma(c)),c,bedroom ? .97 : 1.04);
		// Blue skylight in the attic, warmer fluorescent highlights indoors.
		c *= mix(vec3(.94,.988,1.072),vec3(1.034,1.009,.963),smoothstep(.043,.73,light));
		// Keep detail in printed notices and the face beneath the lift light.
		vec3 knee = max(c-.68,vec3(0.0));
		c -= knee*knee*.59;
		if (bedroom && quality >= 2) {
			vec3 end_point = (INV_VIEW_MATRIX * vec4(position_at(uv,INV_PROJECTION_MATRIX),1.)).xyz;
			c += window_air(INV_VIEW_MATRIX[3].xyz,end_point,quality==3?24:12);
		}
		vec3 bloom = medium*smoothstep(.64,.982,luma(medium))*.083;
		bloom += wide*smoothstep(.55,.93,luma(wide))*.053;
		c += bloom*(1.0-c*.68);
		vec2 q = (uv-.5)*vec2(1.15,.88);
		c *= 1.0-smoothstep(.04,.61,dot(q,q))*.146;
	}
	ALBEDO = max(vec3(0.0),c*brightness);
	ALPHA = 1.0;
}
