shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
varying vec2 field;
void vertex() {
	field = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}
float hash(vec2 p) {
	vec3 v = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
	v += dot(v,v.yzx+33.33);
	return fract((v.x+v.y)*v.z);
}
float noise2(vec2 p) {
	vec2 a=floor(p), b=fract(p);
	b=b*b*(3.0-2.0*b);
	return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+vec2(1)),b.x),b.y);
}
float yard(vec2 p,vec2 center,vec2 size) {
	vec2 d = abs(p-center)-size;
	return length(max(d,vec2(0)))+min(max(d.x,d.y),0.0);
}
void fragment() {
	vec2 p=field;
	float grain=noise2(p*22.0);
	float patch=noise2(p*1.7);
	float broad=noise2(p*0.52);
	float edge=0.18*(grain-0.5)+0.21*(patch-0.5);
	float walk=abs(p.x-sin(p.y*0.72)*smoothstep(3.0,6.0,p.y)*1.2)-0.64;
	float d=max(walk,-p.y-3.6);
	d=min(d,yard(p,vec2(0,-0.55),vec2(5.45,0.48))-0.19);
	d=min(d,yard(p,vec2(-2.68,-2.38),vec2(1.48,1.38))-0.16);
	d=min(d,yard(p,vec2(3.15,-2.5),vec2(1.45,1.37))-0.16);
	d=min(d,yard(p,vec2(5.1,-0.03),vec2(0.88,0.72))-0.13);
	d=min(d,yard(p,vec2(-5.04,-0.55),vec2(0.92,0.77))-0.13);
	d+=edge;
	vec3 grass=mix(vec3(.20,.45,.136), vec3(.53,.72,.21), 0.44*broad+0.21*patch+0.04*grain+0.16);
	vec3 soil=mix(vec3(.70,.45,.22),vec3(.93,.74,.39),0.22*patch+0.37*broad+0.08*grain+0.19);
	vec3 base=mix(soil,grass,smoothstep(-0.02,0.19,d));
	float shade=min(yard(p,vec2(-2.65,-2.8),vec2(1.34,1.05)),yard(p,vec2(3.15,-2.97),vec2(1.02,0.78)));
	shade=min(shade,yard(p,vec2(5.14,-0.03),vec2(0.68,0.55)));
	shade=min(shade,length((p-vec2(2.65,2.3))*vec2(.75,1.0))-1.64);
	shade=min(shade,yard(p,vec2(-5.04,-.58),vec2(.87,.72)));
	shade=min(shade,length(p-vec2(0,-3.31))-.65);
	// Short tapered brush marks in the turf and curved rake marks along the path.
	vec2 tuft = p*vec2(7.0,4.5);
	vec2 stem = fract(tuft)-.5;
	float offset = hash(floor(tuft));
	float blade = abs(stem.x+.38*stem.y + (offset-.5)*.37);
	float brush = (1.0-smoothstep(.02,.105,blade))*(1.0-smoothstep(.12,.38,abs(stem.y)));
	base += smoothstep(.10,.45,d)*brush*(offset-.52)*.15;
	float rake = sin(p.x*17.0+sin(p.y*2.4)*1.6+patch*7.0);
	base += (1.0-smoothstep(-.35,.0,d))*.031*rake;
	ALBEDO=base*(0.64+0.36*smoothstep(-0.15,0.39,shade))*(0.93+0.07*grain);
}
