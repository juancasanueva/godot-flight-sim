# Water and traffic

Start at **5** for the Golden Gate shipping lane or **9** for the Bay
Bridge. Fly low toward downtown around 18:15 to see the skyline in the
water. Use **[** and **]** to step through the evening.

## Ocean

- The camera-centered grid, hulls and both wakes share two crossing
  swells and the same replay clock. Watch the cutters pitch and roll;
  larger ships span several crests and move less. Storms raise the
  swells without adding foam to open water. Shoreline foam advances
  and retreats with the crests. Depth comes from the
  terrain maps, which bottom out at 16 m.
- Two phase-blended noise samples follow a fictional flood current.
  Short bow waves turn with each hull; stern foam follows 48 seconds
  of sampled world positions, including through turns.
- Reflections use the Golden Gate and major Bay Bridge span profiles,
  a skyline projected from the city's building footprints, and moving
  hull proxies. These are approximations, not a second render. Performance
  mode keeps the two freighters but drops smaller hull reflections,
  terrain tracing and crest displacement. Ultra adds fine chop.

## Living bay

Two freighters, four ferries and four sailing cutters follow fictional
circuits. Look for the blue **Marin Star** with stacked containers and
the red **Point Reyes** with four yellow cranes. At night, their deck
lamps light the walkways and the bridge windows glow.

The four **BayLink** passenger ferries have twin blue hulls, red funnels
and an open seating deck aft. Look for their warm cabin windows and red
port and green starboard lights after dark.

Two regional jets bank around Marin and the Peninsula.
Three helicopters orbit the Gate, waterfront and airport.
Six flocks of gulls circle by day outside thunderstorms.

SFO's touch-and-go service runs 06:00–23:00. A second commuter departs
during 07:00–10:00 and 16:00–20:00. A coastal flight crosses the Gate
07:00–21:00. A manual time change seeks through those routes. Time lapse
changes active services without speeding up the planes. A fixed sun
does not freeze traffic.

City cars queue at block ends on alternating 16-second phases. Traffic
thins overnight and the Gate slows at rush hour. At night, freeway lamps
cast amber pools on the elevated decks; rain stretches the pools along
the lanes. Office suites share banks of lights while residential windows
follow a different schedule. Vehicles loop within their
own blocks, not through a simulated road network. All traffic and wildlife
are decorative, not collision objects.

## Check

After import, run from the project root:

```sh
godot --headless -s tests/tides.gd
godot --headless -s tests/city_live.gd
godot --headless -s tests/harbor.gd
godot --headless -s tests/waterfront.gd
godot --headless -s tests/airport.gd
```

Run the harbor and waterfront tests without `--headless` to check rendered
instance transforms and visible car motion.
