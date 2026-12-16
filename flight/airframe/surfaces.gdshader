shader_type spatial;
#include "res://flight/airframe/surfaces.gdshaderinc"
uniform vec4 tint : source_color;

void vertex() {
	deflect(VERTEX, NORMAL, TANGENT, BINORMAL);
}

void fragment() {
	ALBEDO = tint.rgb;
	METALLIC = 0.1;
	ROUGHNESS = 0.45;
}
