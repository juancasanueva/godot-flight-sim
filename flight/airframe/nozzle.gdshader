shader_type spatial;
render_mode cull_disabled;

#include "res://flight/airframe/nozzle.gdshaderinc"

uniform sampler2D livery : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color;
uniform float metallic;
uniform float roughness;

void vertex() {
	nozzle(VERTEX, NORMAL, TANGENT, BINORMAL);
}

void fragment() {
	ALBEDO = tint.rgb * texture(livery, UV).rgb;
	METALLIC = metallic;
	ROUGHNESS = roughness;
}
