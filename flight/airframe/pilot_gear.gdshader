shader_type spatial;
// Gear of the pilots: helmet, mask, webbing and vest on one sheet. The ORM
// picture holds occlusion and roughness; its blue shows the woven tile up to
// a half and is metal above that. The hose and cable of the helmet stay
// plugged in at the chest while the head turns: UV2.x says how firmly.
render_mode cull_back;

uniform sampler2D albedo : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D orm : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D cloth : hint_default_white, filter_linear_mipmap_anisotropic;
uniform float threads = 58.0;
// Pitch and yaw of the head on its body.
instance uniform vec2 turn = vec2(0.0);

vec3 yaw(vec3 p, float a) {
	return vec3(cos(a) * p.x + sin(a) * p.z, p.y, cos(a) * p.z - sin(a) * p.x);
}

vec3 pitch(vec3 p, float a) {
	return vec3(p.x, cos(a) * p.y - sin(a) * p.z, sin(a) * p.y + cos(a) * p.z);
}

void vertex() {
	if (UV2.x > 0.0) {
		vec2 back = -turn * UV2.x;
		VERTEX = pitch(yaw(VERTEX, back.y), back.x);
		NORMAL = pitch(yaw(NORMAL, back.y), back.x);
	}
}

void fragment() {
	vec3 surface = texture(orm, UV).rgb;
	float weave = clamp(surface.b * 2.0, 0.0, 1.0) * step(surface.b, 0.5);
	vec3 tile = texture(cloth, UV * threads).rgb;
	vec2 slope = texture(normal, UV).rg * 2.0 - 1.0;
	slope += (tile.rg * 2.0 - 1.0) * weave * 0.8;
	NORMAL_MAP = vec3(slope * 0.5 + 0.5, 1.0);
	ALBEDO = texture(albedo, UV).rgb * mix(1.0, 0.72 + 0.5 * tile.b, weave);
	AO = surface.r;
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = surface.g;
	METALLIC = smoothstep(0.55, 0.95, surface.b);
	SPECULAR = mix(0.5, 0.25, weave);
}
