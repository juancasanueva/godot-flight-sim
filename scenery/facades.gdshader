shader_type spatial;

#include "res://sky/horizon.gdshaderinc"

// UV contains height above the local ground and building height, in metres.
// Vertex color stores linear paint and a stable, per-building style selector.
uniform float night = 0.0;
uniform float hour = 23.0;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float noise_cell(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	vec3 face = abs(mat3(INV_VIEW_MATRIX) * NORMAL);
	float style = COLOR.a;
	float landmark = step(0.99, style);
	float crown = step(0.96, style) - landmark;
	float office = max(landmark, smoothstep(19.0, 50.0, UV.y));
	float curtain = smoothstep(0.24, 0.78, style) * office;
	float shade = mix(0.51, 1.0, smoothstep(0.0, UV.y * 0.85, UV.x));
	shade = mix(shade, 0.96, landmark);
	float span = face.x > face.z ? world.z : world.x;
	float floor_y = mix(UV.x, world.y, landmark);
	vec2 cells = vec2(span, floor_y) / mix(vec2(3.1, 3.2), vec2(2.35, 3.85), office);
	vec2 inset = abs(fract(cells) - 0.5);
	vec2 edge = mix(vec2(0.24, 0.28), vec2(0.39, 0.32), office);
	edge = mix(edge, vec2(0.475, 0.43), curtain);
	edge.x += 0.045 * sin(style * 37.0) * (1.0 - curtain);
	edge.y += 0.034 * cos(style * 29.0) * office;
	vec2 pane = 1.0 - smoothstep(edge - 0.04, edge + 0.04, inset);
	// Vertical mullions disappear before horizontal floors on receding facades.
	// Filter each direction independently to retain the readable bands.
	vec2 keep = 1.0 - smoothstep(vec2(0.22), vec2(0.87), fwidth(cells));
	vec2 glazing = mix(2.0 * edge, pane, keep);
	float detail = min(keep.x, keep.y);
	float windows = glazing.x * glazing.y;
	windows *= step(0.005, style) * (1.0 - crown);
	float blinds = noise_cell(floor(cells) + 71.0 * style);
	float lit = smoothstep(0.986, 0.998, blinds) * detail;
	vec3 glass = mix(vec3(0.045, 0.055, 0.068), vec3(0.055, 0.125, 0.18), curtain);
	glass *= 1.0 + detail * (blinds - 0.5) * 0.63;
	// Recessed reveals, split sashes and partially drawn Venetian blinds.
	// Fade sub-pane details before they break up into moire at altitude.
	float near_view = 1.0 - smoothstep(0.02, 0.12, length(fwidth(cells)));
	if (near_view > 0.0) {
		vec2 sill = edge - inset;
		float shade_line = smoothstep(0.0, 0.06, min(sill.x, sill.y));
		float screen = step(0.58, blinds) * step(fract(cells.y), 1.42 - blinds);
		vec3 blind = vec3(0.31,0.28,0.22) * (0.9 + 0.1 * cos(cells.y * 96.0));
		float sash = 1.0 - smoothstep(0.009,0.022,min(inset.x,inset.y));
		vec3 pane_color = mix(glass, blind, screen * 0.53);
		pane_color = mix(pane_color, COLOR.rgb * 0.86, sash * (1.0 - curtain));
		glass = mix(glass, pane_color * (0.46 + 0.54*shade_line), near_view);
	}
	vec3 wall = mix(COLOR.rgb, glass, windows) * shade;
	// Narrow roof fascia and bands under the slab edges.
	wall *= 1.0 - 0.28 * keep.y * step(0.421, inset.y);
	float ribs = smoothstep(0.4,0.48,abs(fract(span / 7.5) - 0.5));
	wall *= 1.0 - 0.22 * ribs * office * (1.0 - smoothstep(1.7,5.4,fwidth(span)));
	wall += vec3(0.008,0.026,0.053) * curtain * shade * windows;
	wall = mix(wall, COLOR.rgb, 0.6 * (1.0 - smoothstep(0.25, 0.95, UV.y - UV.x)));

	// Service plant, steel trusses and the translucent tower crowns use no glazing.
	wall = mix(COLOR.rgb, wall, step(0.005, style));
	float louver = 0.69 + 0.24 * detail * cos(world.y * 4.6);
	wall = mix(wall, COLOR.rgb * louver, crown);
	float roof = smoothstep(0.65, 0.9, face.y);
	vec2 panels = world.xz / 5.5;
	vec2 seam = abs(fract(panels) - 0.5);
	float sheets = noise_cell(floor(panels));
	float close_range = 1.0 - smoothstep(0.12, 0.52, length(fwidth(panels)));
	float grooves = smoothstep(0.45, 0.5, max(seam.x, seam.y));
	vec3 tar = mix(vec3(0.145, 0.14, 0.13), COLOR.rgb * 0.91, style);
	tar *= 1.0 + close_range * ((sheets - 0.5) * 0.11 - grooves * 0.19);
	tar = mix(COLOR.rgb, tar, step(0.005, style));
	ALBEDO = mix(wall, tar, roof);
	float spec = windows * (1.0 - roof);
	EMISSION = vec3(0.53, 0.31, 0.16) * lit * spec;
	if (night > 0.0 || (hour >= 16.0 && hour < 18.0)) {
		// Cleaning crews leave the offices while apartment lights come on.
		// Stable thresholds keep the same rooms lit during camera motion.
		float tenant = noise_cell(vec2(style*44.0,3.0));
		float evening = hour < 6.0 ? 1.0 : smoothstep(16.0,19.5,hour);
		float late = hour < 6.0 ? 1.0 : smoothstep(19.0,23.8,hour);
		float arrival = smoothstep(tenant*0.68, tenant*0.68+0.32, evening);
		float occupancy = mix(0.18 + 0.37*arrival, 0.78 - 0.34*evening, office);
		occupancy *= 1.0 - late*(0.39 + 0.39*office);
		float illumination = max(night, 0.42*arrival*step(16.0,hour));
		// Blend to area-averaged light once individual windows are subpixel.
		float occupied = occupancy*(0.66 + 0.62*tenant);
		// Adjacent bays share an office tenant. Keep variation between
		// desks, then average the larger suites separately at altitude.
		vec2 suite = vec2(cells.x / 5.0, cells.y);
		float lease = noise_cell(floor(suite) + 157.0 * style);
		float row = smoothstep(0.94-occupied,1.06-occupied,lease);
		float suite_detail = min(keep.y, 1.0 - smoothstep(0.2,0.87,fwidth(suite.x)));
		float individual = smoothstep(0.98-occupied,1.02-occupied,blinds);
		float rooms = mix(occupied*0.52,individual,detail);
		rooms = mix(rooms, row*(0.69 + detail*0.52*blinds),0.72*office*suite_detail);
		vec3 light = mix(vec3(1.8,0.83,0.29),vec3(0.69,1.09,1.56),
			smoothstep(0.58,0.84,style + detail*blinds*0.23));
		EMISSION = mix(EMISSION, light * rooms * spec * (0.27+0.9*office), illumination);
		EMISSION += vec3(0.43,0.78,1.5) * crown * louver * (1.0-roof) * night;
		// Light reflected from the street, strongest at shopfront height.
		float spill = 1.0 - smoothstep(1.0, 15.0, UV.x);
		EMISSION += vec3(0.098,0.044,0.014) * spill * spill * night *
				(1.0-roof) * (1.0-landmark) * (0.5 + tenant);
	}
	// The environment supplies reflections; vary the sky tint at grazing angles.
	float fresnel = pow(1.0 - clamp(dot(NORMAL,VIEW),0.0,1.0), 4.0);
	ALBEDO += vec3(0.09,0.14,0.18) * fresnel * spec;
	// Bow each curtain-wall pane slightly between its mullions. Reflections
	// follow the view while the pane boundaries stay fixed on the building.
	vec3 up = mat3(VIEW_MATRIX) * vec3(0.0,1.0,0.0);
	vec3 tangent = cross(up, NORMAL);
	vec2 bend = (fract(cells) - 0.5) * (0.06 + 0.09 * blinds);
	NORMAL = normalize(NORMAL + (tangent*bend.x + up*bend.y) * curtain * spec * detail);
	ROUGHNESS = mix(0.85, 0.22 - 0.12 * curtain + (blinds-0.5)*0.07*detail, spec);
	METALLIC = spec * (0.23 + 0.41 * curtain);
	haze_land(distance(world.xz, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
