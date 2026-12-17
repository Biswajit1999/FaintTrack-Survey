# FaintTrack: a reproducible framework for testing faint moving-source detection in archival difference images

**Biswajit Jana — research lead; draft for human review.** AI-assisted development and drafting. Not submitted, not peer reviewed.

## Abstract
A reproducible moving-source search requires reliable archive access, image registration, an explicit trial-motion grid, positive controls and a measured selection function. We implement a transparent Gaussian-filtered motion-aligned stack, conditional PSF flux estimation and provenance recording. An initial public ZTF archive query returned 152 quality-filtered metadata records across 22.0165046 days, with zero rejected rows after retrieval. Ten offline verification tests passed for the archive-enabled revision. These results demonstrate archive metadata retrieval and computational verification, not an astronomical discovery. Further experiments evaluate registered difference images, injected trajectories and known-object positions; results are to be incorporated only after execution and review.

## 1. Introduction
Coherent motion stacking can reveal a signal below single-epoch detection thresholds, but interpolation, search multiplicity, reference-image artifacts and trajectory uncertainty alter the noise model. A scientifically useful pipeline must measure failures and recovery on held-out observations. The proposed contribution is an auditable workflow with quantitative comparisons at fixed empirical false-detection rates; novelty is not established.

## 2. Data and provenance
ZTF public archive metadata: single r-band science products, INFOBITS=0, object image type, fixed IRSA example coordinate (255.57691°, 12.28378°), JD interval 2458630–2458660. This field is an archive-access pilot rather than a representative sky survey. Response SHA-256: 19439b7134fec433122f4cb44c9875e68e551ef8078dc5869ccd5f4b253f68d4. Full query and retrieval timestamp are preserved in the linked run. No raw collaboration data were used.

## 3. Methods
Linear displacement on a short baseline is parameterized by x(t)=x0+vx(t-t0), y(t)=y0+vy(t-t0). Images are aligned on a common celestial WCS, robustly scaled per epoch and shifted under each trial velocity. A Gaussian filter and empirical robust scale yield a ranking statistic, not a Gaussian detection significance. Conditional native-grid PSF photometry estimates flux using inverse-variance weighting when a valid independent-noise model is provided. A separate image validation pilot injects Gaussian peaks into registered backgrounds; the injections do not model detector-level photon noise. The known asteroid Masci provides a targeted positive-control experiment rather than a blind discovery.

## 4. Verified preliminary results
| Evidence | Result | Interpretation |
|---|---:|---|
| Archive metadata records | 152 | exposure products, not confirmed objects |
| Baseline | 22.0165 days | full metadata span |
| Rejected rows | 0 | schema/quality checks, not pixel validation |
| Offline tests | 10/10 | archive-enabled revision |
| New astronomical objects | not established | no claim |

Execution evidence: https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48731585488 and https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48731585498 . The manuscript should be updated from reviewed image-level validation outputs, not anticipated results.

## 5. Limitations and publication gate
Archive masks, per-epoch PSFs, photometric scale, correlated noise, trial multiplicity and independent fields must be addressed. Known-object recovery requires ephemeris and visual inspection. An unmatched candidate is not a new object; independent observations and orbit determination are necessary. A dwarf-planet designation also requires dynamical and physical evidence. No publication-ready novelty or discovery claim is made.

## References and availability
ZTF archive and program interface: https://irsa.ipac.caltech.edu/Missions/ztf.html ; https://irsa.ipac.caltech.edu/docs/program_interface/ztf_api.html . IRSA MOST: https://irsa.ipac.caltech.edu/applications/MOST/instructions.html . JPL Horizons: https://ssd.jpl.nasa.gov/horizons/ . Add a verified peer-reviewed literature review before submission. Source code and tests are versioned in this repository. Record a fixed code tag, archive products, environment and verified figures before manuscript release.

## Executed image-level pilot: documented failure
The first image-level run ([48733780624](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48733780624)) passed 13 offline tests but produced zero consecutive four-exposure windows under the preselected span rule. No images were downloaded in that attempt. Inspection of the raw archive response showed a dense same-detector sequence of 143 exposures on 2019-05-29, spanning about 126.58 min. The corrected design samples nonconsecutive exposures at approximately uniform time intervals. Any subsequent result must be labeled exploratory because the selection rule was revised after examining metadata, not pixels.

The first known-asteroid execution ([48734222983](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48734222983)) passed 15 offline tests but failed at MOST table parsing: the delivered columns were ra_obj, dec_obj and obsjd rather than the display-table columns ra_obs, dec_obs and mjd_obs. The parser now accepts both explicit schemas and records the source time column without claiming verified mid-exposure timing. No asteroid recovery was measured in the failed attempt.

## Executed real-image and injection-recovery pilot
The corrected cadence experiment succeeded ([run 48734634014](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48734634014)), including 16 passing offline tests. Four real r-band ZTF difference images were registered over 0.0879051 d (126.58 min); the resulting 4×100×99 pixel cube had a common finite-pixel fraction of 0.99. The blind exploratory grid produced four unreviewed tracks. These are not known or new objects until independently evaluated.

| Injected normalized peak | Recovered / 8 | Fraction |
|---:|---:|---:|
| 0 | 0 | 0.000 |
| 1 | 0 | 0.000 |
| 2 | 5 | 0.625 |
| 4 | 8 | 1.000 |
| 8 | 8 | 1.000 |

This measures recovery of artificial Gaussian motion on one registered real background, not detector-level survey completeness. The same eight locations are reused across amplitudes; nominal binomial intervals are descriptive and neglect dependence. The zero-injection matches are local control matches, not a global false-alarm rate. Candidate tracks remain unreviewed. Machine-readable evidence: results/ztf_image_pilot.json. The run artifact retains acquisition checksums and figures. The earlier failed experiment is preserved for audit.

## Candidate disposition and negative result
Inspection of the actual run 48734634014 artifact found all four candidate trajectories at a minimum edge distance of 4 px. All remain near a persistent positive/negative corner residual. The maximum real score (112.3804) was exceeded by two of three time-permuted maxima (112.3988,113.9052,105.2870). A retrospective 10-pixel edge quality screen rejects all four from promotion. No discovery is claimed. This is an important negative result, not calibrated false-alarm inference. See docs/CANDIDATE_AUDIT.md and results/ztf_candidate_review.csv.

## Known-object diagnostic: negative recovery result
The second attempt of run 48734872215 returned 34 metadata rows; eight distinct dates were scored, with zero passing the predeclared criterion. Predicted V magnitude ranged from 22.76 to 23.16 and the maximum target score was 2.4294. This is a negative result, not a successful positive-control recovery. The separate brighter-target design is motivated by predicted apparent brightness and keeps the criterion unchanged. See results/masci_known_object.csv and .json.

### Brighter-control follow-up
Run 48737375221 returned 18 metadata rows but no eligible exposures under the predeclared magnitude/selection criteria; no images were scored. This is a target-selection failure, not a measured detection fraction. The 19-test software verification completed successfully in run 48737375187. A magnitude-qualified known-object recovery remains required.

## New exploratory research benchmark (2026-12-11)

[FT-01 research question](../docs/RESEARCH_QUESTION_FT01.md): ordinary versus stationary-projected matched filtering. On one real ZTF background, 24 injections per amplitude recovered 10,23,24,24 for the ordinary score and 0 at all amplitudes for projection; the competing projected maximum was 1094.88. This negative result motivates time-varying nuisance rejection.

No originality or external-validation claim; independent confirmatory experiments are required.

## FT-02 — stronger exploratory comparison

artifact-aware masking restores projected-filter injection recovery but does not beat the ordinary filter. See [FT-02 protocol](../docs/RESEARCH_FT02.md). Same previously examined data; independent confirmation and originality assessment remain pending.

## Related work and methodological comparison (2026-12-17)

- Heinze, A., Metchev, S. & Trollo, J. (2015), *Digital Tracking Observations Can Discover Asteroids Ten Times Fainter than Conventional Searches*, AJ 150, 125. [Preprint](https://arxiv.org/abs/1508.01599). Motion-aligned stacking is established; compare recovery at matched trial volume and empirical false-alert rate rather than claiming novelty from stacking alone.
- Masci, F. J., et al. (2019), *The Zwicky Transient Facility: Data Processing, Products, and Archive*, PASP 131, 018003. [DOI](https://doi.org/10.1088/1538-3873/aae8ac). Defines the survey processing context and native moving-object pipeline; our cutout experiments are not a substitute for its quality controls or independent orbit linkage.
- Zackay, B., Ofek, E. O. & Gal-Yam, A. (2016), *Proper Image Subtraction—Optimal Transient Detection, Photometry, and Hypothesis Testing*, ApJ 830, 27. [DOI](https://doi.org/10.3847/0004-637X/830/1/27). Provides a statistical reference under explicit noise, sampling and registration assumptions. Our empirical filtered-stack ranking is not the same statistic and must not be interpreted as calibrated significance.
- *TRANSLIENT: Detecting Transients Resulting from Point-source Motion or Astrometric Errors* (2024), AJ. [DOI](https://doi.org/10.3847/1538-3881/ad408d), [preprint](https://arxiv.org/abs/2403.09771). Motivates competing point-source and astrometric-residual models; derivative fitting in FT05 is not a validated implementation of TRANSLIENT. Compare methods on held-out fields with known-object and artifact controls.

Search terms: asteroid digital tracking, ZTF pipeline, proper image subtraction, TRANSLIENT astrometric errors. Publication records and abstracts screened; no exhaustive review or originality claim. AI-assisted literature annotation. No additional observations or computations are reported here.
