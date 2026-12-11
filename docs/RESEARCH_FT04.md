# FT-04: temporal holdout diagnostic

Frozen analysis on the three previously inspected ZTF field-nights already preserved in docs/data. Use the first three epochs for position and velocity selection; score the fourth at the fixed predicted position. Compare stationary and moving templates on a shared valid support. Fixed Gaussian width 1.2 pixels, endpoint grid -6 to +6 pixels at step 2, robust per-frame scaling and matched filtering. Evaluate full finite support and a training-only artifact mask (12 robust units, dilation 2, 23×23 erosion). The fourth epoch's finite support is known, but not its intensity during selection. Report all selected tracks and held-out scores plus descriptive spatial ranks. No false-alert probability, new-object confirmation or independent-field claim. This is a retrospective diagnostic, not a calibrated discovery test.

Execution: `python temporal_holdout.py --out ft04_diagnostics.json`. Results must be obtained from the actual workflow.

## Executed results

The three training-mask moving selections yielded held-out scores 0.3122, 0.6816 and 0.4540 for fields 535, 728 and 770. The high full-domain scores on fields 728/770 are consistent with artifact domination, not confirmed moving sources. The masked and full-domain maxima may be different tracks. No calibrated false-alert probability or new object.

[Verified execution](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48851969458) · [Archived summary](../results/ft04_summary.json).
