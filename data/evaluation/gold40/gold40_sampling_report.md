# Gold-40 Review Pool Sampling Report

- **Dataset Source**: `data/vifinqa`
- **Loader used**: `finpandas.ingestion.ViFinQADataset`
- **Total read**: 1012
- **Total excluded (Dev-24 + Dev-16)**: 40

## Candidates per Bucket (before sampling)
- lookup: 347
- maximum_minimum: 12
- difference: 94
- sum_average: 82
- ratio_growth: 94
- compound: 342
- financial_formula: 1

## Selected QIDs
**Development (28)**: [232, 244, 143, 340, 155, 222, 215, 321, 794, 236, 265, 294, 308, 73, 69, 253, 315, 351, 214, 662, 108, 307, 157, 39, 309, 456, 56, 311, 866, 874, 878, 440, 489, 838, 908, 889, 812, 755, 763, 761, 811, 630, 765, 799, 643, 623, 780, 738, 636, 803, 779, 618, 882, 550, 819, 744, 176, 331, 888, 887, 952, 557, 848, 28, 937, 956, 843, 8, 670, 469, 638, 711, 705, 610, 710, 665, 482, 673, 626, 486, 661, 891, 647, 955, 509, 429, 523, 251, 314, 496, 497, 435, 558, 293, 899, 930]
**Holdout (12)**: [101, 254, 219, 221, 292, 5, 96, 168, 290, 353, 164, 305, 864, 903, 871, 981, 808, 769, 653, 782, 220, 861, 245, 851, 596, 796, 667, 707, 926, 672, 675, 620, 984, 433, 526, 911, 991, 491, 929, 680, 708]

## Distribution
### Tickers
- VNM: 8
- BID: 7
- SHB: 7
- VIC: 6
- DCM: 6
- DPM: 6
- SCR: 5
- MBB: 5
- GVR: 5
- KBC: 5
- MPC: 5
- EIB: 5
- PRT: 5
- CTG: 5
- CEO: 4
- CRE: 4
- STB: 4
- MML: 4
- NLG: 3
- DLG: 3
- PC1: 3
- SAB: 3
- HAG: 3
- VRE: 3
- VGT: 3
- VPB: 3
- AAA: 3
- SSH: 3
- DIG: 3
- MSN: 3
- ACB: 3
- KHG: 3
- ACV: 3
- SNZ: 3
- NVL: 3
- GEX: 3
- VPI: 2
- PVT: 2
- QNS: 2
- OCB: 2
- DTK: 2
- HSG: 2
- NKG: 2
- SJG: 2
- FTS: 2
- BSR: 2
- BAF: 2
- HBC: 2
- KLB: 2
- VSC: 2
- HHV: 2
- DXG: 2
- OGC: 2
- GAS: 2
- MSR: 2
- MWG: 2
- PLX: 2
- FIT: 1
- HDB: 1
- HHS: 1
- IJC: 1
- SAM: 1
- MCH: 1
- ABB: 1
- MSB: 1
- SSB: 1
- DXS: 1
- EVF: 1
- HNG: 1
- BVH: 1
- DNH: 1
- VGC: 1
- MBS: 1
- POW: 1
- ASM: 1
- HPG: 1
- HPX: 1
- VIF: 1
- VIB: 1
### Years
- 2024: 32
- 2022: 31
- 2023: 24
- 2021: 23
- 2017: 22
- 2020: 22
- 2019: 21
- 2025: 20
- 2016: 17
- 2018: 14
- 2015: 11
### Compound Patterns
- heuristic_compound: 20

## Warnings
### maximum_minimum
- Could not satisfy soft constraints. Needed 4, got 3 strictly. Falling back to fill.
- Year 2017 appears 3 times (>2.0)
- Year 2019 appears 3 times (>2.0)
- Year 2021 appears 3 times (>2.0)
- Year 2022 appears 3 times (>2.0)
### financial_formula
- Could not satisfy soft constraints. Needed 1, got 0 strictly. Falling back to fill.
- Year 2017 appears 1 times (>0.5)