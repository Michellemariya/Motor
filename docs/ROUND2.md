# Round 2: trying to break the design
Limits were committed beforehand in [PREREGISTERED.md](PREREGISTERED.md). Simulation and calculation only; nothing has been built.

| ID | Result | Verdict |
|---|---|---|
| A. Does anything beat P16? | Yes. A 3:1 gear stage inside the cartridge needs about 5 W for 60 N, P16 needs 9.4 W | **Fail: P16 is not the best option** |
| B1. Motor model against real motors | Kollmorgen TBM2G-05008: +9 / +14 %. TQ ILM25x04: -20 / -16 % (12 / 18 slots assumed) | **Fail:** uncertainty widened to 0.80-1.25x |
| B2. Screw friction | Published practical coefficient 0.021 gives 66.9 % efficiency, inside the old 60-83 % band | Pass, but nominal was optimistic; range is now 0.010-0.030 |
| B3. Continuous torque | Kollmorgen at stall -1 %. Faulhaber +26 %, maxon +10 %, both rated at high speed | **Fail** on Faulhaber: continuous force cut by 13 % |
| C1. 3D end effects | 3D flux is 99.6 % of 2D (finer axial mesh gives the same) | Pass |
| C2. Latch slip | Latch v1 lost 10.6 % in 1 s in the worst case. Redesigned v2 loses 1.5 % | **v1 failed**, v2 passes |
| C3. Cable past the knuckle | 61.0 N held with 5 % cable loss; 63.4 N in the worst case after 1.8 % slip loss | Pass |
| Final. 60 N in at least 90 % of builds | P16: 85 % | **Fail: 60 N claim withdrawn. P16 is a 57 N design** (10th percentile) |

> The geared option has since had its own full simulation: see [G16.md](G16.md), which replaces the geared figures below. P16 latch runs were repeated with an improved controller; verdicts did not change (v1 latch loses 11.8 %, v2 1.7 % in the worst case, cable worst case holds 64.4 N).

## All technologies in the same space
16 mm x 40.55 mm, 357 N at the rod, 12.5 mm in 0.20 s. Heat is copper loss at nominal values.

| Option | Fits | Force | Speed | Heat to make 60 N | Heat to hold | Push-back mass at tip |
|---|---|---|---|---|---|---|
| P16, gearless + latch | yes | yes | yes | 9.4 W | 0 W | 1.1 kg |
| P16 without latch | yes | yes | yes | 7.4 W | 7.4 W | 1.3 kg |
| **3:1 gear + 0.70 mm screw + latch** | yes | yes | yes | **5.3 W** | **0 W** | 2.3 kg |
| 3:1 gear, no latch | yes | yes | yes | 3.6 W | 3.6 W | 2.8 kg |
| Sliding leadscrew | yes | no | yes | 36-71 W | 0 W | 3.8 kg |
| Electro-hydraulic | barely | marginal | yes | 23 W | 0 W | 1.6 kg |
| Shape-memory wire | no (312 mm of wire) | yes | no | 194 J per close | about 58 W | - |
| Piezo walking drive | no | no (50 N) | no (12-15 mm/s) | - | 0 W | - |
| HASEL | no | no (18-65 N) | yes | - | about 0 W | - |
| Strain-wave gear at the joint | no | no (1.8 of 3.2 N·m) | yes | - | - | - |

How each was judged: P16 has full FEM. Geared, leadscrew and hydraulic rows scale that motor and use standard formulas. Piezo, HASEL and strain-wave rows use published product figures. Shape-memory uses textbook material constants.

Round 1 rejected gears because of tooth strength at the joint. That holds at the joint, but **inside** the cartridge the teeth carry about 2.6 N each at 60 N of tip force, 14 MPa (`sim/r2_gear.py`).

## Corrected force
| | 5th percentile | 10th | Median | 95th | Chance of 60 N |
|---|---|---|---|---|---|
| P16 peak | 54 N | 57 N | 72 N | 95 N | 85 % |
| Geared + latch, peak | 71 N | 74 N | 92 N | 117 N | 100.0 % |
| P16 continuous | 18 N | 20 N | 26 N | 37 N | - |
| Geared + latch, continuous | 24 N | 25 N | 33 N | 45 N | - |

Every sample of both beats the 34 N ILDA result at peak. The ranges sampled are still judgement, now anchored to four commercial motors and one published friction value.

## What this still cannot prove
- Friction of a 3 mm ring-groove screw. No published measurement at this size was found. Starting friction may be double, which would drop breakaway efficiency to about 50 %.
- The geared version has not had its own FEM, finger simulation or CAD.
- P16 reaches its 0.18 s close at the 24 V speed ceiling, so there is no margin. Fewer turns or 36 V would fix it.
- Worst-case demagnetising field in the latch magnet (-41 kA/m) is close to the limit of AlNiCo 5. A higher-coercivity grade needs a stronger pulse.
