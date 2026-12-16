# Pacific weather

`weather.gd` owns the sky, fog, precipitation and sun. Call `set_hour(decimal_hours)`
to wrap the local clock into [0, 24); `cycling` advances it by six simulated minutes
per second. The sun and moon trace opposite paths over the same semicircle,
meeting at the horizon at 06:00 and 18:00. Use `night_amount` (0–1) for
other lights. `set_sun(degrees, morning, night)` is still available for manual
lighting; it does not change the clock.

`set_weather(index)` selects fair (0), rain (1) or thunderstorms (2) independently
of the marine fog toggle. Rain uses a single instanced mesh of world-aligned
streaks below the cloud deck. In storms, a forked discharge illuminates a
nearby patch of the clouds and changes the light on the scene; a synthesized
rumble follows. The first strike is one second after selection.

Rain bands move with the low deck. They drive gusts, turbulence, runway
wetness and precipitation; fair weather restores still air. In cockpit view
(`I`), beads stick to the glass as you turn your head and slide faster at
speed. In the chase view, watch for wheel spray during the ground roll.
The wet asphalt shader projects the runway and taxiway lamps onto the
water film instead of rendering a second view of the airport.

The sky and the transparent cloud-top surface share a ray march through two
separately drifting volumes at 1.35–2.9 and 4.1–5.25 km. The clear gap takes
no samples. Sunbeams use the same moving shadow field as the ocean and
terrain. A fog volume handles the first 4.1 km and occlusion by nearby
geometry; the half-resolution sky integrates the more distant shafts.
For local visibility, the camera samples the same packed noise and deck
profiles on the CPU. Keep `weather.gd` and `clouds.gdshaderinc` in sync.

Press `K` to cycle graphics presets. Balanced (default) includes detailed
ambient occlusion, motion blur and lens flare. Ultra increases cloud
samples, rain density, blur samples and shadow range. Performance reduces
cloud, rain and shadow costs and skips ambient occlusion and the lens pass.
All presets retain automatic exposure, altitude haze and runway contact
shading. The screen effects run below the HUD and map.

After importing, run `godot --headless -s tests/weather.gd` for clock, lighting,
precipitation, lightning and reset checks. Run `godot --headless -s tests/immersion.gd`
for the weather, runway and camera integration. On a Vulkan display, use
`BAY_CAPTURE=/tmp/sky.png godot -s tests/sky.gd` for a sky preview, and
`godot --disable-vsync -s tests/flyby.gd` for wall-clock flight timing.
