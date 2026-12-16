// The same low-frequency cloud shadow that reaches the sea, with smaller
// apertures resolved at the projected altitude of the cloud belly.
float beam(vec3 p, vec3 sun_dir, float time) {
	float gap = cloud_light(p*1000.0,sun_dir,time);
	p += sun_dir*(1.93-p.y)/max(sun_dir.y,0.085);
	p.x += time*0.013;
	float aperture = noise3(p*1.35)*0.63 + noise3(p*2.9)*0.37;
	return smoothstep(0.97,1.04,gap + (aperture-0.58)*0.28);
}
