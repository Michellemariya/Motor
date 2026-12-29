# Screw friction test plan
**Question:** is the friction of G16's 3 mm roller screw low enough? Nothing has been built or measured yet. The decision limits below were fixed before any test.

## Decision limits
| Measured friction coefficient (running, worst of 3 screws) | Decision | What G16 can then do (force 9 in 10 builds reach) |
|---|---|---|
| 0.0275 or less | **Go**: build G16 | 75 N or more |
| 0.0275 to 0.053 | **Derate**: build, but quote the lower force | 60 to 75 N |
| Above 0.053 | **Stop**: change the screw first | Under 60 N |

The simulations assume 0.021. Limits come from the G16 force model with friction fixed at each value (`python test_plan/screw_test.py plan`).

## Rig
![rig](../results/fig/screw_rig.png)

A motor turns the nut and the screw lifts a real weight. An arm stops the screw turning, and a load cell measures the push on that arm. Lifting and lowering the same weight separates friction from useful work, and keeps the thrust bearing's friction out of the result.

With T the arm torque, F the weight and d = 3 mm: `friction = (T_up - T_down) / (F d)` and `lead = pi (T_up + T_down) / F`. The script uses the slope over all weights, which also removes zero offset and constant drag.

**Can it measure well enough?** In 400 simulated runs per friction value, with 0.3 % arm length, 0.5 % weight, 0.2 % load-cell gain and 1.5 % torque ripple, the error was about +/-0.001. The limits are 0.026 apart, so yes.

## Parts
| Part | Requirement |
|---|---|
| Test screws, 3 identical sets (screw, nut, 7 rollers) | G16 geometry: 3 mm screw, 1.053 mm pitch, 7 rollers of 1.5 mm, 10.2 mm nut, roller flank radius 3 mm, hardened. Screw at least 90 mm long. **Custom made** |
| Practice screw | Any stock miniature ball screw, about 4 mm x 1 mm lead. Stay below its load rating |
| Load cell and amplifier | 500 g, must read both directions, 0.1 g steps |
| Weights | 48 kg total, each weighed to 0.5 % |
| Geared motor | 60 rpm at the nut, at least 0.3 N m |
| Thrust bearing, belt, frame | Bearing rated 1,000 N or more; frame must not visibly bend at 48 kg |
| Dial gauge or caliper | 0.02 mm, to check travel |
| Grease | Same grease intended for G16; record the name |

The custom screws are the main cost. Get at least two quotes; no prices are given here because none have been obtained.

## Steps
1. **Check the load cell.** Hang 50, 100 and 200 g on it. Continue only if each reads within 1 %.
2. **Practise with the ball screw.** Run steps 4 to 6 at up to 10 kg, within its rating, and analyse with its own size (`d=4 l=1`). Continue only if the measured lead is within 3 % of its datasheet.
3. **Check travel of the test screw.** Turn the nut 20 turns at 5 kg. Expected travel is 14.04 mm. More than 3 % off means the rollers are slipping: record it.
4. **Run in.** 200 full strokes at 10 kg, clean, re-grease.
5. **Measure.** At 0, 5, 10, 20, 36 and 48 kg: average the reading while lifting, then while lowering, three times each. The 0.35 kg hanger stays on throughout; if yours differs, that is fine.
6. **Measure starting friction.** At each weight, stop for 60 s and record the peak reading as it starts to lift.
7. **Wear.** On one screw, 5,000 strokes at 36 kg, then repeat step 5. Photograph the grooves before and after.
8. **Repeat** steps 3 to 6 for the other two screws.

48 kg on the screw matches a 79 N fingertip force; 36 kg matches 60 N.

## Expected load-cell reading (g), lifting / lowering
| Weight | Friction 0.010 | 0.021 (assumed) | 0.040 |
|---|---|---|---|
| 5 kg | 14 / 10 | 15 / 9 | 18 / 6 |
| 20 kg | 52 / 39 | 58 / 33 | 70 / 21 |
| 48 kg | 123 / 94 | 139 / 78 | 166 / 50 |

If lowering reads below zero, friction is above about 0.075 and the screw is self-locking.

## Also a fail
- Lead more than 3 % from 0.702 mm.
- Friction up by more than 25 % after the wear test, or visible pitting.
- Starting friction above 0.053: the finger could stall below 60 N.

## Analyse
Put readings in a CSV laid out like [`example.csv`](../test_plan/example.csv) (made-up numbers), then:
```bash
python test_plan/screw_test.py analyse data.csv
```

## Safety
- Keep the wood block under the weights with less than 25 mm gap. Assume the screw can snap.
- Never put hands or feet under the weights. Wear eye protection: hardened parts can shatter.
- Keep fingers and hair away from the belt.

## What this will not tell you
Friction at full closing speed (nut near 10,000 rpm), gear losses, or motor torque. Those need the full prototype.
