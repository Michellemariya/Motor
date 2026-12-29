# Round 2: limits fixed before running
Committed before any round-2 result existed. Results go in `ROUND2.md`; this file is not edited afterwards.

**Common envelope for every technology:** 16 mm OD x 40.6 mm (8.15 cm3). **Common duty:** 357 N at the output rod (60 N pinch), 12.5 mm stroke in 0.20 s, winding/material limit as appropriate, 35 C ambient, 24 K/W case to ambient.

| ID | Question | Pass | Fail means |
|---|---|---|---|
| A | Does any other technology meet force and speed in the envelope with less heat than P16? | None does | P16 is not the best option; say so and name the winner |
| B1 | Motor model against published motors, no tuning | derated prediction within +/-15 % | Widen the torque uncertainty and redo the 97 % figure |
| B2 | Screw efficiency model against published measurements, friction 0.006-0.020 | measured value inside the predicted band | Replace the friction range with one that covers the data, redo all force numbers |
| B3 | Heat model against datasheet continuous torque | within +/-15 % | Re-rate continuous force |
| C1 | 3D magnetic end effects | 3D flux / 2D flux >= 0.873 (the derating in use) | Lower the derating, redo all force numbers |
| C2 | Latch with real friction slip and switching time | tip force loss < 5 % at 60 N over 1 s, worst-case friction 0.20 and gap 0.05 mm | Latch redesign or lower rated hold |
| C3 | PIP force carried past the MCP joint by a cable | still >= 60 N peak in pinch | Report the lower force |
| Final | Monte-Carlo with all corrections | P(>= 60 N) >= 90 % | 60 N claim withdrawn and replaced by the 10th-percentile force |
