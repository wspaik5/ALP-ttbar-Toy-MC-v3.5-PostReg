# ALP-ttbar Toy MC v3.5 — Post-Registration

**Combined and Two-Stage Discriminators with the Measured Fit Term: Results of the Registered Run**

- DOI: [10.5281/zenodo.24917540](https://doi.org/10.5281/zenodo.24917540)
- Pre-registration: [10.5281/zenodo.24857386](https://doi.org/10.5281/zenodo.24857386)
- Predecessor: v3.4 post-registration, [10.5281/zenodo.24827079](https://doi.org/10.5281/zenodo.24827079)
- Date: 2026-12-07
- Author: W. S. Paik (Independent Researcher, Auckland, New Zealand)

A toy Monte Carlo study (displaced ALP → e⁺e⁻ in tt̄), not a detector simulation.

## Result

**Registered verdict: NOT SUPPORTED.** Gates G0, G1 and G2 passed. Three of four Core predictions were confirmed; C3 was refuted: at x = 0 in arm M the two-stage scheme at ε* = 0.95 gives mean UL_2s/UL_full = 1.0135 against the registered margin 1.01. All four Secondary and both Diagnostic predictions were confirmed.

| Quantity (arm M, means over seeds 50–99) | Value |
|---|---|
| Combined-discriminator gain g_comb, x = 0 (C1) | 0.00009 |
| f_fit at ε* = 0.95, x = 0 (C2) | 0.029 |
| UL_2s / UL_full at ε* = 0.95, x = 0 (C3) | **1.0135** (margin 1.01, refuted) |
| UL_pos / UL_2s at ε* = 0.95, x = 200 (C4) | 1.0390 |
| f_fit at ε* = 0.99, x = 0 (S1) | 0.661 |

The margins were fixed before any combined or two-stage quantity existed for the registered seeds and are not changed. Interpretation, possible implications and future directions are in the PDF; the implications section is post hoc interpretation, not a registered result.

## Execution

The pre-registration was published first. The registered runner (`run_v35_prereg.py`, MD5 `a748663ac862f0180b2de29888a7e784`, unchanged) was then run on seeds 50–99. A first execution left no result file (`registered_run_attempt1_interrupted.log`); the second, identical execution completed in about 486 s and produced all results. Details are in Section 2 of the PDF.

## Files

| File | Content |
|---|---|
| `ALP-ttbar_Toy-MC_v3.5_Post-Registration_..._2026-12-07.pdf` | Post-registration document |
| `v35_prereg_results.json`, `v35_prereg_per_seed.csv`, `v35_prereg_prediction_scorecard.csv` | Registered outputs |
| `registered_run.log`, `registered_run_attempt1_interrupted.log` | Logs of the completed run and of the first execution |
| `repro_check.json` | Check run from a fresh copy after the registered run (not a second registered run): per-seed and scorecard CSV byte-identical |
| `generate_v35_postreg.py` | PDF generator (reads the registered outputs) |
| `run_v35_prereg.py` | Registered runner (unchanged) |
| `analytic_expectations_v35.json` | Analytic expectation frozen before the run |
| `v34_prereg_per_seed.csv`, `run_v34_prereg.py`, `run_v33_prereg.py`, `fitterm_v33.py` | Unchanged v3.4 and v3.3 reference data and modules (MD5-verified) |
| `run_v32_prereg.py`, `pileup_v32.py`, `v32_prereg_per_seed.csv` | Unchanged v3.2 modules and reference data (MD5-verified) |
| `frozen/` | `endcap_sim.py`, `mtag_v24.py`, `mtag_v22.py` (MD5-verified, unchanged since v3.0) |

## Reproduce

```
pip install numpy scipy matplotlib reportlab
python run_v35_prereg.py     # about 7–8 min on 2 cores; writes the three registered outputs
python generate_v35_postreg.py
```

## MD5

```
8f511fe828b801c9bd3d431532629e52  v35_prereg_results.json
6159dffd3e3e4651a17d98203c2bbb6f  v35_prereg_per_seed.csv
6893df3f3091d00b2a03bf3e5c79b614  v35_prereg_prediction_scorecard.csv
a748663ac862f0180b2de29888a7e784  run_v35_prereg.py
7daa81b2723a1c13df68ee69b428c2d0  frozen/endcap_sim.py
39451a2189d71ec4a9d5990eacb54c6e  frozen/mtag_v24.py
a687701efe4476a999e27b32341c8c39  frozen/mtag_v22.py
51e2c30b8e1def3406c2d1864024d42a  run_v34_prereg.py
67444f7365bf1d6f2375a4cae515c9a1  run_v33_prereg.py
c80d86b3a01469ac8c8edd3104b2f4f2  fitterm_v33.py
c6b7c539ffcaa6fa348953913330dfe4  run_v32_prereg.py
86c676c5600ce758d711be87b880bb4a  pileup_v32.py
bde41591685eeb83ae2201b8327fd635  v34_prereg_per_seed.csv
79950becaef018b35be41a5cea174c26  v32_prereg_per_seed.csv
0c1a96245ea3b93e46dd5b23bcf902dc  analytic_expectations_v35.json
```

PDF SHA-256: `c907e9cb59f16b6a8201fbc170cef8de020f7488501a8e1302092a198a2c0176`

## License

Text and figures: CC BY 4.0. Code: MIT.
