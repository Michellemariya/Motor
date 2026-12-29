# Low-cost actuator: limits fixed before simulating
Layout: one actuator per finger, middle joint linked to the knuckle (ratio 95/85), two for the thumb, so 6 per hand. Stock parts only.

| ID | Check | Limit |
|---|---|---|
| L1 | Size | 18 mm diameter or less, 70 mm long or less, 6 fit in a 90 x 100 x 35 mm palm without overlap |
| L2 | Peak fingertip force in the pinch pose | 30 N or more in 95 % of simulated builds |
| L3 | Full close, to 95 % | 0.6 s or less, nominal |
| L4 | Holding 30 N | 1 W or less, worst-case friction |
| L5 | Gearbox at 30 N | below its published peak torque; motor side 20,000 rpm or less (own limit, none published) |
| L6 | Heat | below 100 C winding, gripping 30 N every 3 s, 40 C room |
| L7 | Parts per actuator | $60 or less from prices found |
| L8 | Cross-check | MuJoCo force within 5 % of a separate hand formula |

Uncertainty ranges: motor torque 0.65-1.0 of the published value, screw friction 0.10-0.20, gearbox efficiency 0.70-0.88, linkage and thrust bearing 0.85-0.95.
