# FT-02: artifact-aware projected detection

Research lead: Biswajit Jana. AI-assisted development. Executed exploratory experiment on original run 48734634014 artifact, not an independently confirmed discovery.

The stationary projection removes temporal mean but does not remove variable artifacts. Mask pixels where the absolute robust-normalized frame value exceeds 12 in any epoch, dilate by two iterations, then erode the common support by 23×23 to cover all possible templates. These retrospective settings were developed on the same field. Freeze the mask before artificial injections. Compare raw/projected filters with full/masked domains and explicitly report the common-area recovery and survey-area loss.

On 96 trajectories reused at each of four amplitudes (384 injections), 88/96 locations are in the common mask. The valid centers decrease from 5929 to 5152. Projected un-injected maximum decreases from 1094.8775 to 4.77618, while raw maximum remains 5.99520. On the common 88 locations at amplitudes 1,2,4,8, raw recovers 21,85,88,88; projected before masking 0,0,0,0; projected after masking 10,61,86,88. The mask remedies an observed failure but does not outperform raw filtering. The metric is a field-specific competing maximum, not a false-alert probability. Masking can remove true sources; fixed pre-injection masking is optimistic. Next gate: freeze settings, apply to independent field-nights, recompute masks after injections, report area-aware recovery and calibrated false-alerts. Compare to established bright-source masking and ZTF quality gates (Masci et al. 2019, https://doi.org/10.1088/1538-3873/aae8ac).

Reproduce: python artifact_mask_benchmark.py github-actions-artifact-16496099924.zip --out artifact_mask_results.json
