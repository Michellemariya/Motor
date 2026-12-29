# Validation
> **Round 1 document.** Force ratings, the gear verdict and the latch were revised in [ROUND2.md](ROUND2.md), which takes precedence.
Simulation checks only. No hardware has been tested.

| # | Check | Result | Verdict |
|---|---|---|---|
| V1 | Air-gap field against the exact solution, fundamental / 3rd harmonic | 0.003 % / 0.23 % error | Pass |
| V2 | Same loaded motor solved in GetDP 3.2 | torque 0.45 %, flux 0.61 % apart | Pass |
| V3 | Mesh halved twice | torque moves 0.28 %, then 0.19 % | Pass |
| V4 | Predict Faulhaber 1660S024BHT motor constant | band 9.8-13.2, median 11.4, datasheet 9.97 mNm/sqrt(W) | Weak pass, reads high |
| V5 | Optimiser from 3 random starts (12 slot / 10 pole) | 8.53, 8.57, 8.65 W | Pass |
| V6 | Fingertip force: MuJoCo contact against torque balance | 61.8 N against 61.2 N | Pass |
| V7 | CAD part overlap | none | Pass |

**About V2:** it shares V1's mesh, so it checks the equations and solver, not the meshing. V3 covers the mesh.

**About V4:** the Faulhaber's internal dimensions are not published, so they were sampled over plausible ranges. The model's median is 14.5 % above the datasheet. Every torque claim is therefore multiplied by 0.873.

**About V6:** the latch is modelled as a perfect clamp. Whether it slips is checked separately in `sim/limits.py`.

![dynamics](../results/fig/dynamics.png)
![field](../results/fig/field.png)
