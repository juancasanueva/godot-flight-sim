#include "res://scenery/relief/height.gdshaderinc"

uniform float lod_limits[6];
uniform float aircraft_limits[6];
uniform vec4 city_bounds;
uniform sampler2D micro : filter_linear_mipmap_anisotropic, repeat_enable;
#ifndef BAY_GROUND
uniform sampler2D south : filter_linear, repeat_disable;
uniform vec3 aircraft_focus = vec3(100000.0);
uniform float aircraft_scale = 1.0;
#endif

// Coordinates in the lattice measured from the first base texel centre.
float grid_collapse(int i, vec2 point, vec3 camera, vec3 aircraft) {
	vec3 lattice_point = vec3(point.x, 0.0, point.y);
	float dist = distance(lattice_point, camera);
	float jet_dist = distance(lattice_point, aircraft) / aircraft_scale;
	float collapse = smoothstep(0.75 * lod_limits[i], lod_limits[i], dist);
	// Retire a row only once both views have collapsed it (tiles.gd).
	collapse = min(collapse, smoothstep(0.75 * aircraft_limits[i], aircraft_limits[i], jet_dist));
	if (i < 4) {
		// Return to the base spacing at all four inset boundaries.
		float edge = edge_distance(point);
		if (i >= 2) {
			vec2 city_edge = min(point - city_bounds.xy, city_bounds.zw - point);
			edge = max(edge, min(city_edge.x, city_edge.y));
		}
		collapse = max(collapse, 1.0 - smoothstep(0.0, feather, edge));
	}
	return collapse;
}

vec3 relief_normal(vec2 map, float step_m, float weight) {
	vec2 d = vec2(mix(16.0, 2.0, weight) * step_m, 0.0);
	return normalize(vec3(
		elevation(map - d.xy) - elevation(map + d.xy),
		2.0 * d.x,
		elevation(map - d.yx) - elevation(map + d.yx)));
}

float ridge_strength(float steepness, float altitude, float range_m) {
	return smoothstep(0.18, 0.60, steepness) * smoothstep(3.0, 12.0, altitude)
			* (1.0 - smoothstep(260.0, 940.0, range_m));
}

#ifndef BAY_GROUND

float road_node(vec2 map, vec3 camera, bool detail) {
	float y = map.y - span;
	if (y < span / 1280.0) {
		float h = elevation(map);
		if (detail && h > 3.0) {
			vec2 local = map - gate_uv * span;
			float jet_range = distance(vec3(local.x, h, local.y), aircraft_focus) / aircraft_scale;
			float weight = smoothstep(0.0, feather, edge_distance(map));
			float unit = span / 20480.0;
			float range_m = min(length(local + unit * weight - camera.xz), jet_range);
			if (range_m < 940.0) {
				float slope = length(relief_normal(map, unit, weight).xz);
				float rock = textureLod(micro, local.yx / 94.0, 2.0).b - 0.5;
				h += 1.5 * rock * ridge_strength(slope, h, range_m);
			}
		}
		return h;
	}
	vec2 uv = vec2(map.x, y * 1280.0 / float(textureSize(south, 0).y)) / span;
	return dot(textureLod(south, uv, 0.0).rg, vec2(256.0, 1.0)) * (255.0 / 16.0) - 16.0;
}

// Roads need the PlaneMesh triangles, not a bilinear sample between them.
// During a transition the odd row slides towards the preceding even row.
// Evaluate the morph locally so the same strip follows either moving focus.
vec3 road_plane(vec2 p, vec3 camera, bool detail) {
	float unit = span / 20480.0;
	vec2 origin = gate_uv * span - vec2(8.0 * unit);
	vec2 point = p + origin;
	vec2 spacing = vec2(16.0 * unit);
	vec2 corner = floor(point / spacing) * spacing;
	if (point.y < span) {
		vec3 eye = camera;
		eye.xz += origin;
		vec3 aircraft = aircraft_focus;
		aircraft.xz += origin;
		point += vec2(unit * smoothstep(0.0, feather, edge_distance(p + gate_uv * span)));
		float stride = unit;
		float collapse = 0.0;
		for (int i = 0; i < 6; i++) {
			collapse = grid_collapse(i, point, eye, aircraft);
			if (collapse < 1.0) {
				break;
			}
			stride *= 2.0;
			collapse = 0.0;
		}
		vec2 parent = floor(point / (2.0 * stride)) * (2.0 * stride);
		float split = stride * (1.0 - collapse);
		vec2 odd = step(vec2(split), point - parent);
		corner = parent + odd * split;
		spacing = mix(vec2(split), vec2(2.0 * stride - split), odd);
	}
	vec2 f = (point - corner) / spacing;
	if (f.x + f.y > 1.0) {
		f = 1.0 - f;
		corner += spacing;
		spacing = -spacing;
	}
	corner += p + gate_uv * span - point;
	float a = road_node(corner, camera, detail);
	float b = road_node(corner + vec2(spacing.x, 0.0), camera, detail);
	float c = road_node(corner + vec2(0.0, spacing.y), camera, detail);
	vec2 delta = vec2(b, c) - a;
	return vec3(delta / spacing, max(0.0, a + dot(f, delta)));
}

float road_height(vec2 p, vec3 camera) {
	return road_plane(p, camera, false).z;
}

// A wide road triangle can straddle a convex terrain crease even when
// all three corners sit on the right plane. Intersect the view ray with
// that plane for just the buried part, keeping ordinary scene occlusion.
float pavement_depth(vec4 surface, vec3 camera, mat4 inv_view, mat4 projection,
		vec3 vertex, vec3 view, float depth) {
	vec3 plane = road_plane(surface.xz, camera, true);
	float gap = plane.z + surface.w - surface.y;
	if (gap <= 0.0) {
		return depth;
	}
	if (projection[3].w == 1.0) {
		view = vec3(0.0, 0.0, 1.0);
	}
	vec3 ray = mat3(inv_view) * view;
	float approach = ray.y - dot(ray.xz, plane.xy);
	float shift = gap / max(0.2, approach);
	vec4 clip = projection * vec4(vertex + view * shift, 1.0);
	return clip.z / clip.w;
}
#endif
