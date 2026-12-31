shader_type spatial;
render_mode cull_disabled, unshaded;

// Continue the filmed wall past the edge of the porch. Use metres so window
// rows and expansion joints match all the way around the doorway.
varying vec3 pos;

float hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    q += dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}

float box_mask(vec2 p, vec2 half_size) {
    vec2 d = abs(p) - half_size;
    float e = max(d.x,d.y);
    float aa = max(fwidth(e),0.002);
    return 1.0 - smoothstep(-aa,aa,e);
}

void vertex() {
    pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
    vec2 face = vec2(pos.x + 0.39, pos.y + .69);
    vec2 size = vec2(3.12,2.96);
    vec2 id = floor(face / size);
    vec2 p = mod(face, size)-size*.5;
    float paint = hash(id);
    float grain = hash(floor(face*70.0));
    vec3 concrete = mix(vec3(.040,.080,.147),vec3(.134,.172,.226),step(.29,paint));
    concrete *= .86+.16*grain+.10*hash(floor(face*20.));
    vec2 joint = abs(p) - size*.5;
    concrete *= 1.0-.45*smoothstep(-.032,-.009,max(joint.x,joint.y));

    vec3 glass = mix(vec3(.032,.050,.088),vec3(.075,.12,.17),hash(id+4.)*.52+.25+p.y*.29);
    float lamp = hash(id+231.);
    float blinds = .9+.1*sin(p.x*54.+sin(p.x*37.));
    float warm = step(.75,lamp);
    vec3 room = mix(vec3(.44,.55,.615),vec3(.89,.661,.39),step(.83,lamp)) * (.63+.28*paint);
    room *= clamp(.96 + p.y*.43,0.,1.0)*blinds;
    room *= .64+.36*step(.18, hash(id+16.+vec2(step(-.19,p.x),0.0)));
    vec3 color = mix(concrete, vec3(.026,.039,.061),box_mask(p,vec2(.831,.81)));
    color = mix(color, vec3(.19,.213,.232),box_mask(p,vec2(.773,.764)));
    float panel = box_mask(p,vec2(.721,.716));
    panel *= 1.-box_mask(p+vec2(.183,0.),vec2(.031,.731));
    panel *= 1.-box_mask(p-vec2(0.,.39),vec2(.731,.029));
    color = mix(color,mix(glass,room,warm),panel);
    color *= 1.-.54*box_mask(p+vec2(0.,.863),vec2(.821,.055));
    color = mix(color,vec3(.225,.247,.305),box_mask(p+vec2(0.,.802),vec2(.852,.024)));
    ALBEDO = OUTPUT_IS_SRGB ? color : pow(color,vec3(2.2));
}
