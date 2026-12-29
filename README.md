# Palm-size actuator aimed at human fingertip force

**Status: not yet built.** Numbers for this project come from simulation and calculation. Market numbers are published figures.

![G16 cutaway](results/fig/g16_cutaway.png)

**G16** is the recommended design: 16 mm x 41.5 mm, 37.2 g, two per finger, mounted in the palm. A motor drives a small internal gear, then a roller screw. A magnetic latch holds the grip with the motor off.

| Simulated unless noted | G16, geared (**recommended**) | P16, gearless | Best published in-hand comparison |
|---|---|---|---|
| Peak fingertip force, median | **99 N** | 72 N | 34 N (ILDA hand, measured) |
| Peak force 9 in 10 builds reach | **80 N** | 57 N | - |
| Force with motor on continuously, median | 41 N | 26 N | not published |
| Heat to make 60 N | 3.6 W | 9.3 W | not published |
| Power to hold after latching | 0 W | 0 W | not published |
| Full close, to 95 % | 0.16 s | 0.18 s | - |
| Push-back mass at fingertip | 2.5 kg | 1.1 kg | not published |

Human index finger maximum is about 50-60 N. Commercial hands (Inspire RH56DFX, Unitree Dex5-1) are rated about 10 N.

![market](results/fig/market.png)
![exploded view](results/fig/g16_exploded.png)

> **Low-cost version: [L16](docs/LOW_COST.md).** Mostly stock parts, closes in 0.57 s (simulated). 48 N median peak with the 8 A setting. About $99 of bought parts per actuator plus custom parts, or about 4,800 INR each (set of six) for the cheapest version ([parts list](docs/PARTS.md)). G16 above needs custom precision parts and is on hold. Next step: the [first test](docs/FIRST_TEST.md).

## What to know before building
- **It fits the palm, not a human-size finger segment.** Joints leave roughly 30 mm of a 45 mm segment.
- **It is hard to push back.** Impacts need a compliant pad or series spring.
- **Largest unknown:** friction of the 3 mm roller screw. Nothing published at this size was found. [Test plan](docs/SCREW_TEST.md), [quote package](rfq/RFQ.md).
- **P16 cannot be built as described:** its screw grooves clash. G16 had the same fault and is now [corrected](docs/G16.md#screw-redesign).
- Round 1's claim that P16 makes 60 N in 97 % of builds was withdrawn. See [Round 2](docs/ROUND2.md).

## Read next
[**G16 results and spec**](docs/G16.md) | [P16 design and trade-offs](docs/DESIGN.md) | [Round 2 results](docs/ROUND2.md) | [Validation](docs/VALIDATION.md) | [Decision and failure log](docs/LOG.md) | [References](docs/REFERENCES.md) | CAD: [G16 STEP](cad/out/G16_assembly.step), [P16 STEP](cad/out/P16_assembly.step)

## Reproduce
```bash
pip install -r requirements.txt && sudo apt install getdp libglu1-mesa
```
```bash
export PYTHONPATH=sim && python -m pytest -q
```
Each script in `sim/` writes its result to `results/`. Run `v1`-`v4`, `design.py torque|ripple|iron|cofe`, `mech.py`, `latch.py`, `dyn.py speed`, `dyn.py force 60 latch`, `limits.py`, `r2_*.py`, `fem3d.py`, `figs.py`, then `cad/build.py`. For G16, set `DESIGN=g16` before `design.py`, `v2_getdp.py`, `dyn.py` and `r2_c.py`, then run `g_final.py` and `cad/build_g16.py`.
