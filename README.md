# FaintTrack Survey

![FaintTrack Survey — archival astronomy and motion detection](docs/figures/cover.png)

**Research lead: Biswajit Jana** · Computational astrophysics · Public observational data · AI-assisted development and drafting.

FaintTrack is a reproducible research framework for finding and vetting faint moving Solar System sources in time-resolved astronomical difference images. It is not an automated discovery announcement service. A bright score, unrecognized source or unmatched candidate does not establish a new object.

[Scientific verification status](https://github.com/Biswajit1999/FaintTrack-Survey/actions/workflows/tests.yml)

## Scientific questions
- Can coherent motion alignment recover a signal below the single-frame detection threshold?
- How do real subtraction artifacts, masks, cadence and trial-grid mismatch affect false candidates?
- Can uncertainty-aware selection and independent controls make the search more reliable than uncalibrated ranking?
- Can the method recover known objects and reproduce performance on independent fields?

## Verified evidence (2026-12-11)
| Experiment | Observed result | Evidence level |
|---|---|---|
| ZTF metadata query | 152 exposure records, 22.0165 d | Actual archive metadata |
| Difference-image pilot | Four images; 126.58 min; 99% common finite pixels | Actual observational cutouts |
| Registered-background injection | 5/8 at peak amplitude 2; 8/8 at 4 and 8 | Exploratory injection |
| Initial blind search | Four high-score tracks, all near one corner | Candidate audit rejects promotion |
| Verified expanded suite | 16/16 tests | Computational |
| Confirmed new astronomical object | None | Not established |

[Machine-readable image pilot](results/ztf_image_pilot.json) · [Candidate audit](docs/CANDIDATE_AUDIT.md) · [Actual image run](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48734634014)

## Core mathematical model
Short-baseline motion:
$$x_i=x_0+v_x(t_i-t_0),\qquad y_i=y_0+v_y(t_i-t_0).$$

Under a known PSF and independent calibrated pixel noise, the conditional matched-filter flux is
$$\hat F=\frac{\sum p_{ij}d_{ij}/v_{ij}}{\sum p_{ij}^2/v_{ij}},\qquad \sigma_F=(\sum p_{ij}^2/v_{ij})^{-1/2}.$$
The current search uses robustly normalized interpolated coadds and Gaussian filtering instead of this formal likelihood. Scores are rankings, not calibrated Gaussian significance. Read the [mathematical foundations](docs/MATHEMATICAL_FOUNDATIONS.md) for derivations, velocity-grid design, covariance, astrometry and statistical limitations.

## Pipeline architecture
![Workflow](docs/figures/workflow.png)

| Module | Responsibility |
|---|---|
| ztf_archive.py | Bounded public metadata query and provenance |
| real_image_pilot.py | Time-spaced same-detector difference cutouts, WCS, injections |
| fainttrack.py | FITS ingest, coherent stacking, grid search, positional match |
| photometry.py | Conditional PSF flux estimation and Wilson intervals |
| candidate_audit.py | Conservative trajectory edge gate and permutation diagnostics |
| known_object.py | Targeted known-asteroid diagnostic with offset controls |
| benchmark.py | Synthetic completeness smoke test |

## Installation and reproduction
Python 3.10+. Clone the repository, create a virtual environment and install dependencies.

    git clone https://github.com/Biswajit1999/FaintTrack-Survey.git
    cd FaintTrack-Survey
    python -m venv .venv

Activate with source .venv/bin/activate (Linux/macOS) or .venv\Scripts\Activate.ps1 (Windows PowerShell).

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python fainttrack.py demo --out runs/demo
    python benchmark.py
    python real_image_pilot.py --out runs/real_images
    python candidate_audit.py runs/real_images --out runs/candidate_audit
    python known_object.py --out runs/known_object

Network experiments depend on public archive availability. For local data:
    python fainttrack.py ingest manifest.csv --out runs/real.npz
    python fainttrack.py search runs/real.npz --out runs/real --vmax 4 --step 0.5
    python fainttrack.py match runs/real/candidates.csv ephemerides.csv --out runs/real/matches.csv

Manifest columns: path,mjd,source_url. Use actual same-band difference FITS cutouts with verified UTC mid-exposure times, WCS, masks and flux scale. Input masks and calibrated per-pixel variances are not automatically ingested. Ephemerides columns: object_id,ra_deg,dec_deg,mjd; positional matches alone are insufficient. Rate grid is reference pixels/day, not arcsec/hour. Reprojection introduces covariance. Output data and raw downloads belong in ignored runs/ directories.

## Research documentation
| Document | Scope |
|---|---|
| [Mathematical foundations](docs/MATHEMATICAL_FOUNDATIONS.md) | Derivations, worked examples, statistical gates |
| [Research protocol](docs/RESEARCH_PROTOCOL.md) | Hypotheses, comparisons, validation ladder |
| [Data guide](docs/DATA_GUIDE.md) | Archive product selection |
| [Archive pilot](docs/ARCHIVE_PILOT.md) | Metadata and cadence |
| [Image validation](docs/IMAGE_VALIDATION.md) | Real difference images and recovery |
| [Candidate audit](docs/CANDIDATE_AUDIT.md) | Edge structure and rejection decisions |
| [Known-object diagnostic](docs/KNOWN_OBJECT.md) | Predeclared positive control |
| [Architecture](docs/ARCHITECTURE.md) | Data flow and failure modes |
| [Reproducibility](docs/REPRODUCIBILITY.md) | Integrity, uncertainty, provenance |
| [Manuscript](manuscript/DRAFT.md) | Preliminary evidence-based draft |

## Sources and limitations
IRSA ZTF: https://irsa.ipac.caltech.edu/Missions/ztf.html ; NOIRLab: https://astroarchive.noirlab.edu/ ; MPC: https://minorplanetcenter.net/ ; JPL Horizons: https://ssd.jpl.nasa.gov/horizons/ . Known-object recovery, independent fields, mask-aware calibration and orbit determination remain necessary. No discovery or publication claim. Preserve unsuccessful results and comply with archive data terms. Citation metadata is provided for review in CITATION.cff.

### Known-object diagnostic outcome
Eight Masci observations were scored; **0/8 met the detection criterion**. The predicted V magnitudes were 22.76–23.16. [Verified run](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48734872215) · [Per-night results](results/masci_known_object.csv). A separately predeclared brighter-control experiment is provided in [known-object protocol](docs/KNOWN_OBJECT.md).

### Latest verification
[19/19 tests passed](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48737375187). The Ganymed brighter-control query returned 18 metadata rows but no eligible exposure; no recovery measurement was made. [Recorded outcome](results/ganymed_control.json).

## New exploratory research benchmark (2026-12-11)

[FT-01 research question](docs/RESEARCH_QUESTION_FT01.md): ordinary versus stationary-projected matched filtering. On one real ZTF background, 24 injections per amplitude recovered 10,23,24,24 for the ordinary score and 0 at all amplitudes for projection; the competing projected maximum was 1094.88. This negative result motivates time-varying nuisance rejection.

No originality or external-validation claim; independent confirmatory experiments are required.

## Research database and website

[SQLite database construction guide](database/README.md) · [Project website source](docs/index.html) · [About / Pages configuration](docs/ABOUT.md). The database is constructed from checksum-verified original workflow artifacts. The website requires GitHub Pages to be enabled in settings.

## FT-02 — stronger exploratory comparison

artifact-aware masking restores projected-filter injection recovery but does not beat the ordinary filter. See [FT-02 protocol](docs/RESEARCH_FT02.md). Same previously examined data; independent confirmation and originality assessment remain pending.

## Frozen external validation

[FT-03 independent field-night protocol](docs/RESEARCH_FT03.md). External data access and verification are tested by the external-transfer workflow. Results are not assumed.

## FT04 observational diagnostic

The three training-mask moving selections yielded held-out scores 0.3122, 0.6816 and 0.4540 for fields 535, 728 and 770. The high full-domain scores on fields 728/770 are consistent with artifact domination, not confirmed moving sources. The masked and full-domain maxima may be different tracks. No calibrated false-alert probability or new object.

[Protocol](docs/RESEARCH_FT04.md) · [Executed result](results/ft04_summary.json) · [Workflow](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48851969458)

## FT05 observational experiment

All 48 track/epoch fits executed (12 trial selections, including duplicated full/masked selections). Masked moving fourth-epoch Gaussian RSS reductions were 0.297%, 1.624%, and 0.068% for fields 535, 728, and 770, respectively. Field 728 gained 38.798% additional RSS reduction from signed derivatives, consistent with non-pointlike structure but not proof of an artifact. Field 770 had negative Gaussian amplitude. No confirmed candidate. The negative-to-positive residual ratio is degenerate due to the intercept and is excluded from interpretation. WCS round-trip verifies numerical consistency only, not independent astrometry.

[Protocol](docs/RESEARCH_FT05.md) · [Full result](results/ft05_result.json) · [Execution](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48855899287)
