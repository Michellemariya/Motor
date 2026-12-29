# L16: low-cost actuator
> **Corrected after planning the [first test](FIRST_TEST.md).** Checks L1 (size) and L5 (gearbox strength) were marked as passes too early. Both are now open until real parts are measured.

**Best low-cost candidate so far.** Simulated from published part figures. Not built. It replaces the earlier rough table on this page, which was hand calculation only.

![cutaway](../results/fig/l16_cutaway_dims.png)
![exploded](../results/fig/l16_exploded_dims.png)
![section](../results/fig/l16_drawing.png)

**What is mine and what is bought?** The motor, gearbox, screw, encoder and controller are off-the-shelf. The combination, sizing, frame, coupler, nut, push tube and finger linkage are my design. L16 is not a new motor. P16 and G16 are the ones with motors I designed.

Drone motor (1404 size, 2900 KV) + stock 22:1 metal gearbox + stock 5 mm screw with 2 mm travel per turn + brass nut. One unit per finger, with the finger joints linked, and two for the thumb: 6 per hand.

## Results against limits set beforehand ([limits](PREREGISTERED_LC.md))
| ID | Check | Limit | Result | Verdict |
|---|---|---|---|---|
| L1 | Size | 18 x 70 mm, six in a 90 x 100 x 35 mm palm | 18 x 68.7 mm; six take 76.5 x 68.7 x 33.6 mm, 0.5 mm apart | **Open.** Holds only if the motor shaft can be moved to the other side, see below |
| L2 | Peak force | 30 N in 95 % of builds | 8 A controller: 99.9 %, median 48 N. 6 A controller: 85 %, median 37 N | Pass with 8 A, **fail with 6 A** |
| L3 | Full close | 0.6 s | 0.57 s | Pass |
| L4 | Hold 30 N | 1 W | 0.05 W with the most slippery screw | Pass |
| L5 | Gearbox at 30 N | under 353 mNm peak, 20,000 rpm | 201 mNm, 20,000 rpm | **Open.** The limit is from a different gearbox. The 22:1 gearmotor I priced is listed at 11 mNm rated and 59 mNm stall |
| L6 | Heat, 30 N grip every 3 s | 100 C | 76 C nominal; 108 C for the worst 5 % of builds | Pass nominal. Worst builds need 3.5 s between grips |
| L7 | Parts per actuator | $60 | about $65 to $85 | **Fail** |
| L8 | Cross-check | 5 % | 2.5 % | Pass |

![force](../results/fig/lc_force.png)
![motion](../results/fig/lc_motion.png)
![palm](../results/fig/lc_palm.png)

## Why this motor
![motors](../results/fig/lc_motors.png)

Closing in 0.6 s **and** pressing 30 N needs real power. The stock gearmotors tested could reach only about 2 to 7 N at that speed.

**Motor data check:** three brands publish matching constants for this size (5.7 to 5.9). For the 2900 KV motor, its published thrust needs at least 69 % of its claimed torque. The simulated builds assume 65 to 100 %. A published 3800 KV test at 20 A hints at larger losses at high current, so torque should be measured first.

## Cost per actuator
| Part | Price | Source |
|---|---|---|
| Drone motor, 1404 | $14 | [listing for a sister model](https://www.getfpv.com/iflight-xing2-1404-3000kv-3800kv-4600kv-toothpick-motor.html) |
| 16 mm gearmotor, 22:1, used for its gearbox | $15 | [RobotShop 16PG-050SH-22](https://www.robotshop.com/products/e-s-motor-16mm-planetary-motor-12v-533-rpm) |
| Screw, 5 mm x 2 mm | $5 | [StepperOnline](https://www.omc-stepperonline.com/tr5x2-150.html) |
| Encoder | $3 to $8 | eBay, Walmart listings |
| Nut, bearing, coupler, tube | about $8 | my estimate, no quotes |
| Controller | about $20 (half of a two-motor 6 A board) or about $40 (40 A board) | [MKS ESP32 FOC](https://robosap.in/product/mks-esp32-foc-v2-0-dual-current-loop-board-for-simplefoc/), [ST B-G431B-ESC1](https://octopart.com/part/stmicroelectronics/B-G431B-ESC1) |
| **Total** | **about $65 to $85** | about $390 to $510 for six |

An 8 A DRV8316 board would suit best, but no price was found. For comparison, an [Actuonix PQ12](https://www.sparkfun.com/products/18591) costs $150 and would give about 6 N at the tip of this finger.

## What is not verified
- **Joining the drone motor to the gearbox.** The gearbox comes with another motor's pinion. Its pinion fit is not published. Drone motors carry their shaft on the spinning, propeller side, but my layout needs it on the fixed side. The shaft must be pressed through or replaced. If it cannot be, the motor needs an outer frame and the unit grows past 18 mm.
- **Gearbox output shaft.** It is 3 mm wide with a flat, 11 mm long. The first layout ignored this. The layout now has a coupler and a bearing on that shaft and is 68.7 mm long, because the gearbox is listed 4 mm shorter than first drawn.
- **Not detailed yet:** what stops the nut from turning, the coupler's pin or glue, and the bearing's load rating.
- Gearbox life and noise at 20,000 rpm. No maker's limit was found.
- Motor length in the layout (12.5 mm) is from another brand's 1404 motor.
- Force accuracy: with no force sensor, 30 N requested gave 34 N.
- Linked joints: the finger closes on a fixed path and cannot wrap around objects joint by joint.
- Thumb units fit in the palm, but how they drive the thumb is not designed.
- The outer shell of the drone motor spins and needs a guard.
- Part figures come from shop listings read through search results, not full datasheets.

Sources for specs: [F1404](https://www.t-hobby.com/products/f1404-micro-fpv-brushless-motor), [F1404 tests](https://fpv-db.com/motors/t-motor-f1404/), [1204](https://www.unmannedtechshop.co.uk/products/iflight-defender-20-1204-6200kv-brushless-motor), [16GP-050](https://precisionminidrives.com/product/16mm-planetary-gear-motor-model-nfp-16gp-050), [GMP16-1620](https://nfpshop.com/product/16mm-micro-coreless-motor-model-nfp-gmp16-1620), [gearbox efficiency](https://www.zwgearbox.com/metal-planetary-gearbox/16mm-metal-planetary-gearbox), [screw friction](https://en.wikipedia.org/wiki/Leadscrew).

Code: `sim/lc_select.py`, `sim/lc_sim.py`, `sim/lc_figs.py`, `cad/build_l16.py`.
