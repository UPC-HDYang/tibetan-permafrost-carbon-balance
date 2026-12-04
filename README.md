# Tibetan permafrost carbon balance

Research outputs for **A robust eastern CO₂ sink and quantified interior detection limit in Tibetan permafrost**, by Haidi Yang, Masoud Rostami, Bijan Fallah and Li-Yun Fu. The study covers the permafrost region of the Qinghai–Tibetan Plateau from 2001 to 2025. Negative net ecosystem exchange (NEE) denotes land uptake. Carbon budgets are in Tg C yr⁻¹ and areal flux intensities in g C m⁻² yr⁻¹.

The directory contains author-derived aggregate results from the December 2026 submission package, together with an independent Python verification script written for this release. The original model-training, flux-processing and figure-generation source files were unavailable in that package. The verification script starts from the published-table values. Upstream measurements and spatial data can be obtained from their providers using [the source guide](SOURCES.md).

## Check the results

With Python 3.8 or later, run the following command. It uses only the standard library.

```sh
python3 verify_results.py
```

The script checks file hashes and annual carbon-balance closure, reproduces the mean disturbance-adjusted plateau budget (−20.60 Tg C yr⁻¹), counts the specifications satisfying each recorded criterion, checks regional exclusion folds and recalculates confusion-matrix rates. It also compares all 31 tabulated warming cases across the CSV and JSON forms. These cases are conditional warming experiments. Blank fields record unavailable estimates. A standalone checksum check is available with `shasum -a 256 -c SHA256SUMS`.

## Data guide

| Tables | Statistical outputs |
| --- | --- |
| S4, S9 | Annual NEE, gross primary production, ecosystem respiration, fire, thaw-slump release, and aggregate budget. S9 contains the original `headline_E0_primary_2001_2025` block. |
| S10, S13, S17 | Aggregate validation metrics for tower/chamber configurations, sensitivity to attribution variants, and site-weighting tests. |
| S15, S19 | Annual east and west regional series, and the 15-stream regional comparison. S19 identifies study variants, shared-tower upscalers, inversions and Earth system models. |
| S20, S22 | Elevation and environmental bins, and simulated tower placements with modelled variance reductions and minimum detectable fluxes. |
| S24–S27 | Eight fold rows (one baseline and seven regional exclusions), 50 model specifications, 24 synthetic-tower trials, confidence metrics and elevation profiles. |
| S28–S29 | Warmed flux estimates, changes in regional budgets, altitude of the zero crossing and area-of-applicability diagnostics. S29 includes 100 m elevation profiles where supplied. |

**Regional-series caveat.** Averaging the 25 `Primary` annual values in S15 gives −21.817 Tg C yr⁻¹ in the east and +0.295 in the west. The `Primary_E0_Anchored` summary row in S19 gives −22.03 and +1.31, respectively. The source package supplies both sets of values and does not establish the reason for their difference. Cite the relevant table when using a regional figure. The independent script reports both estimates.

## Methods and provenance

The primary NEE estimate anchors the carbon-balance identity `NEE = ecosystem respiration − gross primary production`. Adding regional wildfire and retrogressive thaw-slump emissions yields the disturbance-adjusted plateau budget. S4 values are rounded, so closure is checked at their displayed precision. The east–west division uses 94° E. The multiverse varies site inclusion, row/site weighting, closure estimator and mask/disturbance choices. Synthetic tower records in S26 evaluate detection and false positives for specified placements and injected regimes. S22 and S26 use different experimental setups for minimum detectable flux and report their results separately.

The CSV files retain the corresponding submission tables. S9 contains the selected summary block described above, and S27 and S29 retain their scientific content with execution-time metadata omitted. `SHA256SUMS` records the public file bytes. Source citations and original provider conditions apply to upstream data. The release does not redistribute original flux observations, borehole measurements, site-level literature records or gridded provider products.
