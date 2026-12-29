# L16: low-cost actuator
> **Corrected after planning the [first test](FIRST_TEST.md).** Checks L1 (size) and L5 (gearbox strength) were marked as passes too early. Both are now open until real parts are measured.

**Best low-cost candidate so far.** Simulated from published part figures. Not built. It replaces the earlier rough table on this page, which was hand calculation only.

![cutaway](../results/fig/l16_cutaway_dims.png)
![exploded](../results/fig/l16_exploded_dims.png)
![section](../results/fig/l16_drawing.png)

**What is mine and what is bought?** The motor, gearbox, screw, encoder and controller are off-the-shelf. The combination, sizing, frame, coupler, nut, push tube and finger linkage are my design. L16 is not a new motor. P16 and G16 are the ones with motors I designed.

GEPRC 1404 drone motor (3000 KV) + stock 22:1 metal gearbox + stock 5 mm screw with 2 mm travel per turn + brass nut. One unit per finger, with the finger joints linked, and two for the thumb: 6 per hand.

## Results, 5,000 INR version
All simulations were rerun with the parts now on the [list](PARTS.md): motor at its listed 0.33 ohm and 18.2 x 13.8 mm ([GEPRC](https://geprc.com/product/geprc-speedx2-1404-3000kv-4600kv-motor/), [DRUAV](https://druav.com/products/geprc-speedx2-1404-3000kv-4600kv-motor-suitable-for-tern-lr40-fpv-drones-2-inch-4-inch-rc-fpv-quadcopter-freestyle-drone)), 15 mm crank, and the controller at 5 A, the lowest figure any seller gives. Limits were [set beforehand](PREREGISTERED_LC.md) and not changed.

| ID | Check | Limit | First version | 5,000 INR version | Verdict |
|---|---|---|---|---|---|
| L1 | Size | 18 x 70 mm, six in a 90 x 100 x 35 mm palm | 18 x 68.7 mm | 18.2 x 73.4 mm; six take 76.7 x 73.4 x 34.2 mm | **Fail** on unit size. Six still fit the palm, if the motor shaft can be moved |
| L2 | Peak force | 30 N in 95 % of builds | 85 % at 6 A, 99.9 % at 8 A | 81 % at 5 A (median 35 N), 98 % at 6 A (42 N) | **Fail at 5 A**, pass at 6 A |
| L3 | Full close | 0.6 s | 0.57 s | 0.67 s (0.68 s in the worst build) | **Fail**, slightly |
| L4 | Hold 30 N | 1 W | 0.05 W | 0.04 W | Pass |
| L5 | Gearbox at 30 N | below its peak torque | 201 mNm needed | 167 mNm needed, listed stall 59 mNm | **Open.** At 59 mNm the tip gives about 11 N |
| L6 | Heat, 30 N grip every 3 s | 100 C | 76 C nominal, 108 C worst 5 % | 75 C nominal, 104 C worst 5 % | Pass nominal. Worst builds need 3.25 s between grips |
| L7 | Bought parts | $60 | about $99 | about 4,840 INR ($52) in a set of six | Pass only without shipping, duty and custom parts |
| L8 | Cross-check | 5 % | 2.5 % | 2.5 % | Pass |

Asking for 30 N gave 34.5 N, so fine force control needs a force sensor.

![force](../results/fig/lc_force.png)
![motion](../results/fig/lc_motion.png)
![palm](../results/fig/lc_palm.png)

## Why this motor
![motors](../results/fig/lc_motors.png)

Closing in 0.6 s **and** pressing 30 N needs real power. The stock gearmotors tested could reach only about 2 to 7 N at that speed.

**Motor data check:** three brands publish matching constants for this size (5.7 to 5.9). For the 2900 KV motor, its published thrust needs at least 69 % of its claimed torque. The simulated builds assume 65 to 100 %. A published 3800 KV test at 20 A hints at larger losses at high current, so torque should be measured first.

## Cost per actuator
First version: about **$99 of bought parts** at listing prices, plus custom parts that have no price yet. See the [parts list](PARTS.md). The earlier $65 to $85 was too low: it used the price of a different motor version, and too little for the screw and nut.

An 8 A DRV8316 board would suit best, but no price was found. For comparison, an [Actuonix PQ12](https://www.sparkfun.com/products/18591) costs $150 and would give about 6 N at the tip of this finger.

## What is not verified
- **Joining the drone motor to the gearbox.** The gearbox comes with another motor's pinion. Its pinion fit is not published. Drone motors carry their shaft on the spinning, propeller side, but my layout needs it on the fixed side. The shaft must be pressed through or replaced. If it cannot be, the motor needs an outer frame and the unit grows well past 18 mm.
- **Gearbox output shaft.** It is 3 mm wide with a flat, 11 mm long. The first layout ignored this. The layout now has a coupler and a bearing on that shaft.
- **Not detailed yet:** what stops the nut from turning, the coupler's pin or glue, and the bearing's load rating.
- Gearbox life and noise at 20,000 rpm. No maker's limit was found.
- Rotor inertia of the new motor is estimated from its size and weight.
- Linked joints: the finger closes on a fixed path and cannot wrap around objects joint by joint.
- Thumb units fit in the palm, but how they drive the thumb is not designed.
- The outer shell of the drone motor spins and needs a guard.
- Part figures come from shop listings read through search results, not full datasheets.

Sources for specs: [F1404](https://www.t-hobby.com/products/f1404-micro-fpv-brushless-motor), [F1404 tests](https://fpv-db.com/motors/t-motor-f1404/), [1204](https://www.unmannedtechshop.co.uk/products/iflight-defender-20-1204-6200kv-brushless-motor), [16GP-050](https://precisionminidrives.com/product/16mm-planetary-gear-motor-model-nfp-16gp-050), [GMP16-1620](https://nfpshop.com/product/16mm-micro-coreless-motor-model-nfp-gmp16-1620), [gearbox efficiency](https://www.zwgearbox.com/metal-planetary-gearbox/16mm-metal-planetary-gearbox), [screw friction](https://en.wikipedia.org/wiki/Leadscrew).

Code: `sim/lc_select.py`, `sim/lc_sim.py`, `sim/lc_figs.py`, `cad/build_l16.py`.
