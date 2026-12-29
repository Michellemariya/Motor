# P16: a palm-size actuator aimed at human fingertip force

**Status: simulated design, not yet built.** Every P16 number here comes from simulation. Market numbers are published figures.

![cutaway](results/fig/cutaway.png)

A 16 mm x 40.6 mm, 37.5 g linear cartridge. Two of them drive one finger from the palm. There is no gearbox: the motor's hollow rotor *is* the nut of a roller screw, and a magnetic latch holds the grip with the motor switched off.

| | P16 (simulated) | Best published in-hand comparison |
|---|---|---|
| Fingertip force, pinch, peak | **77 N** median (61-98 N, 5th-95th percentile) | 34 N, ILDA hand, bent pose (measured) |
| Fingertip force, motor on continuously | 32 N median (24-44 N) | not published |
| Holding power at 60 N after latching | **0 W** | not published |
| Chance a random build reaches 60 N | 97 % of 40,000 samples | - |
| Screw force, peak / continuous | 491 N / 212 N | 150 N max, Inspire LASF10 |
| Full finger close | 0.18 s | - |

Human index finger maximum is about 50-60 N. Commercial hands (Inspire RH56DFX, Unitree Dex5-1) are rated about 10 N.

![market](results/fig/market.png)

## What to know before building
- **It fits the palm, not a human-size finger segment.** The segment between joints is 45 mm; joints leave roughly 30 mm.
- **It will feel stiff to push back.** Reflected mass is about 37 kg at the screw, about 1.1 kg at the fingertip. Impacts need a compliant pad or series spring.
- **Straight-finger force is lower:** 52 N peak, 23 N continuous.
- **Largest unknowns:** screw friction, 45 % slot fill at this size, cooling through the palm, latch gap flatness. The Monte-Carlo covers these ranges, but the ranges are engineering judgement.

## Read next
[Design and trade-offs](docs/DESIGN.md) | [Validation](docs/VALIDATION.md) | [Decision and failure log](docs/LOG.md) | [References](docs/REFERENCES.md) | [CAD (STEP)](cad/out/P16_assembly.step)

## Reproduce
```bash
pip install -r requirements.txt && sudo apt install getdp libglu1-mesa
```
```bash
export PYTHONPATH=sim && python -m pytest -q
```
Each script in `sim/` writes its result to `results/`. Run `v1`-`v4`, `design.py torque|ripple|iron|cofe`, `mech.py`, `latch.py`, `dyn.py speed`, `dyn.py force 60 latch`, `limits.py`, `figs.py`, then `cad/build.py`.
