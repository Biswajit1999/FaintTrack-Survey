# FT-05: frozen-track morphology audit

Review every FT-04 moving and stationary maximum on all four actual epochs at its frozen predicted position. Fit a background plane, then a fixed Gaussian (sigma 1.2 px), then add two signed Gaussian derivatives on the same six-pixel-radius aperture. Compare descriptive residual reductions and signed amplitudes; no thresholds optimized on these data. Convert predicted registered coordinates using the stored celestial WCS and verify numerical round-trip. These are predictions, not independently measured positions. No new candidate search, ephemeris identification or confirmed discovery. Native PSF, variance and masks are not included.

ZTF data processing and candidate linking: Masci et al. 2019 https://doi.org/10.1088/1538-3873/aae8ac ; established real/bogus classification: Duev et al. 2019 https://academic.oup.com/mnras/article/489/3/3582/5554758 . Our diagnostic is not a substitute for those methods or an originality claim.

Run: `python track_morphology.py --out ft05_result.json`. No result assumed before execution.

## Executed results

All 48 track/epoch fits executed (12 trial selections, including duplicated full/masked selections). Masked moving fourth-epoch Gaussian RSS reductions were 0.297%, 1.624%, and 0.068% for fields 535, 728, and 770, respectively. Field 728 gained 38.798% additional RSS reduction from signed derivatives, consistent with non-pointlike structure but not proof of an artifact. Field 770 had negative Gaussian amplitude. No confirmed candidate. The negative-to-positive residual ratio is degenerate due to the intercept and is excluded from interpretation. WCS round-trip verifies numerical consistency only, not independent astrometry.

[Execution](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48855899287) · [Full result](../results/ft05_result.json)
