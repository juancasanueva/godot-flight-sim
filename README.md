# Skyline Flight

An offline-first San Francisco, New York, Paris, Rio de Janeiro and Cape Town flight simulator built with Godot 4.8 Forward+.
Choose a city on the globe to open the live flight screen.

![Golden Gate at sunrise](docs/headlands.png)

## Run

After cloning, import `project.godot` in Godot 4.8, wait for the first asset
import to finish, then press **F5**. This works from the project manager
without a command-line setup. Alternatively, run from the project root:

```sh
godot --headless --import
godot
```

Use a desktop GPU with Forward+ support. The repository includes all 15
aircraft, the carrier, weapons, range targets and scenery. Godot extracts
the textures from the models on first import. You do not need Blender,
the original downloads, a map account or a network connection to play.
See the [model credits and rebuild instructions](models/README.md).

On launch, drag the globe to rotate it and scroll to zoom. Click a marker
or a city card to focus it, then click **Continue** or press **Enter**.
Three cards show at a time: scroll, or press **↑/↓**, for the others. Type in
**Search cities** to filter them by city, region or country.
A ring shows how far loading has come, here and wherever else the game takes a
moment: the hangar, another aircraft, the first look into its cockpit and the start
of a mission.
All five destinations and the picker work offline;
its coastline geometry is adapted from Omarchy Elsewhen's `world.json`.
Click **← Change city** under **Skyline Flight** to return to the globe.
If you're flying, press **Esc** first to pause. Leaving ends the current
flight. The command-line benchmark skips the picker.

Press **I** in flight for the [3D cockpit](flight/cockpit/README.md).
For a guided start at SFO, JFK or CDG, press **Shift+6** and click **BATT**, **AVIO**,
then **START**. Wait for **IDLE**, then click **BRAKE** to release it.
Press **6** instead to skip the checklist.

## New York

Choose **New York → Continue** for a Liberty Island flyby facing Manhattan.
**M** opens the local flight chart: pick a route or click to place your own
start, then press **Enter**. Try **O** for the Hudson and East River tours,
**5** for the Brooklyn Bridge, or **8** for Central Park. Use **M → Tab** for
departures and approaches at [JFK, LaGuardia, Newark, Teterboro and Floyd Bennett Field](scenery/nyc/airports/README.md).
**6 / 7** start on the runway or on final at JFK; **0** starts a rainy arrival at dusk.
Fly over the terminal loop to see the TWA Flight Center, illuminated taxiways
and parked jets at the [mapped JFK gates](scenery/nyc/airports/JFK.md).
Look for the Staten Island ferries, the trains on the elevated lines, the Roosevelt Island
tram, the airship over the East River and, after dark, Times Square.
New York has its own [TOTAL WAR](#total-war), and the [Dogfight](#dogfight) is flown in
every city. The other missions, the carrier and the gunnery range stay in San Francisco.

The [built-in area](scenery/nyc/terrain/README.md) spans about 52 × 45 km, with a higher-resolution inset
over Manhattan. The aerials, elevation, streets, trees, buildings and [Blender
landmarks](models/nyc/README.md) ship with the game. Buildings and traffic are reconstructed, not
photogrammetry or live traffic. **F2 → NYC only** keeps flight offline.
Choose **Cache only** to reuse saved surroundings or **Online** to load
new scenery beyond the bundled area as you fly. This setting is shared by
all five cities, but sightseeing records are separate.

## Paris

Choose **Paris → Continue** for an Eiffel Tower flyby from the Trocadéro side.
**M** opens the chart. Fly down the Champs-Élysées toward the Arc de Triomphe,
follow the Seine past the Louvre and Notre-Dame, or pick the historic axis tour.
Use **M → Tab** for departures and approaches at Charles de Gaulle (LFPG),
Orly (LFPO) and Le Bourget (LFPB). **6 / 7** start on the runway or on final
at CDG. **0** puts you on final in rain at dusk.

[CDG](models/paris/CDG.md) includes its circular Terminal 1, the Terminal 2
concourses and station, Terminal 3, towers and cargo areas. Look for the
yellow taxi lines, numbered stands and boarding bridges. Two staggered
traffic circuits use the outer runways. The layout works offline and the
traffic is simulated, not a live feed. Ground plan © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright).

**F2 → Paris only** uses the [51.5 km square survey](scenery/paris/terrain/README.md)
with IGN aerials, OpenStreetMap streets and buildings, local traffic and trees.
Haussmann blocks have stone façades, balconies, zinc mansards, chimneys and
courtyards, and about 450,000 trees line the avenues and gardens. The Seine runs
between stone quays with moored barges and ten sightseeing boats.
The [Blender models](models/paris/README.md) include 26 landmarks, from the
Grande Arche to the Stade de France, 39 bridge spans and three flyovers.
Look for the Patrouille de France along the historic axis and the balloon over
parc André-Citroën. After dark the Eiffel Tower sweeps its searchlights and
glitters for one minute in every three.
Scenery is reconstructed for flight, not a street-level replica: roofs and
façades are procedural, the river and runways are graded, airport taxiways
are approximate and traffic is simulated.

## Rio de Janeiro

Choose **Rio de Janeiro → Continue** to fly past Christ the Redeemer on
Corcovado. Press **M** for Sugarloaf, the Rio–Niterói Bridge and Copacabana,
or follow the Atlantic coast and Guanabara Bay tours. **M → Tab** offers
departures and approaches at [Galeão, Santos Dumont and Jacarepaguá](scenery/rio/airports/README.md).
Galeão features curved terminals, Pier Sul, a control tower, marked aprons,
passenger bridges and illuminated taxiways, all available offline.
**6 / 7** start on the runway or on final at Galeão. **0** adds rain at dusk.

**F2 → Rio only** uses a [54 km square survey](scenery/rio/terrain/README.md)
with 2026 Sentinel-2 imagery. The [Blender landmarks](models/rio/README.md)
include moving cable cars, bridge traffic and two elevated ramps. Watch for
freighters under the main span and ferries in the bay. Granite domes rise from
the Atlantic forest, favelas climb the hillsides, and parasols fill the sand
beside the mosaic promenades of Copacabana and Ipanema. Look for the Maracanã,
the Sambadrome, the Museum of Tomorrow, the Metropolitan Cathedral, the Arcos da
Lapa, the Niterói museum, the turning Rio Star wheel and the Nilton Santos
Stadium. By day, hang gliders and paragliders circle down from Pedra Bonita to
São Conrado. Most houses outside the centre are generated to fit the mapped
streets, not surveyed. Online, the surrounding 2016 satellite imagery may differ
in color and show older development.

## Cape Town

Choose **Cape Town → Continue** for a pass over DHL Stadium from Table Bay.
Use **M** to visit the Castle of Good Hope, follow the moving cable cars up
Table Mountain, or fly one of two tours along the Atlantic Seaboard and
Table Bay. Freighters, passenger ferries and sailboats use separate circuits.
The [landmark kit](models/cape/README.md) includes the elevated Foreshore
carriageways with moving traffic. Newlands Stadium stands below Devil's Peak,
about 4 km north of the **Kirstenbosch** start. The University of Cape Town's
Upper Campus climbs the slope north-west of the stadium. The working harbour,
the Cape Wheel, the Clock Tower and the silo museum line the waterfront. On fair
afternoons the "tablecloth" cloud pours over Table Mountain.

Cape Town has its own [TOTAL WAR](#total-war).

**M → Tab** offers arrivals and departures at Cape Town International (FACT),
Ysterplaat (FAYP) and two closed fields, [Wingfield and
Youngsfield](scenery/cape/airports/README.md). **6 / 7** take you to the runway
or final approach at FACT. Try **0** for a rainy arrival at dusk.

**F2 → Cape Town only** requires no network. The 48.7 km square survey uses
2026 Sentinel-2 imagery, terrain relief and OpenStreetMap features. Switch to
**Online** for scenery beyond the survey, or use cached tiles on later flights.
The older surrounding imagery can differ in color and development. Buildings
and traffic are reconstructed for the simulator, not a live feed. Where the map
has streets but no footprints, chiefly on the Cape Flats, plausible houses fill
the blocks; they are not surveyed buildings.

## Missions

Click **Missions** on the start screen or press **F3**. **Shift+M** also
opens the board if you have reassigned F3. Choose a briefing with **↑/↓**,
then press **Enter** to launch or open the TOTAL WAR campaign. All six are unlocked.
The Dogfight is available in all five cities, TOTAL WAR in San Francisco, New York
and Cape Town, the others in San Francisco.

| Mission | Objective |
| --- | --- |
| Breakaway | Intercept three drones that turn away from your jet and incoming missiles. Long-range missiles start selected. |
| Iron Valley | Destroy four tanks on land with Mavericks. Wait for **SHOOT**, then tap **Space**. **T** cycles targets. |
| Guardian | Escort the commuter for 60 seconds. Spend at least 40 seconds within 550 m as it turns across the Bay. |
| Ravine Marin | Fly through eight gates in order, crossing each below 120 m above the valley floor. |
| Dogfight | Shoot down as many enemy fighters as you can before they get you. They come in waves, without end. |
| TOTAL WAR | Win a persistent war for San Francisco Bay, New York or Cape Town, one sortie at a time. |

### TOTAL WAR

A war that goes on by its own clock, with or without you. Take every airfield of
the invasion and it is won. Each city has its own war and its own save. See
[how the campaign works](flight/campaign/README.md).

- **San Francisco Bay:** the invasion holds the peninsula from Half Moon Bay to
  South San Francisco, and Marin and Richmond across the water. San Francisco,
  Oakland and Alameda stand. Lose NAS Alameda and the war is over.
- **New York:** the invasion has landed on Coney Island and the Rockaways, and holds
  most of Queens and Brooklyn with Kennedy and LaGuardia. The East River and its
  bridges are the front. Manhattan, the Bronx and New Jersey stand. Lose Newark
  and the war is over.
- **Cape Town:** the invasion has landed on False Bay and Robben Island, and holds the
  Cape Flats with Cape Town International and Youngsfield. The city, the harbour and the
  mountains stand. No radar sees through Table Mountain, so stay low behind it. Lose
  Ysterplaat and the war is over.

Pick the difficulty and the aircraft of your squadron. The campaign opens on the
map: **Space** stops and starts the clock, and **2** to **5** run it at 1x to 120x. The tasking order
lists every flight. Take an open seat, or click **Plan a mission** and choose the
target, the task, the squadron and the route. The route of your flight is amber:
drag its square points to change it, and it climbs over towers and mountains by
itself. **Run to take-off** moves the clock to your flight, and the briefing leads
to the cockpit.

You start on the runway with your wingmen. Follow the gold marker to the target.
To end the sortie, land on any field of ours, or on the carrier in the Bay, and
stop for five seconds. Or press **F3** and **Enter** at any time: the others
bring the jet home. Either way you get a report. **,** sends the wingmen at your
target and **.** calls them back. **Z** selects the weapon that your task came
with: guided bombs for buildings and runways, Mavericks for vehicles, and
radar-homing missiles for air defences. What your order is about is marked in gold and
comes first when you press **T**. On reconnaissance, fly level over the target
below 2,600 m. Air defences see less of you the lower you fly. **R** starts the
sortie again, and **0** to **9**, **O** and **Shift+6** leave it: press the key
twice, because the first time only asks.

**M** in flight opens the map of the war while the flight waits: your jet, the way
ahead, the front, and the units and air defences we know of. Click a point of
the route to fly to it next, or press **Tab**. Drag a square point to move it.
**M** or **Esc** brings you back.

What you destroy stays destroyed until engineers repair it. The war is saved
after every sortie, when you leave the map, and with **Save**.

### Dogfight

Enemy fighters come for you in waves of four, two pairs at a time, until they
shoot you down. Eight seconds after the last one of a wave falls, the next four
come in from 11 km away. Each wave you clear gives you a full load of missiles,
shells, flares and chaff, but the damage to your jet stays. There is no time limit.

Press **Z** on the briefing, or click the switch, for **unlimited ammo**: missiles,
shells, flares and chaff never run out. On a joystick, use the button that changes
the weapon. These fights have best numbers of their own, and earn the same medal.

What counts is how many you shoot down. The best number against each kind of pilot
is saved with every kill and shown on the briefing. Pick the pilots there
with **←/→**: Rookies fly the MiG-29, Veterans the Su-35 and Aces the Su-57.
Clearing the first wave earns the medal: bronze, silver or gold. Better pilots react
sooner, hold harder turns and aim better. All of them turn away when you get behind
them and turn square to your missiles, and they obey the same speed and turn limits
as your jet. In the [realistic flight model](#realistic-flight) they have the limits
of their own type and lose speed in hard turns, like you. The fight starts below the
clouds, and they stay there to keep in sight.

They open fire with cannon at close range and launch missiles once you have
been in their sights for a few seconds. Enemy missiles really fly: they have a
short motor, a turn limit and a seeker, so distance and hard turns work
against them. Hits cost thrust and control. Below 40% the engine catches fire
and keeps burning until you close the throttle for three seconds. At zero you
have seven seconds before the jet explodes: enough to eject.

A pulsed tone means a bandit is locking on; a fast warble means a missile is
in the air, rising in pitch as it closes. **X** releases flares and
**Shift+X** chaff, twelve salvos of each (left and right stick click on a
gamepad). Flares fool heat seekers, the short-range missiles, and work best
with the throttle closed. Chaff fools radar missiles when you cross their path
instead of flying toward or away from them. Bandits defend themselves the same
way. A second missile right behind the first is harder to shake, but you carry only
four of each kind per wave, so save the cannon for the aces.

### Ejection

Hold **Backspace** for a second to eject, in any flight and from any height,
even from a parked jet. On a gamepad, hold both stick clicks. The seat rocket
clears the tail, the parachute opens about two seconds later and the wind
carries you down while the empty jet flies on until it hits something. Drag
with the right mouse button to look around, **P** for a photo and **L** to
replay the escape. In a mission it ends the sortie without a medal; the Dogfight
keeps what you earned until then. Enemy pilots get out of their burning jets too.

### Radio

Wingmen, the AWACS controller, the tower, the landing signal officer of the
carrier and the back seat of a two-seat jet speak to you, with subtitles.
"Break left!" means now. The cockpit says "Pull up!" before you hit the ground.
In a dogfight the controller gives you the bearing and distance of the enemy; in
TOTAL WAR that takes an AWACS flight on station. The towers of all five cities
clear you for take-off and landing. **N** switches the radio off and on. See
[who says what](flight/radio/README.md).

### Combat HUD

Selecting a weapon with **Z** replaces the flight instruments with a combat HUD.
The radar at the lower left covers 8 km ahead: triangles are aircraft and show
where they are heading, squares are surface targets, and anything farther waits
at the rim. In a mission with enemies the radar stays on with weapons safe.
At the lower right are your weapons by name, such as AIM-9X and AIM-120 on the
F-16 or MICA and Meteor on the Rafale, then flares, chaff and damage. Squares
in the sky mark aircraft and hexagons surface targets; the selected one turns
red with a diamond and **SHOOT** when a missile can take it, and stays red while
your missile flies. The whole HUD turns red when an enemy locks on, and chevrons
point to each missile in the air.

### Progress and retries

The briefing lists medal thresholds. The live display shows your objective and
time remaining; the campaign has no limit. **R** retries the sortie. In flight, press it
twice: the first time only asks. Opening the mission board pauses the flight;
**Esc** returns without launching. Changing aircraft restarts the mission.
After the last kill the clock stops and you keep flying until the wreck is down;
then the results appear. After a flight, choose **Retry**, **Missions** or **Free flight**. The game saves
your best bronze, silver or gold medal per mission locally in `user://bay-medals`.
Free flight, sightseeing and the SF Bay range are still available without a timer.

## Graphics benchmark

Press **Shift+F2** on the start screen. In New York, the benchmark visits Brooklyn Bridge, Midtown, clouds and JFK.
In San Francisco, it flies the Golden Gate,
downtown, the cloud deck and a rainy SFO arrival. **Esc** returns to the
start screen. Each pass warms up for 45 frames, then measures 180 frames
at the selected preset and resolution ceiling with adaptive scaling paused.
The results show wall-clock frame times, including any display sync.

For a repeatable command-line run that prints results and exits:

```sh
godot --disable-vsync --fixed-fps 60 --audio-driver Dummy -- --benchmark
```

## Inspect the aircraft

[Hangar 07](docs/hangar.png) · [Wing vapor over the Golden Gate](docs/airflow.png)

Press **Tab** or click **Hangar** before a flight. Drag to orbit, scroll to
zoom, or use **1–4** for the whole aircraft, canopy, landing gear and exhaust.
Press **← / →** or click an aircraft name to switch between the F-16,
[F/A-18F](models/README.md#local-super-hornet),
[F-15EX](models/README.md#local-eagle-ii),
[F-15E](models/README.md#local-strike-eagle),
[F-14](models/README.md#local-tomcat),
[Su-35](models/README.md#local-flanker),
[F-16C Barak II](models/README.md#local-f-16c-barak-ii),
[MiG-29](models/README.md#local-mig-29),
[Su-15TM](models/README.md#local-su-15tm),
[A-10 Thunderbolt II](models/README.md#local-a-10-thunderbolt-ii),
[F-22 Raptor](models/README.md#local-f-22-raptor),
[Su-57 Felon](models/README.md#local-su-57-felon),
[F-35 Lightning II](models/README.md#local-f-35-lightning-ii),
[YF-23 Black Widow II](models/README.md#local-yf-23-black-widow-ii),
[F-4E Kurnass](models/README.md#local-kurnass),
[Saab JAS 39 Gripen](models/README.md#local-saab-jas-39-gripen),
[Eurofighter Typhoon](models/README.md#local-eurofighter-typhoon),
[Dassault Mirage 2000](models/README.md#local-dassault-mirage-2000),
[Dassault Rafale M](models/README.md#local-dassault-rafale-m) and
[MiG-21bis](models/README.md#local-mig-21bis). The hangar skips models
that aren't installed. Your choice lasts until you switch again or restart.

Press **5** for [Loadout](flight/director/README.md#hangar-07) on equipped aircraft.
The **F-22**, **Su-57**, **F-35** and **YF-23** fly clean, without external stores.
On the **Su-15TM**, toggle the wing missiles with **Q** and the gun pods
with **W**. Both pairs come from the aircraft model, so no separate pack
is needed. Press **0** to remove both.

On the Israeli **F-4E Kurnass**, choose one inner pair: **Q** GBU-15
(default), **W** GBU-24 or **E** AGM-62A Walleye I. **R** toggles a
second Walleye pair on the outer pylons independently. **0** clears
all stores but leaves the pylons in place. These choices are visual only.

On the **M-2000 Mirage 2000**, click one of nine stations or use **[** and **]**:
two under each wing, four around the belly and one on the centreline. It
starts with two Magic 2, four MICA and two SAMP Type 25 bombs, and also takes
GBU-12, GBU-24, both JDAM sizes, AGM-65 and a targeting pod where they fit.
**C** empties one station, **0** clears the jet and **R** restores the default.
These choices are visual only.

On the **Rafale M**, click one of ten stations or use **[** and **]**: both
wing tips, two under each wing, two beside the rear fuselage, the centreline
and a pod below the right intake. It starts with four MICA, two Meteor, six
AASM bombs, a drop tank and the targeting pod, and also takes Magic 2, SCALP,
Exocet, GBU-12 and GBU-24 where they fit. **C** empties one station, **0**
clears the jet and **R** restores the default. These choices are visual only.
Its tail hook comes down behind the carrier.

On the **MiG-21bis**, click one of five stations or use **[** and **]**: two
under each wing and one below the fuselage. It starts with pairs of R-60M
outside, two radar guided R-3R inside and a drop tank, and also takes R-3S,
R-13M, rocket pods, S-24 rockets, FAB-250 and FAB-500 bombs where they fit.
**C** empties one station, **0** clears the jet and **R** restores the default.
These choices are visual only. It climbs fast, but turns hard only for a
moment. In TOTAL WAR it carries free falling bombs and S-24 rockets with a
short reach, and nothing against radars.

On the **EF-2000 Typhoon**, click any of the 13 stations or use **[** and **]**.
Only compatible stores appear. **C** empties one station, **0** clears the jet,
and **R** restores the mixed loadout. These choices are visual only.

On the **JAS 39 Gripen**, click one of eight stations or use **[** and **]**.
Choose from the stores shown for that station. **C** empties it, **0** clears
all stations and **R** restores the default loadout. **H** fits an AGM-88 HARM
on an inner pylon as a game-only option. Your choices change the aircraft's
appearance in flight, not the weapons available in training.

With the [A-10 collection](models/README.md#a-10-weapon-collection) installed,
press **5** in the **A-10** hangar. Click any of the 11 pylons or use **[**
and **]** to move across the row. The row matches the nose-on camera.
Pylons **1 and 11** accept only **Q** (two standard AIM-9 Sidewinders).
On **2–10**, choose **W** AGM-65, **E** GBU-12, **R** large JDAM or **A** small
JDAM. **S** empties any selected pylon. **0** clears all; **D** restores the default.

The [US pack](models/README.md#local-us-weapon-pack) adds options for the
F-14 and F-15E and equips the F-16, F/A-18F and F-15EX. The Su-35 and
MiG-29 share the Russian pack.
On the F-16 with [Block 52 pylons](models/README.md#block-52-pylons-and-fuel-tanks),
choose one pair per station. **K** replaces the innermost weapons with
two 370-gallon tanks without changing the other three pairs.
Click to preview optional equipment or press **0** for a clean aircraft.
The selection and each aircraft’s saved **F2** paint survive a restart.

On the F/A-18F, **Y** folds or unfolds the wings. They unfold for departure.
Press **U** to show or hide the pilots in the hangar, **O** to lift the canopy,
**T** to cycle studio lighting or **F** to hide
the interface. **J** saves a clean hangar photo. Press **F** again to return.

Press **V** to walk around the jet at eye level. Move with **WASD**, hold
**Shift** for a faster pace and drag to look around. Press **V** again to orbit.
Watch the mechanic work on the right main wheel. **G** clears or returns
the service crew, boarding ladder and wheel chocks.

From the start screen hangar, **Space** shows the pilots immediately, then
clears the ground crew and cuts to the turbines as they spin up. Press again
to skip. **Esc** cancels. For an immediate flight, use **Space** on the normal start screen.

In flight, **G** starts the [flyby reel](flight/director/README.md).
**Shift+G** cuts to the next shot. **Tab** lets you inspect the aircraft
without losing your position, except in photo mode where it still selects the drone.

Each aircraft has its own cockpit, synthesized engine voice and
departure camera sequence. Press **I** in flight to compare interiors.
Try a bank in wet weather for denser condensation.

## Explore the new scenery

[The cockpit over the Gate](docs/bay-cockpit.png) · [Flying through the lower deck](docs/cloud-deck.png)

- **Bay traffic:** follow the civilian jets over Marin and the peninsula.
  Watch the boat wakes change in a storm, or switch to night to follow
  headlights and reflections along the waterfront.
- **Landmarks:** look for the open diamond at Oracle Park south of the Bay
  Bridge, and the rotunda of the Palace of Fine Arts east of the Presidio.
  [Districts](scenery/buildings/README.md) includes the new courtyards
  and street furniture. In rain, nearby roads reflect pools of light.
- **Clouds:** start above the clouds with **4** and descend through the lower
  layer, or climb into the upper deck. Both buffet the jet, even in fair
  weather. Switch to rain with **B** for a moving weather front. The distant
  ridges are a scenic backdrop, not new surveyed terrain.

- **Golden Gate:** start with **Space**, then press **X** for a ground
  camera. Try **5** for the fog bank or follow the headlands north to see
  the new cliff faces, surf and cypress groves.
- **City:** use **M** to start over the northern waterfront. Explore Coit
  Tower, then head southwest to City Hall and the Victorian rows in Alamo
  Square. The [district guide](scenery/buildings/README.md) lists the locations.
- **SFO:** choose **6** and set the clock to 08:00 with the bracket keys.
  Use **P**, then **Tab** to fly a free camera toward the terminals.
  Look left for arrivals and departures on the parallel runway. At the
  [terminal](scenery/airport/README.md), follow the shuttle buses and
  baggage trains past 54 parked airliners and four moving jet bridges.
  Follow the access road under the vaulted roof to the garage loop, then
  fly north for 17 more aircraft at the maintenance bays. At night, green
  lights trace the mapped taxiways.

[Sunset Relay over Marin](docs/paint.png) · [Flight settings](docs/options.png) · [Rainy approach](docs/glass.png)

## Try the rainy sunset arrival

Press **0** for SFO at dusk. Hold **S** from the start for the assisted
arcade descent. Press **I** to see rain track across the canopy, then **I**
again to watch the wheels throw spray. The score appears on touchdown.
**R** retries the challenge. **K** cycles Balanced → Ultra → Performance.

In rain and storms, wind changes direction over time and with altitude.
On final, the HUD shows which side the crosswind comes **from**. For a
manual landing, point slightly into the wind to stay over the centerline
and straighten just before touchdown. Assistance does this for you.

[Rain on the canopy](docs/rain_glass.png) · [Wet rollout](docs/rollout.png) · [Flight map](docs/tour_map.png) · [Strait circuit](docs/sightseeing.png)

## Fly beyond the bundled area

Press **F2 → Flight & graphics → World scenery → Online → Apply & save**.
Fly east past Oakland or south past SFO. The simulator keeps the selected local region
and loads nearby elevation, aerial photographs, roads and textured buildings as
you fly. Trees fill wooded areas and parks. Cars move along roads, and at dusk
streetlights and vehicle lights come on. Rain adds reflections to the pavement.
No account is needed. Online sends tile coordinates to AWS, OpenFreeMap and
the local imagery provider (EOxCloudless in Rio and Cape Town, IGN in Paris, USGS in the US) and saves up
to 256 MiB in `user://world-v1`. The selection persists between launches.

**Cache only** reuses downloaded scenery, including the data for trees, lights
and traffic, without contacting any service.
If terrain is missing, flight waits rather than letting you fly through a
mountain. Switch to Online to fetch it, or press **R** to restart the route.
The default is offline: **Bay only**, **NYC only**, **Paris only**, **Rio only** or **Cape Town only**.

Outside each bundled region, ground uses procedural colors until imagery arrives or if
it is unavailable. Buildings and roads are visual only, and the flight chart
stays regional. This is a flat map, not a globe.
See [streaming limits and credits](scenery/README.md#world-streaming).

## Settings

Press **F2** or click **Settings** before flying. Use the mouse or ↑/↓ to
select a row, ←/→ to adjust, and **Tab** to change panels. Most changes preview
immediately. **Apply & save** (Enter on the graphics panel) keeps them in
`user://bay-settings.json`. **Esc** cancels, and **Home** previews defaults.

- **Scenery draw distance** extends the current graphics preset's loading range
  for buildings, trees, detailed aerial imagery, roads, traffic and lights.
  Choose **Normal** (default, 1×), **Extended** (1.5×), **Far** (2×) or
  **Extreme** (3×). Like **World scenery**, this takes effect on **Apply & save**.
  Farther views use more memory and can lower FPS. Online mode also downloads
  more tiles. Cache only still uses just the tiles already on disk.
- **3D resolution** sets the upper limit from 60–100%. New profiles target
  **60 FPS** by default. Existing profiles keep their saved target, including
  **Off**. Select 60 in F2 to enable it. Sustained GPU load lowers quality;
  isolated slow frames do not. Resolution recovers before cloud detail.
  The adaptive target trims cloud samples first, then lowers resolution
  if necessary. It is not a frame limiter. The HUD stays at window resolution.
- **Performance overlay** shows FPS, measured viewport GPU time and current
  render scale. A dash means timing is unavailable. Stick sensitivity
  adjusts bank, pitch and yaw without changing keyboard response.
- **Flight controls** defaults to **Rate-based** for keyboard, joystick and
  gamepad. Move the stick farther to roll or pitch faster. Center it to
  stop rotating without leveling the aircraft. Hold **← / →** or **A / D**
  for a full roll. From level flight, hold **↓** to pull through a loop
  or **↑** to push through an outside loop. Tap **↑ / ↓** for fine pitch
  corrections. Release just before the angle you want: rotation eases to a stop,
  then the jet holds its attitude, even inverted. The flight path trails the nose
  slightly, and fast jets need more room to loop. Start high: **4** puts you
  above the clouds. In the cockpit, your view shifts slightly under acceleration.
  Turns build as you roll into a bank. Pitch follows the wings, so in a right bank
  **↓** or pulling back tightens the turn. Use opposite input to level out. Choose **Auto-level**
  to return to level flight on release.
- **Radio** plays the voices with subtitles (default), without them, or not at all.
- **Flight model** chooses between **Arcade** (default) and **Realistic**, also
  in the middle of a flight. See [Realistic flight](#realistic-flight).
- **Mouse Stick** in **F2 → Flight controls** turns the white circle into a
  virtual joystick. Leave it to the right or left to keep turning. Move it
  farther out for a steeper bank, up to climb or down to descend. Bring it
  back to the center of the screen to level out and fly straight. A small dead zone
  makes centering easier.
- **Mouse Aim** points the aircraft toward the white circle. Stop moving
  the mouse and the aircraft finishes the turn, levels its wings and holds
  the selected direction.
- **Mouse sensitivity** adjusts pointer speed for both mouse modes. Hold the
  right mouse button to look around without steering. The arrow keys or
  stick take over temporarily. Hold **S** on approach to engage landing
  assist; move the mouse to steer again.
- **Sun date** changes seasonal lighting in fixed Pacific Standard Time.
  Hold Shift while adjusting to skip 30 days at a time.
- **Aircraft paint** switches between the selected aircraft's original finish,
  Sunset Relay, Blue Comet and Sea Glass.
- **Cinematic focus** selects off, soft or shallow depth of field.
  **Photo resolution** switches between native and 2× width and height.
  The 2× option renders four times as many pixels and uses more GPU memory.
- **Keyboard**: choose a shortcut, press Enter, then a letter, bracket or
  F3–F10. Assigning an occupied key swaps the shortcuts. Navigation, number
  keys, F1, F2 and F11 stay fixed. F1 shows live bindings.
- **Joystick**: shows the stick or gamepad in use as a model that follows it.
  Press a button on the stick to find it on the page. Click it, or press
  **Enter**, and then press the key it should be or pick a function by name.
  Below, choose what each axis does and reverse it if it runs backward. Every
  controller keeps its own layout. **Reset stick** returns to the first one.

### Realistic flight

**F2 → Flight model → Realistic** gives each of the 18 jets its own weight,
wings, engines and limits, close to public figures. An A-10 is slow and turns
tightly low down; an F-22 climbs almost straight up. It works with every control
mode, on the runway, on the carrier, in all missions and in TOTAL WAR.

- **Speed is energy.** Climbs and hard turns cost it, a dive gives it back. The
  engines weaken with height, and each jet stops at its own ceiling, between
  13,700 m and 20,000 m.
- **The wings stall.** Pull too hard or fly too slowly and the jet shakes, a horn
  sounds and, outside the cockpit, **STALL** appears. Ease the stick forward and add power. Jets with
  thrust vectoring, such as the Su-35, still point their nose where you want.
- **Hard turns drain the pilot.** Above about 5 g the view narrows and turns grey,
  then black, and your pull weakens. It comes back when you ease off. Pushing
  hard turns it red.
- **Throttle.** The last fifth is the afterburner. At idle the airbrake opens.
- **The HUD** shows Mach and g beside the airspeed, which is what the gauges of a
  real jet show: high up it reads far less than your speed over the ground.
- **Take-off** needs a pull at rotation speed; then the nose comes up by itself for
  three seconds. On approach, flaps come out by themselves; a hard landing breaks
  the jet. Holding **S** still engages the landing assist, which flares by itself,
  and brakes as hard as the runway that is left asks for.
- **Auto-level and Mouse Aim** keep their hands off a stall: with the stick let go
  the nose drops until the jet has its speed back.
- At Mach 2 you cross the area in about a minute and a half. **TURN BACK** warns
  you before the edge.

Fuel, the weight of the weapons and spins are not simulated. Medals and best
times are shared by both models.

## Controls

Press **F1** outside Settings, or click **Controls** on the start or pause screen,
to see every keyboard, mouse and controller binding. Aircraft motion and
replay playback stop while the guide is open. Press **F1** or **Esc**, or
click **Close**, to return to the previous view.

| Key | Flight control |
| --- | --- |
| X / Shift + X in a Dogfight | Release flares / chaff |
| Hold Backspace | Eject |
| F1 / F2 | Controls guide / settings |
| Shift+F2 | Run the graphics benchmark from the start screen |
| Tab | Hangar (outside photo mode, replay and menus) · **5** opens Loadout when equipment is installed |
| Enter / Esc | Start, pause, resume or retry |
| Space outside flight | Start, resume or retry |
| 1 / 2 / 3 / 4 / 5 | Golden Gate, Downtown, Pacific approach, Above the clouds or Bridge pass |
| 6 / 7 | SFO departure / approach |
| F3 / Shift + M | Mission briefings and medals |
| Shift + 6 | Start cold at SFO, including from the hangar |
| 8 / 9 | Alcatraz / Bay Bridge |
| 0 | Start Rain at dusk, the SFO landing challenge |
| O | Start a sightseeing circuit or switch between the two tours |
| M | Flight map, carrier launches and approaches, records or custom starts; in a TOTAL WAR sortie the map of the war |
| Tab in flight map | Switch between the route list and regional airports |
| K | Cycle graphics presets |
| N | Radio off / on |
| Left / Right or A / D | Bank and turn; F2 changes how release works |
| Down / Up | Pull up / dive |
| Q / E | Turn left / right without banking |
| W / S | Increase / decrease throttle; the bar below speed shows the setting |
| C | Cycle close chase, distant chase and unobstructed forward view |
| V | Toggle a side tracking shot; press again to return to the previous view |
| Z | Cycle guns → short-range missiles → long-range missiles → Maverick → safe |
| T | Cycle visible range targets for the selected weapon |
| Space or left mouse | Hold for gunfire or press once per missile when SHOOT appears |
| Right mouse drag | Look around; release to recenter. In the cockpit the view stays |
| U | Jump to 07:00, noon, 17:30 or 23:00 PST |
| Y | Start or stop the continuous four-minute day/night cycle |
| [ / ] | Step the clock back / forward 15 minutes and stop the cycle |
| B | Switch between fair skies, rain and thunderstorms (flashing lightning) |
| F | Toggle the moving fog bank in the Golden Gate |
| I | Toggle the 3D cockpit; drag the right mouse button to look around |
| Shift + I | Open cockpit switches in flight; click or press 5–8, then Esc to return |
| Shift + N | Toggle night vision in the cockpit |
| Mouse wheel | Cockpit: zoom in to read an instrument, or out; **J** goes back to the usual view |
| J | Cockpit: look forward again and lean in to read the panel; press it again to lean back. After a zoom it only goes back to the usual view |
| - / = | Cockpit: next page of the left / right display (upper / lower in the F-14A, radar scope / warning receiver in the F-4E, both keys for the one scope of the Su-15TM and the MiG-21bis); add Shift to go back |
| G / Shift+G | Toggle the automatic flyby reel / cut to the next shot |
| Comma (,) | Call two AI wingmen and frame the group, or dismiss them |
| Shift + Comma | Switch between delta, line abreast and open wedge |
| Period (.) | Cycle four formation shots, then return to your own view without dismissing the wingmen |
| X | Cycle two fixed spotting cameras and return to flight |
| L / Shift+L | Replay the last 20 seconds / watch automatic highlights; L or Esc returns to flight |
| G in replay | Cycle through round, impact and regular replay cameras |
| J in replay | Export the whole replay or highlights at the selected speed; Esc cancels |
| P | Enter or leave photo mode; Esc also returns |
| Tab in photo mode | Switch between orbit and drone |
| H / F11 | Toggle instruments / fullscreen |
| R | Restart the current route; in flight press it twice, because the first time only asks |

The compass shows heading in degrees. Speed is in knots; altitude is in feet
above sea level. The low-altitude warning uses terrain clearance.

**Runway game:** On route **6**, start and hold **W** and **Down** to accelerate
and lift off. The nose answers the stick as the air speeds up, rises about the
main wheels, and the jet flies off at about 150 to 160 knots. On route **7**, hold **S** from the start to follow the assisted
arcade descent and brake to a stop. Steer or accelerate to cancel assistance.
The field also accepts gentle manual touchdowns. See [SFO](scenery/airport/README.md).

**Flight map:** Use the arrows and Enter to start a route, or click the
undimmed map to place an airborne start. Adjust the heading with the wheel
or left/right. Esc returns without restarting. The [activity guide](flight/activity/README.md)
explains checkpoint tours, scoring and local records.

**Airports:** Press **M**, then **Tab** to fly from Oakland (KOAK),
NAS Alameda (KNGZ, reactivated for the game), Half Moon Bay (KHAF),
San Carlos (KSQL) or San Francisco (KSFO). The cyan fighter on both map
pages shows your position and heading. Click an airport code for departure, or select a departure
or approach with **↑ / ↓** and press **Enter**. Use **W + Down** to take off,
or hold **S** from an approach start to land and brake. **R** retries the
same start. The southern fields depart northward and approach from the north.
All runways accept manual landings; only the SFO challenges award points.

**Weapons practice:** Press **M** and double-click **15 · SF Bay range**.
Every flight starts safe with the sight hidden. Press **Z** to cycle through
guns, short-range missiles, long-range missiles, Maverick and back to safe. Rebind
**Cycle weapons** in **F2 → Keyboard**.

**Air-to-air missiles:** Press **Z** twice from safe for short range (3 km)
or three times for long range (9 km). Steer until the selected drone is
inside the green circle. When the drone is in range, a diamond appears
inside its square and **SHOOT** appears above it. Tap **Space** or **left mouse** once.
The missile follows that drone even if you select another one with **T**. Every tap
sends one more missile, also at a target that already has one on its way.
All aircraft can use practice missiles without changing their hangar loadout.

**Air-to-ground missiles:** Press **Z** four times from safe for the AGM-65
Maverick. Press **T** to cycle between the two tanks and two ships. Bring
the selected target inside the circle and within 6 km. Tap **Space** or
**left mouse** when the diamond and **SHOOT** appear. Press **Z** again for safe.

**Guns:** Hold **Space** or **left mouse** to fire.
The white mouse circle steers the aircraft, not the gun. The green circle shows where a
round fired half a second ago would be now, without random spread. As you
turn, the gun cross marks the barrel direction and the tapered funnel shows
the tracer path. The sight works before you fire.

On the range, a fixed-size green square marks the closest live target in view
and shows its range and bearing. Moving targets also show their heading.
Press **T** to select the next target or **U** to change lighting. A manual lock stays
until the target leaves view or is destroyed. The lock does not aim the gun.

The upper left shows remaining rounds and targets destroyed. Each aircraft
starts with ten belts of ammunition. At zero, the counter turns amber and
the green sight stays visible while armed. **R** restarts the route and
refills the gun. The Su-15TM needs its gun pods fitted.

Use guns on other routes for water, terrain, building and metal impact effects.
Only [range targets](flight/activity/README.md#sf-bay-range) take damage.
Press **L**, then **G** to follow a recorded round at quarter speed; press
**G** again for an impact, then again to return to the replay director.

**Aircraft carrier:** Press **M** and double-click **13 · Carrier launch**
or **14 · Carrier approach** west of the Golden Gate. These arcade routes
work with any aircraft. Select a Hornet, Tomcat or Rafale in the hangar for a naval flight.

- **Launch:** Hold **W** to spool up. The catapult releases at full power
  and lifts the jet off the bow automatically. Press **I** to ride in the cockpit.
- **Recover:** Hold **S** from the approach start for assistance. Steer or
  add power to cancel. For a manual pass, line up with the angled lane,
  level the wings and touch down before the last of the four wires. The
  hook and gear operate automatically. A gentle late touchdown sends you
  around again. Hold **W** after a stop to reset on the catapult.
- **Watch the deck:** The crew signal, elevators carry parked jets and
  cables stretch on capture. Use **L** after a landing to replay the catch.

The [USS Enterprise](models/README.md#carrier-and-deck-kit) stays on station.

**Controller:** Left stick steers, right stick X adjusts yaw and triggers
or shoulders adjust power. A starts or pauses, Back opens the map, the
D-pad selects a route and A launches it. On a joystick, the trigger fires,
button 2 cycles weapons and the POV hat looks around. Release the hat to
recenter; in the cockpit the view stays until you press **J**. **F2 →
Joystick** shows every button and changes what it does. See
[input and audio](flight/pilot/README.md) for the layouts of the CH
Fighterstick and Combatstick, rumble and sound effects.

**Photo mode:** Drag the right mouse button to orbit. The wheel or **+ / −**
changes focal length (15–135 mm). Use **[ / ]** for time, **B** for weather
and **F** for fog. Press **J** to save an overlay-free PNG in the Godot
user-data folder (`user://`, normally `~/.local/share/godot/app_userdata/Bay Flight/`
on Linux; the folder keeps the original title). Changes to time and weather remain after exiting.

**Drone:** In photo mode press **Tab**, then use **W A S D** to move,
**Q / E** to descend or climb and **Shift** to move faster. Right-drag
to look around. The [camera guide](flight/director/README.md) explains
spotting positions and high-resolution capture limits.

**Replay:** Drag the timeline to scrub, tap ←/→ to seek a second,
or use Home/End to jump to either end. Enter pauses or resumes.
↓/↑ changes speed between ¼×, ½× and 1×. **Shift+L** picks highlights automatically and follows them with a moving camera.
Replay rewinds weather, traffic and aircraft effects with the flight. It records
scene state in memory, not video. Photo mode holds the jet but leaves the world moving. Changing routes or
restarting clears the replay.

**Export:** Press **J** during replay to render a silent, overlay-free 30 FPS
Motion JPEG movie to `user://Skyline-*.avi` (the same folder as photos). The
window title shows progress. Keep the window at its current size. **Esc**
cancels the export and returns to the replay. See the [camera guide](flight/director/README.md)
for resolution and size limits.

For a clean profile shot, start route **4**, press **Space**, then **V** and
**H**. Change the sun with **U**. The lighting presets use the same cloud
field for the sky, the view down through gaps, and broad shadows on the
hills and Pacific.

[Downtown in flight](docs/downtown.png) · [Above the clouds](docs/clouds.png)

[Low bridge pass](docs/marine.png) · [City lights](docs/night.png) · [Instrument panel](docs/instruments.png)

[3D cockpit](docs/interior.png) · [Bay Bridge](docs/span.png) · [Thunderstorm](docs/storm.png) · [SFO at night](docs/approach_night.png)

## What is simulated

- [Blender MCP artwork](models/README.md): original unarmed jet and Golden Gate
  Bridge, with a fictional livery.
- [Geographic data and credits](scenery/README.md): Mapzen elevation and USGS
  orthoimagery covering roughly 38.6 × 54.1 km including the southern extension. Landmark silhouettes, windows and rooftops are approximations,
  not current photogrammetry. The [terrain insets](scenery/terrain/README.md)
  add ~1.89 m/texel detail around Marin, the Presidio and downtown; the
  relief inset from southern Marin past Twin Peaks samples at ~3.77 m, with a ~30 m
  grid elsewhere. The [offline Bay](scenery/region/README.md) includes
  343 aerial pages and six insets covering land across the fixed map at
  ~1.89 m/texel up close. It adds 418,032 textured buildings with estimated
  heights, about 8,417 km of roads, moving traffic, night lighting and
  image-derived trees. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  via Geofabrik. Quality controls nearby detail; Ultra keeps up to eight
  local photo pages around the camera. No online cache is required.
- [San Francisco](scenery/sf/README.md): 625,015 mapped buildings and 66
  [Blender landmarks](models/sf/README.md), from Salesforce Tower to Alcatraz.
  Cable cars climb Hyde and California Streets, BART and Caltrain follow
  their mapped lines, and sea lions bask west of Pier 39.
- [Waterfront](scenery/waterfront/README.md): the Bay Bridge, port cranes and
  moving road traffic.
- [Street lights](scenery/lights/README.md) follow DataSF road centerlines.
  At night, floor-by-floor window lights blend into average brightness in the
  distance. The moon, stars, weather presets and illumination are artistic.
- Moving [boats and bridge traffic](scenery/harbor/README.md) are visual only.
  Look for scheduled airliners, helicopters, sailboats and gulls. Wakes
  drift in the current. Reflections use simplified geometry, not a second
  render of the city. Water motion does not change the collision plane.
  The chase camera reacts to speed and bank, with wind noise and fading wingtip vapor.
  Watch the background behind the engines from the side: above 70% throttle
  the reheat wake lengthens and ripples more strongly. The A-10 has only dry exhaust shimmer.
- [Voices](flight/radio/README.md) on the radio: synthetic speech, recorded in advance and
  put together from pieces in flight. No live audio, no network.
- The sky integrates single scattering through exponential molecular and aerosol
  density layers. Two moving cloud decks share a [weather system](sky/README.md) with sun shafts, rain and lightning. A second pass
  shows their tops from altitude. Look away from the low sun during rain
  for a rainbow. Sun direction drives the sky, shadows and
  ocean highlights. The model approximates weather, not live conditions.
- Most flights start airborne. In the default Arcade flight model the simplified
  controls self-level and maintain a minimum speed; the
  [Realistic one](#realistic-flight) computes lift, drag, thrust and weight for
  each jet 120 times a second. The [instrument panel](flight/cockpit/README.md) reflects the
  simulation, not real avionics. Terrain, water, building footprints,
  major waterfront structures, the bridge deck and main towers
  trigger contact; thin cables and trees do not. On a crash, the camera
  pulls back to show fire and smoke on land or spray and foam at sea.
  Press **Space** to retry immediately. Leaving the regional boundary in offline mode
  ends the flight without an explosion. At 5,800 m the aircraft levels off
  automatically in Arcade. You can keep flying, turn or descend, but can't climb higher.

## Verification

The dogfight is covered by `tests/dogfight.gd`, `bandit_flight.gd`, `bandit_weapons.gd`,
`countermeasures.gd`, `combat_hud.gd` and `ejection.gd`, the voices by `radio.gd` and
`radio_war.gd`.

Run `godot --headless --path . -s tests/cape_flight.gd` for Cape Town selection,
map routes, vessel clearance, airport traffic, takeoffs and landings. The
`cape_geo`, `cape_terrain`, `cape_airports`, `cape_fields`, `cape_landmarks`,
`cape_navigation` and `cape_activity` tests in
the same directory check the survey, streaming boundary and local assets.

Run `godot --headless --path . -s tests/rio_flight.gd` for the Rio flight and harbor checks,
`tests/rio_city.gd` for its districts and `tests/rio_landmarks.gd` for its models.
Run `godot --headless --path . -s tests/paris_flight.gd` to exercise city selection,
charted routes, Seine navigation, airport traffic, landings and return to the globe.
The Paris terrain and model guides above cover survey and asset verification.

After import, run `godot --headless -s tests/flight.gd` for motion,
`godot --headless -s tests/flight_model.gd` for the realistic limits of every jet,
`tests/realistic.gd` and `tests/campaign_forces.gd` for that model in the whole game,
`godot --headless -s tests/wind.gd` for cloud turbulence and crosswind landings, and
`godot --headless -s tests/scene.gd` for routes, elevation, camera modes,
lighting, contact and recovery. Run `godot --headless -s tests/buildings.gd`
and `godot --headless -s tests/terrain.gd` for landmark contact and texture
coverage. To capture the rendered views with a GPU:

```sh
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/scene.gd
```

To inspect the new views, use **5** for the low pass, **F** to compare clear
air, or **2** then **U** three times from sunrise for night. Use **I** to see
the gauges.

On Linux, run every headless test with one command, or name the ones you want:

```sh
python3 tests/run.py
python3 tests/run.py viper city_haze
```

It runs as many tests at once as fit in 7 GB of memory and half the processors;
change that with `--memory` (in GB) and `--jobs`. Each test uses its own empty data
folder, so your preferences, records and photos are safe. A test passes when it
exits with 0 and prints no engine error; the log of a failed test is kept and its
path printed. Durations and peak memory are remembered in `.godot/`, so runs after
the first are scheduled better. `python3 tests/offline_runner.py` checks the runner itself.

To run the additional rendered checks and the fixed-route benchmarks:

```sh
# On Linux, isolate preferences, records and test photos from your profile.
export XDG_DATA_HOME="$(mktemp -d)"
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/bay_detail.gd
XDG_DATA_HOME="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/director.gd
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/immersion_flight.gd
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/living.gd
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/pacific.gd
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/showroom.gd
XDG_DATA_HOME="$(mktemp -d)" BAY_TEST_PHOTO=1 godot --fixed-fps 60 --audio-driver Dummy -s tests/cinema.gd
XDG_DATA_HOME="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/export.gd
godot --disable-vsync --fixed-fps 60 --audio-driver Dummy -s tests/flyby.gd
godot --disable-vsync --fixed-fps 60 --audio-driver Dummy -s tests/performance.gd
```

Both benchmarks use a 1280×720 TAA viewport and report wall-clock time per
rendered frame (24 warm-up frames, 150 samples). The Golden Gate pass samples every
18 m; the downtown and SFO passes sample every 13 m. They compare rendering
costs, not real-time simulation of airspeed. The automated photo save check
above uses an empty Linux data folder to avoid counting existing photos.

On a Radeon 860M (Vulkan Forward+, Godot 4.8, Balanced, VSync off,
adaptive scaling off, 100% render scale),
median / 95th-percentile frame times in milliseconds were **11.05 / 12.37**
at the Golden Gate, **11.88 / 13.02** downtown, **7.92 / 8.65** at SFO in
fair weather and **9.07 / 10.84** for Rain at dusk. These are fixed-route
samples, not guaranteed frame rates at other resolutions or presets.

## Release

`tools/release.sh` builds the Mac, Windows and Linux packages from the last commit. It
needs a Mac, the export templates of the same Godot version and 40 GB of free disk space;
`tools/release.sh --help` lists its settings. The Mac app is signed and sent to Apple for
notarization, which takes an App Store Connect API key:

```sh
export ASC_KEY_PATH=/path/to/AuthKey.p8 ASC_KEY_ID=... ASC_ISSUER_ID=...
tools/release.sh
```

Raise `config/version` in `project.godot`, commit it and run the tests first. The packages
go to `build/v<version>/`. Each comes in parts, because the game is larger than the 2 GiB
that GitHub takes per file. The script checks that the parts join, that Gatekeeper opens
the Mac app and that the exported game has everything the project has. It publishes
nothing; do that once you have tried the packages:

```sh
git tag -a v1.2.3 -m "Skyline Flight v1.2.3" && git push origin v1.2.3
gh release create v1.2.3 --draft --verify-tag --title "Skyline Flight v1.2.3" --notes-file notes.md
gh release upload v1.2.3 build/v1.2.3/*
# These have to be the sums in SHA256SUMS.txt.
gh release view v1.2.3 --json assets --jq '.assets[] | "\(.digest)  \(.name)"'
gh release edit v1.2.3 --draft=false --latest
```

Export with the presets in `export_presets.cfg` only. They keep the scripts as text: the
loading screen reads them to know what a city needs, and without them the game starts, but
loads more slowly and without its progress ring.
