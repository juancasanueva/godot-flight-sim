# Cockpit systems · feat/cockpit-systems
Upgrade the 15 playable cockpits; Godot 4.8 headless checks and rendered views.
Delivery: ask-on-risk, ~1500 authored lines forecast; local work units only.
## Specs
S1 "Aircraft-specific, high-detail 3D interiors." Inspect aircraft, test mounted details per jet. Assumption: artist-designed, not replicas.
S2 "Functional radar displays and navigation maps." Test live contacts and map motion.
S3 "Working mirrors and warning lights." Test rear views and state-driven annunciators.
S4 "Interactive switches and startup procedures." Test clickable switches and optional guided startup; keep quick flights.
S5 "Night cockpit illumination and night vision." Test illumination and cockpit-only NV.
## Tasks
T1 S1 delegated, done (2493458): aircraft-specific 3D details. Risk: none.
T2 S2/S3 delegated, done (34cd2a4): atlas avionics and warning lights. Risk: none.
T3 S3/S5 delegated, done (ba0649b): rear-view optics and night lighting. Risk: none.
T4 S2/S3/S4/S5 inline, done (f5fcc59): interactive cockpit, optional startup, wiring, controls, help and integration. Risk: item 3 (shared input and view management).
T5 S1–S5 inline seam + delegated suite and independent item 3 verification, passed (f5fcc59); high_risk review approved and acknowledged.
## Log
L1 lets do this one:
## More realistic cockpits

- Aircraft-specific, high-detail 3D interiors.
- Functional radar displays and navigation maps.
- Working mirrors and warning lights.
- Interactive switches and startup procedures.
- Night cockpit illumination and night vision.
L2 Base ec631d8. T1–3 are independent multi-file units on disjoint surfaces, launched together. Parent owns connection to the live flight and startup state. Existing atlas and scene are retained.
L3 T1 2493458: RED then GREEN, parent rerun passed. Assessment medium under_budget.
L4 T2 34cd2a4: RED then GREEN, parent rerun passed. Assessment medium under_budget.
L5 T3 ba0649b: RED then GREEN, parent rerun passed. Assessment medium under_budget.
L6 T4: RED missing Shift+6 parked cockpit, then GREEN mouse and keyboard checklist from runway and hangar. Headless cockpit_systems, cockpit, cockpit_kit, cockpit_avionics, cockpit_optics, controls, settings, mouse_aim all passed. Vulkan cockpit_systems and cockpit_optics passed; inspected cold start, range and night renders. Keep input integration, tests and instructions together for a runnable change.
L7 T5: independent verification met S1–S5, with baseline and current viewport probes; 66/66 relevant headless scripts passed. Parent reran independent probes and added the Mouse Aim/NV hangar cases to cockpit_systems, passed headless and Vulkan. Prior 3 commits under_budget; item 3 escalated for integration.
L8 T4/T5 f5fcc59: 1,405 changed lines including tests and task log across four commits. Review due: high_risk (item 3).
L9 Review granted (1). Readability and reliability approved; acknowledgement consumed. No blockers. Follow-ups: use the installed optics instance in the pixel test instead of mounting a second one; clarify in-flight keys 5–8 in F1 (1–4 are startup only).
