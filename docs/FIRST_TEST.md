# L16 first test plan
Goal: spend about $30 on parts to learn whether L16 can work, before buying six of anything. Nothing here has been done yet. Limits below were set before any measurement.

![setup](../results/fig/lc_test_setup.png)

## Buy
**First order, about $30 plus shipping**
| Part | Price | Note |
|---|---|---|
| 1404 drone motor, 2900 or 3000 KV, 1.5 mm shaft | about $14 | [XING2 1404](https://www.getfpv.com/iflight-xing2-1404-3000kv-3800kv-4600kv-toothpick-motor.html) or [F1404](https://www.t-hobby.com/products/f1404-micro-fpv-brushless-motor). Check the KV before paying |
| 16 mm gearmotor, 22:1, 16PG-050SH-22 | $15 | [RobotShop](https://www.robotshop.com/products/e-s-motor-16mm-planetary-motor-12v-533-rpm). We want its gearbox |

**Second order, only if tests 1 to 5 pass:** Tr5x2 screw with brass nut. One 100 mm [listing](https://www.amazon.com/Screw-Metal-Printer-100mm-1000mm-Picth/dp/B0DBDDB9HV) was $21.83, and a [2-pack](https://www.amazon.com/YEJMKJ-100mm-Tr5x2-Screw-Starts/dp/B0GZVTVDVY) had no price shown. It must say **2 mm lead**.

**Tools to own or borrow:** bench power supply with adjustable current limit to 6 A, multimeter, pocket scale (0.1 g, to 1 kg), calipers, drill, vise, 250 g spring scale, weights of 2, 5 and 10 kg. No motor controller is needed. The arms can be printed or cut from strip.

Prices come from search results and may have changed.

## Tests, in order. Stop at the first STOP.
**1. Measure and inspect (free).** Calipers on both parts. Unscrew the small motor from the gearbox. Record its shaft width, pinion tooth count, and the drone motor's shaft length and side.
- GO: both motor shafts are 1.5 mm, so the pinion may transfer. A related 050-size motor is listed at 1.5 mm; this one is not confirmed.
- STOP: the gearbox does not come apart, or it has plastic gears.

**2. Motor torque.** Bolt a 50 mm arm to the propeller holes. Pass current through any two motor wires. Turn the motor body slowly and note the highest reading at 2, 4 and 6 A, in both directions. Repeat 5 times. At 6 A, power for 5 s at most, then rest 60 s.

![limits](../results/fig/lc_test_limits.png)

| Reading at 6 A, 50 mm arm | Meaning |
|---|---|
| 29 g or more | GO, even with a sticky screw |
| 14 to 29 g | UNSURE, the screw friction decides |
| under 14 g | STOP |

Matching the seller's figures would read 40 g. Expected error is about 12 %, included in these limits.

**3. Speed constant and heating.** Spin the motor in a drill at 1,000 rpm, checked with a phone tachometer app or a marked chuck. AC volts between two wires should be about 0.24 V. Then pass 2 A for 10 minutes and record volts and amps at the start and end. The rise in resistance gives the winding temperature. Stop early if the case is too hot to touch.
- GO: under 38 C rise per watt. That is the worst value assumed in the simulation.

**4. Join motor and gearbox. This can ruin the motor, so it comes after tests 2 and 3.** Remove the clip at the motor base, press the shaft through (or fit a longer 1.5 mm shaft) so it sticks out of the base, and fit the pinion.
- GO: turns freely by hand, with no rubbing or slipping pinion.
- STOP: the shaft cannot be moved. The motor then needs an outer frame, and the unit exceeds 18 mm.

**5. Gearbox strength.** Clamp a 50 mm arm to the 3 mm output shaft. Hold the motor with 6 A for up to 5 s and turn the body until the scale reads the target. Do 20 presses each way. Wear eye protection.

| Scale | Torque | Equals |
|---|---|---|
| 410 g | 201 mNm | 30 N at the fingertip, normal screw friction |
| 615 g | 302 mNm | 1.5 times that |

- GO: holds 615 g with no slip, click or new roughness.
- DERATE: holds 410 g only.
- STOP: fails below 410 g. This is a real risk: the complete gearmotor is listed at 59 mNm stall, though that may be the small motor's limit and not the gears'.

**6. Screw friction (second order).** Hold the nut in a vise and hang 2, 5 then 10 kg from the screw on a string. Pull the 50 mm arm at a right angle with the spring scale, lifting the weight slowly. Keep the weight under 5 cm from the floor, and feet clear.

| Friction | 2 kg | 5 kg | 10 kg |
|---|---|---|---|
| 0.10 | 22 g | 56 g | 112 g |
| 0.15 (assumed) | 27 g | 68 g | 137 g |
| 0.20 (limit) | 32 g | 81 g | 162 g |

## Get the answer
Copy [lc_example.json](../test_plan/lc_example.json) (made-up numbers), put in your readings, then run:

```bash
PYTHONPATH=sim python test_plan/lc_test.py analyse my_readings.json
```

It gives GO, DERATE or STOP for a 6 A and an 8 A controller. GO means 30 N in 95 % of builds, DERATE means 20 to 30 N.

## What this test will not show
Gearbox life or noise at 20,000 rpm, gearbox efficiency (still assumed 70 to 88 %), nut wear, closing speed, or a working finger. Those need a controller and a second round.
