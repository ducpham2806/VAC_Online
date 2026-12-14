shader_type spatial;
render_mode diffuse_lambert;

// Instance-local grain follows rotated timbers and moving limbs. The instance
// offset breaks repetition between adjacent pieces sharing one MultiMesh.
uniform vec4 dye : source_color;
uniform int finish = 0;
varying vec3 p;
varying float seed;
varying vec3 extent;

float hash21(vec2 v) {
	vec3 q = fract(v.xyx * vec3(.1031,.1030,.0973));
	q += dot(q,q.yzx + 33.33);
	return fract((q.x+q.y)*q.z);
}

float wash(vec2 v) {
	vec2 cell = floor(v);
	vec2 u = smoothstep(vec2(0.0),vec2(1.0),fract(v));
	return mix(mix(hash21(cell),hash21(cell+vec2(1,0)),u.x),
		mix(hash21(cell+vec2(0,1)),hash21(cell+vec2(1)),u.x),u.y);
}

void vertex() {
	p = VERTEX;
	extent = vec3(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz),length(MODEL_MATRIX[2].xyz));
	seed = hash21(MODEL_MATRIX[3].xz * 2.7);
}

void fragment() {
	vec3 pigment = dye.rgb;
	vec2 uv = vec2(p.x + p.z*.61, p.y+p.z*.82);
	float stain = wash(uv*4.0 + seed*13.0) - .5;
	float light = .93 + .12*stain;
	float rim = pow(1.0-max(0.0,dot(NORMAL,VIEW)),3.0);
	ROUGHNESS = .81;
	SPECULAR = .21;
	if (finish == 0) {
		// Overlapping ceramic scales: dark underlap and a glazed leading edge.
		float lip = abs(p.z)*2.0;
		float bevel = smoothstep(.29,.47,abs(p.x));
		light = .68 + .28*smoothstep(.0,.8,lip) + stain*.13 + seed*.052;
		light += .09*smoothstep(.31,.45,p.y) - .16*bevel;
		pigment += vec3(.11,.07,.022)*smoothstep(.76,.93,lip);
		ROUGHNESS = .58;
	} else if (finish == 1) {
		vec2 board = extent.y > extent.x ? vec2(p.x+p.z*.48,p.y) : vec2(p.y+p.z*.58,p.x);
		board.x += seed + .038*sin(board.y*5.0+seed*9.0) + stain*.046;
		float ring = sin(board.x*53.0 + 1.5*sin(board.x*23.0));
		float knots = wash(board*vec2(14.0,1.4));
		light = .86 + .2*knots + .064*ring + .11*p.y;
		light -= .14*smoothstep(.38,.51,max(abs(p.x),abs(p.y)));
	} else if (finish == 2) {
		light = .84+.24*p.y+.19*stain+.11*seed;
		light += .12*smoothstep(.34,.47,p.y);
		pigment = mix(pigment,vec3(.28,.29,.39),.19);
	} else if (finish == 3) {
		light = .90+.23*p.y+.08*stain;
		pigment = mix(pigment,vec3(.48,.24,.12),.23*smoothstep(.18,.5,p.y));
	} else if (finish == 4) {
		float sheen = smoothstep(.025,.075,abs(p.x-p.y*.58+.09));
		pigment = mix(vec3(.075,.28,.34),pigment,smoothstep(-.52,.47,-p.y));
		pigment += (1.0-sheen)*vec3(.27,.32,.28);
		ROUGHNESS = .32;
	} else if (finish == 5) {
		// Woven straw.
		float radius = length(p.xz);
		light = .92+.055*sin(radius*123.0)+.09*stain-.11*radius;
		light -= .16*step(.94,cos(atan(p.z,p.x+.0001)*16.0));
	} else if (finish == 6) {
		light = .82 + .38*p.y + .20*stain;
		pigment += vec3(.07,.036,.0)*smoothstep(.05,.48,p.y);
	} else {
		light = .88 + .18*p.y + .07*stain;
	}
	ALBEDO = pigment * light + vec3(.065,.046,.025)*rim;
}
