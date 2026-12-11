# Research question FT-01 — motion-dependent rejection of time-variable subtraction artifacts

**Research lead: Biswajit Jana.** AI-assisted method development. Exploratory design; not a discovery claim.

## Literature and unresolved question
Synthetic tracking and stationary-source subtraction are established, not inventions of this project. Existing literature includes the following:
- Zhai et al., synthetic tracking: https://doi.org/10.1088/0004-637X/792/1/60
- GPU-based detection in targeted exoplanet surveys: https://academic.oup.com/mnras/article/521/3/4568/7081357
- Survey-wide nonlinear digital tracking: https://www.sciencedirect.com/science/article/pii/S2213133725000605
- Mean removal and noise whitening in track-before-detect: https://pmc.ncbi.nlm.nih.gov/articles/PMC6027654/
- Translient stationary-versus-motion hypothesis testing: https://arxiv.org/abs/2403.09771

A narrower candidate problem is to quantify when time-variable subtraction residuals defeat motion-dependent stationary-template rejection on real ZTF backgrounds, then evaluate calibrated nuisance rejection at equal empirical false-alert rates. A preliminary search does not establish literature novelty.

## Measurement model
Let the registered time stack be d = A + Fp_v + e, where A is a stationary image repeated at every epoch, p_v a moving template, F a peak amplitude and e residual noise. With equal variance and Q = I - 11^T/N in time, projecting removes exactly constant A. The conditional matched-filter score is
$$S_v=\frac{(Qp_v)^T Qd}{\|Qp_v\|}.$$
The unprojected comparator is $p_v^T d/\|p_v\|$. The ratio $\|Qp_v\|/\|p_v\|$ describes ideal template signal-to-noise retention under independent equal-variance noise. Projection is not whitening of actual ZTF residuals.

## Executed benchmark
Use the real registered cube from run 48734634014 / artifact 16496099924. Exact 23x23 common finite support, Gaussian sigma 1.2 px truncated to radius 5, 48 endpoint displacement trials, seeded 24 tracks at each amplitude (1,2,4,8), integer trajectory shifts and a maximum over the entire search. Each method must exceed its own un-injected field maximum and recover position and endpoint within the specified tolerances. The same field and injection locations are reused; this is not an independently calibrated false-alert experiment.

Observed raw/projection null maxima 5.9952 and 1094.8775, respectively. Explicit template dot products independently reproduced both maxima. The projected peak window contains normalized pixels down to -1538.49. The static rejection exposes a large time-variable residual; its physical origin requires native masks and reference/science inspection. Retained template norm ranges 0.377–0.810 across the grid. Raw recovery counts 10,23,24,24 of 24; projected 0,0,0,0. Preserve this negative result.

## Confirmatory pipeline, next gate
1. Select independent ZTF field-nights using metadata only; freeze data manifest and record exclusion reasons.
2. Native masks, photometric scale, PSF and variance; verify timing and WCS. Preserve rejected data.
3. Baselines: raw matched filter, static projection, robust per-pixel temporal residual model, local covariance weighting, conventional shift-stack and established catalog linking.
4. Freeze nuisance-model hyperparameters on development fields; evaluate whole-field empirical false alerts and injected flux/rate completeness on disjoint fields. Use field-level bootstrap, report throughput, speed, brightness and artifact strata. No candidate promotion based on score alone.
5. Require brighter known-asteroid positive control, independent topocentric ephemerides and independent-night observations for candidate confirmation.
6. Decide if there is a publishable quantitative contribution only after replicating against the literature and strong baselines. No novel astronomical object is established.

Reproduce: obtain the original image-validation artifact ZIP from https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48734634014 and run:
    python projection_benchmark.py github-actions-artifact-16496099924.zip --out projection_full.json
