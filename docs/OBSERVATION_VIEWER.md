# Observational website workspace

The main site no longer uses synthetic starfields or injected sources. It contains all 12 registered difference-image epochs from the original pilot and two subsequently acquired ZTF fields. Data are checksum-verified against Actions artifacts 16496099924 and 16534931343. Each gzip JSON contains original per-product URLs and hashes, WCS header, MJD UTC, shape and little-endian float32 pixel data. Original registered float64 cube precision is reduced to float32 for browser delivery. Native variance and quality masks are not present in these exports. Source data are from the ZTF archive at NASA/IPAC IRSA.

The browser normalizes each exposure using the median and 1.4826 MAD, displays a clipped grayscale view, and optionally computes an equal-weight, bilinearly translated mean using true time offsets. A pixel is retained only if every sampled epoch is finite. The controls do not constitute a calibrated moving-object search, detection probability, flux measurement or discovery. The original pilot's rejected track positions are rendered on the actual first frame with a clear rejection label.

Run `python docs/assets/verify_observations.py` to validate all static bundles; `python -m http.server 8000 --directory docs` to view locally. To reconstruct from the exact downloaded workflow archive, use `python docs/assets/export_observations.py archive.zip pilot --out pilot.json.gz` (or field728/field770). The educational model source remains available in Git history and the assets directory, but is not loaded by the observational homepage.

Data source: https://irsa.ipac.caltech.edu/Missions/ztf.html . This is an archival snapshot, not a live survey feed.
