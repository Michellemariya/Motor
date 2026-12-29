# Decision and failure log (2026-12-29)

## Failures found and fixed
| What went wrong | How it showed | Fix |
|---|---|---|
| Coil phases unevenly assigned | Winding factor 0.948, theory 0.966 | Search the sector origin for a balanced layout |
| Faulhaber check predicted 17, datasheet 9.97 | V4 failed | Assumed yoke needed 3.8 T. Added a flux limit, then matched the datasheet's block-commutation definition. Remaining gap kept as derating. |
| Cogging reported as zero | Too good to be true | Sampling step aliased with the cogging period. Real value 1.6 mNm. |
| Finger slipped off at 58 N | Force collapsed to 19 N | Pure force control on both joints is unstable. Changed to hybrid position/force. |
| Tip force read 86 N for a 60 N command | Disagreed with torque balance (56.6 N) | Plate was touching the whole segment on a shorter lever arm. Contact now only at the pad centre. |
| Tip force still 12 % off | Same check | DIP linkage in the model stretched 27 deg. Stiffened; now 1.1 %. |
| Coils overlapped the stator and needed 90 % packing | CAD interference check | Reshaped to the real slot, 54 % packing |

## Decisions
- 12 slot / 10 pole over 9/8, 9/10, 12/14: all within about 7 % loss in round one; 12/10 has no net side-pull.
- 0.4 mm lead: finer cuts heat further but raises rpm and makes the finger harder to push back.
- Silicon steel over cobalt-iron: only 4.2 % gain.
- Palm mounting: 40.6 mm does not fit between the joints of a 45 mm phalanx.

## Round 2
| What went wrong | How it showed | Fix |
|---|---|---|
| Gears dismissed too quickly | Same-envelope comparison | Internal 3:1 stage is cooler than P16; now the recommended version |
| Motor model outside +/-15 % on one real motor | TQ ILM25x04 under-predicted by 16-20 % | Uncertainty widened to 0.80-1.25x |
| Latch v1 slipped | Worst-case friction and gap | Magnet ring enlarged; clamp at 0.05 mm gap 21 N to 38 N |
| Force controller drifted off target with a stretchy cable | Tip force collapsed before latching | Slower integral, damping about the ramp speed. The test had also wrongly applied cable stretch to the MCP joint. |
| Grip jumped 13 % at latch handover | Trace of motor current | Ramp-down started at 3x current (coding bug) |
| Hydraulic option looked too good | 19 mm motor in no space | Metres/millimetres mix-up; 6 W became 23 W |

## G16
| What went wrong | How it showed | Fix |
|---|---|---|
| Screw would stick out 16 mm at the back | Layout check | Nut and gear moved to the front |
| Planet pins hit the bulkhead | CAD overlap check | Pins shortened |
| Grip 14 % over target | 68.6 N for a 60 N command | Damping now computed from each design's inertia; also improved P16 |
| Screw contact pressure 4.22 GPa at 80 N | Stress check | Roller flank radius 3 mm |
| **Screw could not be made** (1 start with 7 ring-grooved rollers) | True 3D groove check while preparing drawings: 0.18 mm overlap | 3 starts, 3 rollers. Stepped rollers tried first and rejected: necks too weak |

## L16 low-cost version
| What went wrong | How it showed | Fix |
|---|---|---|
| First cheap idea took 6 s to close | User challenge; motor had only 1 W | Drone motor with about three times the torque per watt of stock gearmotors |
| Grip 41 N for a 30 N command | Finger simulation: rotor inertia jams the screw | Slower approach and damping, now 34 N |
| 16:1 gearbox needed 9 A and overheated in the worst case | Heat and current checks | 22:1 gearbox |
| Cost limit of $60 missed | Price table | Open: controller is the largest item |
| Gearbox strength marked as a pass | Listing for the actual 22:1 part: 59 mNm stall, 201 mNm needed | L5 reopened, strength test added |
| Motor shaft drawn at the wrong end | Checking how to join real parts | L1 reopened, joining test added |
| Cost per actuator quoted at $65 to $85 | Rechecking every link for a parts list | Now $99 of bought parts, custom parts unpriced |
| 6 A controller failed the force limit | Budget request | 14 mm crank: 96 % of builds reach 30 N, but 0.63 s and 70.7 mm miss two limits slightly |
| Cheapest controller (2.5 A) gives 18 N, or 23 N at 1.25 s | 5,000 INR request | Rejected. Kept a two-motor board, whose true current rating must be measured |
| Cheapest version was simulated with the earlier motor's figures | Looked up the GEPRC motor | Reran everything: 35 N instead of 37 N, 73.4 mm instead of 72.0 mm |
