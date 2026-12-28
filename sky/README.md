# Pacific weather

`weather.gd` owns the sky, fog, precipitation and sun. For a rainbow, select
rain at 07:00 or 17:30 and look away from the sun, just above the horizon.
The fainter secondary bow has reversed colors. Look toward the sun through
thin cloud for a 22° halo.

## Clock and seasons

`set_day(day_of_year)` clamps to 1–365 (default 264, September 21).
`set_hour(decimal_hours)` wraps the clock into [0, 24) in fixed Pacific
Standard Time (UTC−8), without daylight saving. `cycling` advances six
simulated minutes per second, repeating the selected date. The sun uses
the bridge midpoint (37.8199° N, 122.4783° W), seasonal tilt and an
approximate equation of time. This is scenic lighting, not an ephemeris:
the moon follows a mirrored night arc. Use `night_amount` (0–1) for other
lights. `set_sun(degrees, morning, night)` overrides lighting without
changing the clock or date.

## Marine layer and rain

The marine bank flows east between the headlands, spreading out toward
Alcatraz. Wind shear stretches the crests and stronger midday light burns
back the front. Use the low bridge pass at 07:00 to see it roll in.

`set_weather(index)` selects fair (0), rain (1) or thunderstorms (2) independently
of the marine fog toggle. Rain uses a single instanced mesh of world-aligned
streaks below the cloud deck. In thunderstorms, look across the bay at
3–4 km altitude to see towers growing out of the strongest showers. Forks
run both up into the cloud and down toward the surface, lighting the tower
and its rain curtain. A synthesized rumble follows. The first strike is
one second after selection; later strikes are 5.5–11 seconds apart. A
strike favors a wet core in view but can also occur off to the side.

Fly east from the Golden Gate in rain. Look for slanted curtains below
the darker clouds and dry breaks between showers. The front and its cells
travel west with the low deck at 13 m/s. In wet weather, surges also
broaden or narrow the leading edge and weaken the flanks independently
of the saturated center. The simulation clock drives both movement and
shape, so scrubbing replay restores the cloud cover, light and rain.
In cockpit view (`I`), beads stick
to the glass as you turn your head and slide faster at speed.

`local_rain_at` samples the same tilted cells as
`atmosphere/showers.gdshader`, which integrates the curtains out to 12 km
or the first opaque surface. Nearby streaks follow the camera's location;
canopy rain follows the aircraft. Runway wetness still follows the broader
rain band, so the pavement stays wet through a break in the showers.
In chase view, watch for wheel spray during the ground roll.
The wet asphalt shader projects the runway and taxiway lamps onto the
water film instead of rendering a second view of the airport.

## Rendering

The sky and a depth-clipped pass over opaque surfaces share a ray march through two
separately drifting volumes at 1.35–2.9 and 4.1–5.25 km. Fair weather and
rain skip the gap. Thunderstorms spend the same combined sample budget
on one continuous volume from 1.35 to 6.8 km, fading into haze at 16–22 km
range. Convective towers bridge the decks and spread west into an ice cap.
At or below 1.35 km the depth pass is culled. Above that height it draws
clouds on both sides of the far plane so cloud detail and rain ordering
don't change abruptly at the horizon. In fair weather and rain, a narrow
blend below horizontal keeps upward sky rays at half resolution throughout
a climb. Storms keep the full bank in front of the rain.
The sky, ocean and rain follow the camera's fog color as it
enters or leaves a tower. Inside a bank,
samples cluster near the camera so the nearest wisps stay visible on long
horizontal sightlines. Low-deck samples skip fine erosion only where its
maximum contribution would still leave clear air.

Shadow samples spread out toward the sun, weighted by the length of cloud
each sample represents. The additional contact sample at 30 steps or more
shares that weight. Only the shadow ray interpolates the broad cloud cover;
the visible volumes retain their full noise detail. Backlit, translucent
edges catch a silver lining that warms at sunset.

Haze thins rapidly above the marine layer. Land, buildings and water fade toward
the same haze color from 9.5 to 21.5 km in horizontal distance, before
the survey boundary. This leaves nearby terrain clear even at altitude.
Above 5.8 km, which only the realistic flight model reaches, both distances grow
to almost twice that (`horizon_reach`), the haze thins to a band, the sky overhead
darkens and the low deck closes past the flight area, so the end of the survey lies
under a sea of clouds.
Run `godot --display-driver wayland --path . -s tests/horizon.gd` to
check the Paris terrain edge and the cloud transition at the far plane.
Two procedural inland ridges
extend the horizon beyond the terrain. Their summits and sunlit folds
are not surveyed or collidable.
Sunbeams project the moving cloud density at 1.69 and 2.12 km along the
sun direction, including the extra cover over showers. The near fog volume
stops at solid surfaces. The half-resolution sky integrates forward scattering
from 600 m to the cloud base (up to 16 km) with
8–18 samples per ray depending on the current cloud budget. Try looking
west under a broken deck before sunset; fully overcast storms suppress the rays.
For local visibility, the camera samples the same packed noise and deck
profiles on the CPU. Keep `weather.gd`, `cover.gdshaderinc` and
`clouds.gdshaderinc` in sync.

Press `K` to cycle graphics presets. Balanced (default) includes detailed
ambient occlusion, motion blur and lens flare. Ultra increases cloud
samples, rain density, blur samples and shadow range. Performance reduces
cloud, rain and shadow costs and skips ambient occlusion and the lens pass.
All presets retain automatic exposure, altitude haze and runway contact
shading. The screen effects run below the HUD and map.

Balanced and Ultra concentrate the first two sun shadow cascades around
the chase camera and the runway approach. The closest cascade ends at
44 m on Balanced and 42 m on Ultra, even as the last cascade extends
from 2.3 km to 3.2 km. Performance keeps its shorter 1.25 km range.

With an adaptive target in F2, the monitor compares the measured GPU
frame time with the target every half second. Two over-budget windows
reduce cloud samples before reducing resolution. Three windows with
headroom restore resolution first. Performance, Balanced and Ultra allow
12–18, 16–30 and 22–44 low-deck samples respectively. The upper deck
uses about 40% as many. Manual resolution keeps the preset maximum.

On Balanced and Ultra, wave normals also reflect the drifting low cloud
deck and nearby terrain. A short ray trace through the elevation map
samples the aerial photo at the first detected ridge. This works even
when the ridge is off screen, but the trace can miss narrow features.
Bridges, ships and the skyline retain their separate reflection proxies.
Low passes also reflect the visible aircraft, including its bank and
wing sweep in replay. Waves distort a simplified silhouette, not a copy
of the screen or the full livery. It fades out over 100 m of reflected
ray travel on Balanced and 180 m on Ultra. Performance skips the aircraft,
cloud and terrain traces.

Run `godot -s tests/harbor.gd` on a Vulkan display to check the reflected
silhouette and verify that exhaust light only reaches nearby water.

Run `godot --headless -s tests/storm_cells.gd` for thunderhead interiors,
localized lightning and the evolving front. Omit `--headless` on a Vulkan
display to check the day and night horizon below and inside a storm.
Run `godot --headless -s tests/sky_live.gd` for depth-pass culling during replay
and `godot --headless -s tests/fronts.gd` for the front, both cloud decks,
weather replay and adaptive sample limits. Set `BAY_CAPTURE` to an existing
directory and omit `--headless` to save views of the rain curtains, each
cloud deck and the dawn ridges.
After importing, run `godot --headless -s tests/bay_cinema.gd` to check
the terrain grids, elevated traffic, reflected textures and SFO shadow
bindings. Run `godot --headless -s tests/atmosphere.gd` for seasonal
sun angles, marine inflow, shower drift and rainbow conditions.
Run `godot --headless -s tests/weather.gd` for clock, lighting,
precipitation, lightning and reset checks. Run `godot --headless -s tests/immersion.gd`
for the weather, runway and camera integration. On a Vulkan display, use
`BAY_CAPTURE=/tmp/sky.png godot -s tests/sky.gd` for a sky preview, and
`godot --disable-vsync -s tests/flyby.gd` for wall-clock flight timing.
