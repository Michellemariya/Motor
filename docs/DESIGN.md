# Design
> **Round 1 document.** Force ratings, the gear verdict and the latch were revised in [ROUND2.md](ROUND2.md), which takes precedence.

## Requirement
60 N normal to the fingertip pad in a pinch pose (MCP 45, PIP 50, DIP 25 deg), phalanges 45/26/18 mm. That needs 279 N at the MCP screw and 357 N at the PIP screw (`sim/mech.py`). Stroke 15.5 mm; close in about 0.2 s.

## Options considered
| Option | Decision | Reason |
|---|---|---|
| Small BLDC + planetary/strain-wave gearbox | Rejected | 60 N needs about 3.2 N·m at the PIP joint. That load on 16 mm gear teeth is the weak point. The 16 mm Faulhaber motor alone is 60 mm long, longer than this whole cartridge. |
| Shape-memory wire | Rejected | By hand calculation: 350 N at 200 MPa and 4 % strain needs about 390 mm of wire and roughly 240 J of heat per close. |
| Piezo/ultrasonic | Rejected | Holds at zero power, but wear and the small motor's output power are poor for 0.2 s closing at this force. Literature judgement, not simulated. |
| Electrostatic/HASEL, pneumatic, hydraulic | Rejected | High voltage, or a pump/compressor that does not fit in the hand. Not simulated. |
| Leadscrew (sliding) | Rejected | Self-locks, but typically loses well over half the torque to friction, which doubles or triples motor heat. |
| **Direct-drive BLDC, rotor = roller-screw nut, magnetic latch** | **Chosen** | Load is spread over 119 rolling contacts. The motor's heat limit no longer sets how long a grip lasts. |

## Motor (`sim/design.py`)
12 slots / 10 poles, 15.4 mm stator OD, 20 mm stack, 0.2 mm NO20 laminations, N45SH parallel-magnetised magnets 1.25 mm thick, 0.25 mm magnetic gap, 12 turns of about 0.28 mm copper per tooth, 4 coils in series per phase, star, 24 V.

| | Value |
|---|---|
| Motor constant at 100 C, after 0.873 derating | 11.1 mNm/sqrt(W) |
| Torque constant | 12.2 mNm per A peak |
| Peak / continuous torque | 43.8 mNm at 15.5 W / 18.9 mNm at 3.1 W |
| Cogging | 1.6 mNm peak-peak |
| Load ripple | 4.8 % peak-peak |
| Iron loss at 9000 rpm | 1.6 W |
| Phase resistance at 20 C | 0.61 ohm |

Cobalt-iron laminations raise the motor constant only 4.2 %, so standard silicon steel stays.

## Screw (`sim/mech.py`)
3 mm shaft, single-start 0.6 mm thread. Seven 1.5 mm rollers and the nut carry plain ring grooves instead of helices. Effective lead is 0.4 mm. No timing gears are needed. Because such screws can slip, position must be measured on the output side.

Efficiency 71 % (60-83 % over the friction range). Contact pressure at 60 N tip force is 3.1 GPa. Static limit (4.2 GPa) is about 890 N of screw force. The life estimate, about 4 million screw turns at full load, is rough.

## Remanence latch (`sim/latch.py`)
An AlNiCo ring is magnetised by a pulse of about 400 ampere-turns lasting about 1 ms and stays magnetised, clamping a friction disc on the rotor with 30 N (at a 0.02 mm residual gap). A reverse pulse leaves 0.2 N and a 4 N spring opens it. Median latch torque is 32 mNm against 13 mNm needed at 60 N.

**Safety:** a latched finger does not let go if power fails. The driver needs a capacitor able to deliver one release pulse.

## Control
20 kHz current loop, 2 kHz outer loop. MCP holds position while PIP controls force, using the load cell in the rear cap.

## Novelty
Hollow-rotor roller-screw actuators exist (US 12392398). A finger using a differential roller screw with a non-backdrivable clutch exists (US 9839534 family). What a short search did not find is the pulse-set AlNiCo latch inside a gearless rotor-nut finger cartridge. That is not a legal prior-art search.

## Not modelled
3D magnetic end effects (assumed covered by the derating), roller slip and unequal load sharing beyond a factor of 2, latch micro-slip and switching time, the tendon or link that carries PIP force past the MCP joint, structural FEA, bearing life, fatigue.

## Suggested build order
1. Stator + rotor on a plain shaft: measure back-EMF (expect 1.65 mWb peak phase flux linkage, 8.2 mV per rad/s) and resistance. This tests the largest claim cheaply.
2. Screw alone: efficiency against load, 50-450 N.
3. Latch alone: holding torque against gap, and release reliability.
4. Full cartridge on a load cell, with a winding thermocouple.

**Stop if** measured flux linkage is under 1.4 mWb or screw efficiency under 55 %: together those put 60 N out of reach.

## Dimensioned drawing
![P16 drawing](../results/fig/p16_drawing.png)

## Known fault, not corrected
P16's screw (1 start, 7 rollers) cannot be made as described: the ring grooves clash with the thread. It would need the 3-start, 3-roller change made for [G16](G16.md#screw-redesign). P16 is no longer the recommended design, so its stress figures have not been redone.
