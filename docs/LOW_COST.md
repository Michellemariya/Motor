# Low-cost direction (options, nothing simulated yet)
**Constraint, 29 Dec 2026:** cost is a major limit. G16 needs custom ground parts, so it is on hold as a research design. Do not order the test screws.

Hand calculations in the pinch pose, using this project's finger model. Peak force uses half of the motor's stall torque.

| Option | Where it fits | Peak tip force | Closing time | Motor price found |
|---|---|---|---|---|
| Small gearmotor 100:1 + stock M3 screw, bronze nut | Palm | about 34 N | about 6 s | $26 for a sister model |
| Same, 30:1 | Palm | about 10 N | about 1.7 s | not found |
| 12 V bus servo, 30 kg cm, tendon, one per joint | Forearm | about 28 N before tendon friction | not checked | $26-35 |
| 7.4 V bus servo, 19.5 kg cm, tendon, one per joint | Forearm | about 18 N before tendon friction | not checked | $18 |

Assumptions: screw friction 0.15 (25 % efficiency); 100:1 torque and speed doubled from published 6 V values to 12 V; 16 mm stroke at no-load speed. An M3 screw holds its load with the motor off, so it needs no latch.

Sources (search excerpts): [Pololu 30:1](https://pololu.com/product/5211/specs), [Pololu 380:1 price](https://pololu.com/product/4798/specs), [servo 7.4 V](https://www.dfrobot.com/product-2961.html), [servo 12 V](https://rcdrone.top/products/feetech-st3215-c047-12v-30kg-servo).
