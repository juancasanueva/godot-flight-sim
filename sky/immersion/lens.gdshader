shader_type canvas_item;
render_mode unshaded, blend_disabled;
uniform sampler2D frame : hint_screen_texture, repeat_disable, filter_linear;
uniform vec2 pan;
uniform float rush;
uniform int taps;
uniform float glint;
uniform vec2 source;

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 off = uv-0.5;
	vec2 smear = pan + off*rush*dot(off,off)*2.1;
	vec3 scene = textureLod(frame,uv,0.0).rgb;
	if (dot(smear,smear) > 0.0000002) {
		for (int i = 1; i < taps; i++) {
			scene += textureLod(frame,uv - smear*float(i)/float(taps),0.0).rgb;
		}
		scene /= float(taps);
	}
	if (glint > 0.0 && max(abs(source.x-0.5),abs(source.y-0.5)) < 0.5) {
		// Meter the disc itself so terrain and the cloud layer occult the lens ghosts.
		vec3 sample_light = textureLod(frame,source,0.0).rgb;
		float strength = glint*smoothstep(0.76,0.97,min(sample_light.r,sample_light.g));
		vec2 aspect = vec2(SCREEN_PIXEL_SIZE.y/SCREEN_PIXEL_SIZE.x,1.0);
		vec2 axis = (source-0.5)*aspect;
		vec2 d = off*aspect-axis;
		float streak = exp(-abs(d.y)*260.0 - abs(d.x)*5.5);
		float ring = length(off*aspect+axis*0.72);
		float halo = exp(-abs(ring-0.091)*130.0);
		float ghost = 1.0-smoothstep(0.021,0.031,length(off*aspect+axis*1.21));
		scene += strength*(vec3(0.98,0.58,0.29)*streak*0.25
			+ vec3(0.27,0.77,0.94)*(ghost*0.07+halo*0.048));
	}
	COLOR = vec4(scene,1.0);
}
