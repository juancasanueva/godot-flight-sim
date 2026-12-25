shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Takes the grain out of rays.gdshader's sheet.
uniform sampler2D sharp : filter_nearest, repeat_disable;

void fragment() {
	vec4 sum = vec4(0.0);
	float total = 0.0;
	for (int y = -2; y <= 2; y++) {
		for (int x = -2; x <= 2; x++) {
			float w = (3.0 - abs(float(x))) * (3.0 - abs(float(y)));
			sum += texture(sharp, UV + vec2(float(x), float(y)) / 768.0) * w;
			total += w;
		}
	}
	COLOR = sum / total;
}
