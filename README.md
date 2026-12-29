# Palm-size actuator aimed at human fingertip force

**Status: not yet built.** Numbers for this project come from simulation and calculation. Market numbers are published figures.

![cutaway of P16](results/fig/cutaway.png)

There are two versions, both 16 mm in diameter and about 41 mm long, two per finger, mounted in the palm. The motor drives a roller screw and a magnetic latch holds the grip with the motor off.

| | P16, gearless | Geared version (**recommended next**) | Best published in-hand comparison |
|---|---|---|---|
| Evidence | Full simulation + CAD | Calculation only | Measured hardware |
| Peak fingertip force, median | 72 N | 92 N | 34 N (ILDA hand) |
| Peak force 9 in 10 builds reach | **57 N** | **74 N** | - |
| Force with motor on continuously, median | 26 N | 33 N | not published |
| Power to hold after latching | 0 W | 0 W | not published |
| Push-back mass at fingertip | 1.1 kg | 2.3 kg | not published |

Human index finger maximum is about 50-60 N. Commercial hands (Inspire RH56DFX, Unitree Dex5-1) are rated about 10 N.

**Round 1 claimed P16 makes 60 N in 97 % of builds. That claim is withdrawn.** Tougher checks against real motors put it at 85 %, below the 90 % limit set in advance. See [Round 2](docs/ROUND2.md).

![market](results/fig/market.png)

## What to know before building
- **It fits the palm, not a human-size finger segment.** Joints leave roughly 30 mm of a 45 mm segment.
- **It will feel stiff to push back.** Impacts need a compliant pad or series spring.
- **Largest unknown:** friction of the 3 mm roller screw. Nothing published at this size was found.

## Read next
[Design and trade-offs](docs/DESIGN.md) | [Round 2 results](docs/ROUND2.md) | [Validation](docs/VALIDATION.md) | [Decision and failure log](docs/LOG.md) | [References](docs/REFERENCES.md) | [CAD (STEP)](cad/out/P16_assembly.step)

## Reproduce
```bash
pip install -r requirements.txt && sudo apt install getdp libglu1-mesa
```
```bash
export PYTHONPATH=sim && python -m pytest -q
```
Each script in `sim/` writes its result to `results/`. Run `v1`-`v4`, `design.py torque|ripple|iron|cofe`, `mech.py`, `latch.py`, `dyn.py speed`, `dyn.py force 60 latch`, `limits.py`, `r2_*.py`, `fem3d.py`, `figs.py`, then `cad/build.py`.
