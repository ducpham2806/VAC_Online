shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
varying vec2 pond;
uniform float clock = 0.0;
void vertex() {
	pond = (MODEL_MATRIX * vec4(VERTEX,1.0)).xz - vec2(2.65,2.30);
}
void fragment() {
	vec2 p = pond / vec2(2.12,1.61);
	float ripple = sin(p.x*16.0+clock)*0.012+sin(p.y*31.0-clock*1.3)*0.01;
	float d = length(p) + ripple;
	vec3 c = mix(vec3(.075,.48,.59),vec3(.19,.7,.71),smoothstep(.05,.87,d));
	c = mix(c,vec3(.47,.83,.71),smoothstep(.8,.95,d));
	float wave = sin(p.y*54.0 + sin(p.x*12.0+clock)*1.3 + clock*2.0);
	float glint = smoothstep(.968,1.0,wave)*smoothstep(.74,.98,sin(p.x*22.0+p.y*5.0-clock))*0.25;
	ALBEDO = c + glint + 0.026*sin(14.0*d-clock*1.5) + 0.09*smoothstep(.96,.99,d);
}
