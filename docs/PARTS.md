# L16 parts list, one actuator
These are listing prices seen in search results on 2026-12-29, **not quotes**. The seller pages themselves were not opened. Shipping, tax and tariffs are extra.

| # | Part | Price seen | Link | Check |
|---|---|---|---|---|
| 1 | Drone motor, T-Motor F1404, **2900 KV** | $14.90 | [T-Motor](https://www.t-hobby.com/products/f1404-micro-fpv-brushless-motor); price seen on [Drone Motors](https://dronemotors.la/motors/t-motor-f1404) | KV, 1.5 mm shaft |
| 1b | Alternative: iFlight XING2 1404, 3000 KV | $18.09 | [RobotShop](https://www.robotshop.com/products/iflight-xing2-1404-fpv-motor-unibell-3000kv) | KV |
| 2 | 16 mm gearmotor, 22:1, 16PG-050SH-22 | $15.39 | [RobotShop](https://www.robotshop.com/products/e-s-motor-16mm-planetary-motor-12v-533-rpm) | 12 V, 533 RPM version |
| 3 | T5 screw, 100 mm, with brass nut | $21.83 | [Amazon](https://www.amazon.com/Screw-Metal-Printer-100mm-1000mm-Picth/dp/B0DBDDB9HV) | must say 2 mm lead |
| 3b | Screw only, 150 mm, no nut | $4.89 | [StepperOnline](https://www.omc-stepperonline.com/tr5x2-150.html) | nut must be found separately |
| 4 | MT6701 position sensor with magnet | $6.91 | [Walmart](https://business.walmart.com/ip/Magnetic-Encoder-MT6701-Magnetic-Induction-Angle-Measurement-Sensor-Module-14bit-High-Precision-Can-Replace-AS5600/8841717257) | board must fit 18 mm; one other MT6701 board is 23 mm |
| 5 | Thrust bearing F3-8M, 3 x 8 x 3.5 mm | $1.55 | [Lily Bearing](https://www.lily-bearing.com/products/f3-8m/) | load rating |
| 6 | Controller, ST B-G431B-ESC1 | $38.75 | [DigiKey](https://www.digikey.com/en/products/detail/stmicroelectronics/B-G431B-ESC1/10321670), also [Mouser](https://www.mouser.com/ProductDetail/STMicroelectronics/B-G431B-ESC1?qs=%2B6g0mu59x7KUfhaFDGurZQ%3D%3D) $39.99 | tariff |
| 6b | Cheaper: MKS ESP32 FOC V2.0, runs two motors at 6 A | INR 3,350 + GST per board | [Robosap](https://robosap.in/product/mks-esp32-foc-v2-0-dual-current-loop-board-for-simplefoc/) | misses the 30 N target in simulation |
| | **Bought parts, rows 1 to 6** | **$99.33** | | about $596 for six |

## Custom parts, no price yet
Frame tube with front bush, coupler, push tube, motor-to-gearbox adapter, and rework of the nut to fit. No maker has been asked. Drawings are not ready.

# Budget version, target 7,000 INR per actuator
Prices from search results on 2026-12-29 at 93.6 INR per dollar. **Not quotes, pages not opened.** Import shipping and duty are extra.

| Part | INR | Link | Check |
|---|---|---|---|
| GEPRC SpeedX2 1404 motor, 3000 KV | 1,502 with GST | [ElectroPi](https://www.electropi.in/geprc-speedx2-1404-3000kv-motor) | listed 0.33 ohm, 18.2 x 13.8 mm |
| 22:1 gearmotor, 16PG-050SH-22 | 1,441 (import) | [RobotShop](https://www.robotshop.com/products/e-s-motor-16mm-planetary-motor-12v-533-rpm) | no Indian seller found |
| T5 screw, 2 mm lead, 150 mm. Cuts into 4 | 458 (import) | [StepperOnline](https://www.omc-stepperonline.com/tr5x2-150.html) | |
| Brass nut, T5, 2 mm lead | about 200 (EUR 1.90, import) | [Grobotronics](https://grobotronics.com/nut-for-lead-screw-t5-brass.html?sl=en) | fits the screw above |
| Controller, MKS ESP32 FOC V2.0. One board runs two motors | 1,977 (half of 3,953 with GST) | [Robosap](https://robosap.in/product/mks-esp32-foc-v2-0-dual-current-loop-board-for-simplefoc/) | 6 A per motor |
| MT6701 sensor with magnet | 299 | [iFuture](https://ifuturetech.org/product/mt6701-high-speed-and-high-precision-magnetic-encoder-module/) | board size, GST |
| F3-8M bearing | 145 (import) | [Lily Bearing](https://www.lily-bearing.com/products/f3-8m/) | |
| **Total** | **about 6,020** | | about 8,000 for a single unit, because the controller board is bought whole |

Six units: about 34,300 INR (5,700 each). Custom parts are still not priced; 3D printing the frame is the cheap route and has not been checked for strength.

**What makes the 6 A controller enough:** a longer crank at the knuckle, 14 mm instead of 12.5 mm (simulated, `sim/lc_budget.py`).

| Crank | 30 N reached in | Typical peak | Close | Body length |
|---|---|---|---|---|
| 12.5 mm | 85 % of builds | 37 N | 0.57 s | 68.7 mm |
| **14 mm** | **96 %** | **41 N** | **0.63 s** | **70.7 mm** |
| 15 mm | 99 % | 44 N | 0.67 s | 72.0 mm |

The 14 mm version narrowly misses two limits set beforehand: 0.6 s and 70 mm. All rows assume the gearbox survives. If it stops at its listed 59 mNm, the tip force is about 10 N. The drawings still show the 12.5 mm version.

# Cheapest version, target 5,000 INR per actuator
Same parts as the budget version with two changes: a cheaper two-motor controller, and a 15 mm crank. Listing prices, not quotes. **Shipping, duty and custom parts are not included.**

| Part | INR each, in a set of six |
|---|---|
| GEPRC SpeedX2 1404 motor, 3000 KV | 1,502 |
| 22:1 gearmotor | 1,441 |
| Controller, [MKS Dual FOC V3.2](https://www.aliexpress.com/item/1005005087209226.html), half of a board seen at $21 to $26 | 1,100 |
| Sensor, nut, bearing | 644 |
| Screw, two 150 mm lengths for six units | 153 |
| **Total** | **about 4,840** (29,000 for six; about 6,250 for a single unit) |

Listings disagree on this controller: some say 12 A, others 5 A. Simulated (`sim/lc_cheap.py`), assuming the gearbox survives:

| Controller | Crank | 30 N reached in | Typical peak | Close |
|---|---|---|---|---|
| MKS Dual, if only 5 A | 15 mm | 81 % of builds (misses the 95 % limit) | 35 N | 0.67 s |
| Same board, if it gives 6 A | 15 mm | 98 % | 42 N | 0.67 s |
| SimpleFOC Mini, 2.5 A, about 700 INR | 15 mm | none | 18 N | 0.69 s |
| SimpleFOC Mini, screw with 1 mm lead | 14 mm | 9 % | 23 N | 1.25 s |

The first two rows use the GEPRC motor's listed 0.33 ohm; the last two were run with the earlier motor, about 3 % stronger. Body 18.2 x 73.4 mm, over the 18 x 70 mm limit. The SimpleFOC Mini saves only about 400 INR and halves the force, so it was rejected.
