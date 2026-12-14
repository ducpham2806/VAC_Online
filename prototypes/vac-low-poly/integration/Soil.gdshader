shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform bool planted;
varying vec3 local_position;
void vertex() {
	local_position = VERTEX;
}
void fragment() {
	vec2 p = local_position.xz;
	float boundary = max(abs(p.x), abs(p.y));
	float end = 1.0-smoothstep(0.28,0.45,abs(p.x));
	float row = sin((p.y + sin(p.x*9.0)*0.009)*31.4159);
	float ridge = (0.5+0.5*row)*end;
	vec3 earth = planted ? vec3(.53,.285,.16) : vec3(.60,.355,.19);
	float grain = fract(sin(dot(floor(p*65.0), vec2(12.9898,78.233))) * 43758.5453);
	float border = smoothstep(.38,.50,boundary);
	ALBEDO = earth * (0.86+0.22*ridge+0.068*grain-0.17*border);
}
