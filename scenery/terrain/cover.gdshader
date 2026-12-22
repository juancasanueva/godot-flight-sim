shader_type spatial;
render_mode cull_disabled, world_vertex_coords;

#include "res://scenery/relief/height.gdshaderinc"
uniform sampler2D marin : filter_linear, repeat_disable;
uniform sampler2D presidio : filter_linear, repeat_disable;
uniform sampler2D micro : filter_linear, repeat_enable;
uniform sampler2D banks : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D shelter : filter_linear, repeat_disable, hint_default_black;
uniform bool stone;
varying vec3 tint;
varying vec2 stone_uv;

void vertex() {
	// Toroidal scatter: each point remains rooted in the same world location
	// until the opposite side of the grid has faded completely out of view.
	vec3 anchor = MODEL_MATRIX[3].xyz;
	vec3 eye = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
	vec2 p = mod(anchor.xz - eye.xz + 200.0, 400.0) - 200.0 + eye.xz;
	vec2 map = p + gate_uv * span;
	float h = elevation(map);
	vec2 tiles = map * 80.0 / span;
	vec2 origin = tiles.y < 41.0 ? vec2(12,28) : vec2(16,42);
	vec2 uv = (tiles - origin) / vec2(16,12);
	vec3 photo = tiles.y < 41.0 ? textureLod(marin,uv,0.0).rgb : textureLod(presidio,uv,0.0).rgb;
	float beach = 1.0 - smoothstep(2.0, 6.0, h);
	float noise = textureLod(micro, p / 93.0, 0.0).b;
	float green = smoothstep(0.01, 0.065, photo.g - max(photo.r * 0.89, photo.b));
	float fade = 1.0 - smoothstep(135.0, 199.0, length(vec3(p.x,h,p.y)-eye));
	if (h < 0.48 || any(lessThan(uv,vec2(0))) || any(greaterThan(uv,vec2(1)))) {
		fade = 0.0;
	}
	// Nothing grows on the quays of the port, nor on the lakes.
	vec2 wide = map / vec2(span, 1.4 * span);
	if (textureLod(shelter, wide, 0.0).r > 0.4 || textureLod(banks, wide, 0.0).r > 0.49) {
		fade = 0.0;
	}
	vec3 local = VERTEX - anchor;
	if (stone) {
		fade *= max(beach, green * smoothstep(0.6,0.82,noise));
		// Skew the silhouette and break the repeated outline of rounded rocks.
		local.x *= 0.65 + noise;
		local.z *= 1.48 - noise;
		local.y *= 0.65 + 0.26 * sin(1.7 * local.x + 2.8 * local.z + 12.0 * noise);
		local.y += 0.23 * (noise - 0.5);
		stone_uv = (p + local.xz + local.y * vec2(0.7, -0.5)) / 9.0;
		tint = mix(vec3(0.092,0.086,0.076), vec3(0.29,0.246,0.206), noise);
	} else {
		fade *= max(green, beach * 0.88) * smoothstep(0.22,0.52,noise);
		// Near the tide line mix spreading succulent rosettes with dune grass.
		float rosette = beach * smoothstep(0.45, 0.64, noise);
		local.xz *= 1.0 + rosette * 1.12;
		local.y *= 1.0 - rosette * 0.52;
		local.x += (0.18 + 0.12 * sin(TIME * 2.9 + p.x + 0.3*p.y)) * max(0.0, local.y);
		tint = mix(vec3(0.10,0.157,0.046),vec3(0.46,0.37,0.15),max(beach,noise * 0.56));
		tint = mix(tint, vec3(0.17,0.27,0.12), rosette);
		tint *= 0.6 + local.y;
		NORMAL = normalize(NORMAL + vec3(0,1.3,0));
	}
	VERTEX = vec3(p.x, h, p.y) + local * fade;
	tint *= COLOR.rgb;
}

void fragment() {
	ALBEDO = tint;
	if (stone) {
		vec3 grit = texture(micro, stone_uv).rgb - 0.5;
		NORMAL = normalize(NORMAL + grit * 0.63);
		ALBEDO *= 0.84 + 1.1 * grit.b;
	}
	ROUGHNESS = 0.97;
}
