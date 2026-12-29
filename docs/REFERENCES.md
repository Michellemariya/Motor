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
| Kollmorgen TBM2G-05008 constants and thermal resistance (S) | [Selection guide](https://www.kollmorgen.com/sites/default/files/TBM2G-KM_SG_00396_RevA_EN.pdf) |
| TQ ILM25x04 constants and dimensions (S) | [Extended datasheet](https://www.tq-group.com/filedownloads/files/products/robodrive/extended_data-sheets/DRVA_DB-ILM-Kits_ILM25x04_Rev201.pdf) |
| Practical roller-screw friction 0.021, starting friction up to 2x (S) | [Roller screws catalogue](https://www.concar.de/fileadmin/user_upload/Download_PDF_engl/IL-05003_1-EN-June_2020_Roller_screws.pdf) |
| Piezo drives (S) | [PI N-331](https://www.pi-usa.us/en/products/linear-actuators-motorized-precision/n-331-picmawalk-walking-drive-1000705/), [PI N-216](https://www.pi-usa.us/en/products/linear-actuators-motorized-precision/n-216-nexline-linear-actuator-1000765/) |
| HASEL blocking force (S) | [Review of electrohydraulic actuators](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11939893/) |
| CSF-5 strain-wave torque (S) | [Harmonic Drive CSF-1U-F](https://www.harmonicdrive.net/products/gear-units/miniature-gear-units/csf-1u-f) |

## Assumed without a cited source (engineering judgement)
Magnet remanence 1.20 T at 100 C; steel B-H curves (analytic fits); slot fill 45 % (36-48 % sampled); screw friction 0.012 (0.006-0.020); load-sharing factor 2; palm thermal resistance 24 K/W (16-38), winding-to-case 2.1 K/W borrowed from the Faulhaber; latch friction 0.20-0.35; contact pressure limits 4.2 GPa static and 3.6 GPa life; ambient 35 C for thermal limits.

## Software
GetDP 3.2, Gmsh, MuJoCo, CadQuery, NumPy/SciPy, PyPardiso.

## Screw suppliers and prior designs (search excerpts only, not contacted)
| Use | Source |
|---|---|
| Nut with several groove profiles and planets with closed ring grooves | [US 9194470](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9194470) |
| Ring-grooved rollers and nut on a helical screw | [US 4964314](https://patents.google.com/patent/US4964314) |
| 3 mm and 4 mm ball screws, robot hand example, launch listed as 2027 | [NSK](https://www.nsk.com/content/dam/nsk/common/virtualexpo/robot/pdf/10_Extra_Small_Ball_Screws_EN.pdf) |
| Custom roller screws | [KOFON](https://www.globalspec.com/FeaturedProducts/Detail/KOFONMotionGroup/Custom_Planetary_Roller_Screw_Manufacturing/369981/1), [KGG](https://www.madeinchina.com/mall/show-Kgg-Small-Inverted-Roller-Screws-for-Precision-Instrument-CHRI-Series-Lead-3mm-Shaft-18mm_1018796.html), [Ewellix](https://www.ewellix.com/en/node/29479) |
| 3 to 6 mm ball screws | [Steinmeyer](https://www.steinmeyer.com/en/products/miniature-ball-screws/) |
