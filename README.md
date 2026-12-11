# FaintTrack Survey
Research lead: Biswajit Jana (proposed attribution; review and approve before publication).
AI-assisted initial implementation. No discovery claimed.
## Purpose
Search time-resolved astronomical difference images for faint moving Solar System objects using a transparent shift-and-stack matched filter. Start with known-object recovery, then blind injection/recovery, then independent observations. A moving-source candidate is not a dwarf planet.
## Run
Python 3.10+. From this directory:
    python -m venv .venv
    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python fainttrack.py demo --out runs/demo
    python fainttrack.py ingest manifest.csv --out runs/real.npz
    python fainttrack.py search runs/real.npz --out runs/real --vmax 4 --step 0.5
    python fainttrack.py match runs/real/candidates.csv ephemerides.csv --out runs/real/matches.csv
Activate the virtual environment before installing. On Linux/macOS: source .venv/bin/activate; Windows PowerShell: .venv\Scripts\Activate.ps1.
## Data contract
manifest.csv columns: path,mjd,source_url. Use local, background-subtracted DIFFERENCE FITS images with celestial WCS and a common photometric scale, same band, similar PSF, accurate UTC mid-exposure MJD, and a single small overlapping sky region. Select a science extension using --hdu. Source URL is provenance, not fetched automatically. Do not substitute raw images. Input mask/variance extensions are not yet ingested; NaNs are respected. Restrict to small cutouts, approximately 128–256 pixels. Reprojection introduces correlations; scores are ranking statistics, not calibrated significances. Default grid in reference pixels/day, not arcsec/hour.
## Archive starting points
IRSA ZTF: https://irsa.ipac.caltech.edu/Missions/ztf.html
NOIRLab Astro Data Archive: https://astroarchive.noirlab.edu/
Minor Planet Center: https://minorplanetcenter.net/
JPL Horizons: https://ssd.jpl.nasa.gov/horizons/
Use archive metadata to select same-filter exposures over a short interval; download difference images if available. Confirm archive rights, masks, WCS, time standard and flux units. No live archive retrieval or catalog match has been run.
## Matching
ephemerides.csv columns: object_id,ra_deg,dec_deg,mjd (predicted topocentric coordinates at the reference epoch and relevant observatory). Match radius defaults to 3 arcsec; account for ephemeris and astrometric uncertainty, and compare predicted motion manually. A missing match is not evidence of novelty. No orbit fit is implemented.
## Outputs
candidates.csv, diagnostics.png, summary.json. Synthetic demo truth is recorded separately. All outputs are unreviewed. Search reports a finite permutation control, not a false-alarm probability. No automatic MPC submission.

## Scientific documentation

![Architecture](docs/figures/workflow.svg)

- [Research protocol](docs/RESEARCH_PROTOCOL.md)
- [Data selection and acquisition guide](docs/DATA_GUIDE.md)
- [Analysis architecture](docs/ARCHITECTURE.md)
- [Research integrity and reproducibility](docs/REPRODUCIBILITY.md)
- [Targeted PSF photometry](photometry.py): conditional flux estimation and Wilson confidence intervals.

Run `python benchmark.py` for the synthetic completeness smoke test. The repository does not contain a confirmed object discovery or a survey-calibrated false-positive rate.

## Public-data pilot

[ZTF archive metadata and cadence pilot](docs/ARCHIVE_PILOT.md). This stage verifies metadata access, not detection or discovery.

## Independent measurement checks

[Image-level validation protocol](docs/IMAGE_VALIDATION.md): real difference cutouts and exploratory injection/recovery, with explicit discovery gates.

## Research manuscript and benchmark

[Predeclared known-object experiment](docs/KNOWN_OBJECT.md) and [preliminary manuscript draft](manuscript/DRAFT.md). Verified evidence only; not a submitted paper.
