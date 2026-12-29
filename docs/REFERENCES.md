# References
**Access note:** manufacturer, Nature and CDC sites were blocked in the build environment. Items marked (S) were read as search excerpts, not the original document. Check them before relying on a figure.

| Used for | Source |
|---|---|
| Index finger maximum 50-60 N (S) | Radwin et al. 1992, cited in a [Penn State thesis](https://etda.libraries.psu.edu/files/final_submissions/5368) |
| Index-tip pull 59.5 +/- 21.4 N (S) | [Maximum isometric finger pull forces](https://www.sciencedirect.com/science/article/abs/pii/S0169814110001137) |
| ILDA hand 28 N / 34 N (S) | [Nature Communications 2021, 10.1038/s41467-021-27261-0](https://www.nature.com/articles/s41467-021-27261-0) |
| Inspire RH56DFX, Unitree Dex5-1, Zhaowei DM17 forces (S, secondary source) | [humanoid.guide](https://humanoid.guide/humanoid-hand-micro-linear-actuators/) |
| Inspire LASF10 150 N (S, retailer) | [rcdrone.top](https://rcdrone.top/products/inspire-robots-lasf10-micro-linear-servo-actuator-10mm-stroke-150n-max-force-0-02mm-accuracy-integrated-force-sensor) |
| Faulhaber 1660 BHT electrical and thermal data (S) | [Faulhaber datasheet](https://www.faulhaber.com/fileadmin/Import/Media/EN_1660_BHT_FMM.pdf) |
| maxon ECX SPEED 16 L, context only (S) | [maxon catalogue](https://www.maxongroup.com/medias/sys_master/root/9399221616670/Cataloge-Page-EN-216.pdf) |
| Roller screw efficiency 75-90 % (S) | [Moog](https://www.moog.com/content/dam/moog/literature/ICD/planetaryrollerscrews.pdf) |
| Ring-groove roller screws (S) | [2024 preprint](https://www.preprints.org/manuscript/202403.0931/download/final_file), [Machine Design](https://www.machinedesign.com/archive/mechanical-drives-combine-efficiency-and-reliability) |
| Prior art (S) | [US 12392398](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12392398), [US 9839534](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9839534) |

## Assumed without a cited source (engineering judgement)
Magnet remanence 1.20 T at 100 C; steel B-H curves (analytic fits); slot fill 45 % (36-48 % sampled); screw friction 0.012 (0.006-0.020); load-sharing factor 2; palm thermal resistance 24 K/W (16-38), winding-to-case 2.1 K/W borrowed from the Faulhaber; latch friction 0.20-0.35; contact pressure limits 4.2 GPa static and 3.6 GPa life; ambient 35 C for thermal limits.

## Software
GetDP 3.2, Gmsh, MuJoCo, CadQuery, NumPy/SciPy, PyPardiso.
