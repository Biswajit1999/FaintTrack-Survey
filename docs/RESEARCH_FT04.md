# FT-04: temporal holdout diagnostic

Frozen analysis on the three previously inspected ZTF field-nights already preserved in docs/data. Use the first three epochs for position and velocity selection; score the fourth at the fixed predicted position. Compare stationary and moving templates on a shared valid support. Fixed Gaussian width 1.2 pixels, endpoint grid -6 to +6 pixels at step 2, robust per-frame scaling and matched filtering. Evaluate full finite support and a training-only artifact mask (12 robust units, dilation 2, 23×23 erosion). The fourth epoch's finite support is known, but not its intensity during selection. Report all selected tracks and held-out scores plus descriptive spatial ranks. No false-alert probability, new-object confirmation or independent-field claim. This is a retrospective diagnostic, not a calibrated discovery test.

Execution: `python temporal_holdout.py --out ft04_diagnostics.json`. Results must be obtained from the actual workflow.
