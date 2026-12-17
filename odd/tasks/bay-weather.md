# Bay weather and atmosphere
Improve visible and flyable weather on feat/bay-weather, base e1505a2. Local work units, ask-on-risk, forecast ~390 authored lines.
Runner: isolated XDG_DATA_HOME, godot --headless -s tests/<name>.gd and fixed-rate Vulkan captures.

## Specs
S1. "Localized rain showers and visible rain curtains." Check drift, dry gaps and visible precipitation.
S2. "Turbulence inside clouds." Check both decks and clear air.
S3. "Dynamic wind and crosswind landings." Check manual drift, assisted approach and ground roll.
S4. "Volumetric sunlight breaking through clouds." Check moving gaps, daytime and night gating in Godot.

## Tasks
T1 S1 delegated, done b5c1246: rain field, shader and tests, independent parallel weather unit.
T2 S2–S3 delegated, done b5c1246: aircraft weather physics, approach and tests, independent parallel flight unit.
T3 S4 inline, done b5c1246: light aperture and rendering.
T4 S1–S4 inline + delegated long suite, done b5c1246: integration, regression suite and captures.

## Log
L1. lets do this one:
### Weather and atmosphere

- Localized rain showers and visible rain curtains.
- Turbulence inside clouds.
- Dynamic wind and crosswind landings.
- Volumetric sunlight breaking through clouds.
L2. Existing rain bands, post-step gusts and near/far shafts are the baseline. Reuse weather drift and packed noise, preserve assisted arrivals.
L3. Rain tests failed on dry gaps and tilted columns, then atmosphere, fronts and weather passed. Kept precipitation_at unchanged for existing road wetness and vapor; local_rain_at drives glass and streaks.
L4. Wind tests failed on fair cloud motion and assisted crab, then passed with wind, runway, immersion, immersion_flight and replay_resume. Wind sampling moved ahead of contact.
L5. Sky_live failed on missing storm binding, then passed. Compared fixed-camera Vulkan scenes to tune near-grid density, distant rays and the shower front.
L6. b5c1246: 350 changed lines, native assessment medium/under_budget. Risk: none. Local rain is additive to the weather API; no change to the broad moisture contract. Runway callers default to zero wind.
L7. All 90 headless tests passed, including separate reruns of hangar_startup and hornet after interruption. showflight warned of two audio objects at exit. Vulkan immersion_flight and fronts passed; inspected curtains, rays and approach HUD. Excluded the two timing benchmarks.
