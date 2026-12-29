# G16 (geared version): limits fixed before running
Not edited after results exist. Results go in `G16.md`.

| ID | Check | Pass |
|---|---|---|
| G1 | CAD: 16 mm OD, length, stroke 16 mm, part overlap | <= 41.5 mm, stroke met inside the body, no overlap |
| G2 | Motor FEM: copper loss for 60 N at nominal friction (screw 0.021, gear 90 %), after derating | <= 6.5 W |
| G3 | New motor geometry solved in GetDP as well | torque within 2 % |
| G4 | Lowest magnet flux density at peak torque | >= 0.2 T |
| G5 | Finger close to 95 %, 24 V | <= 0.22 s |
| G6 | 60 N and 75 N latched, and 60 N worst case with cable | within 5 % of target or above, loss < 5 % in 1 s |
| G7 | At rated peak force (10th percentile): screw contact pressure; gear tooth bending; gear contact | <= 4.2 GPa; <= 300 MPa; <= 1200 MPa |
| G8 | Monte-Carlo, same ranges as P16 round 2 plus gear efficiency 84-94 % | P(>= 60 N) >= 95 % |
| G9 | Better than P16 | 10th percentile above 57 N |
