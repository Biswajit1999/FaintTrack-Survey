# Archival observation selection and data acquisition

## Scientific scope
Short-baseline linear-motion search for faint point sources in difference images. Begin with same-band overlapping observations of a known minor planet, ideally independently catalogued. Do not confuse a candidate tracklet with a confirmed object, an orbit, or a dwarf planet. A linear sky trajectory is only an approximation over a limited interval.

## Archive and provenance

1. Visit the [ZTF image service](https://irsa.ipac.caltech.edu/onlinehelp/ztf/ztf/overview.html). Select a small sky footprint, filter, field and time range. Inspect the coverage and availability of public difference products. The archive DOI is [10.26131/IRSA539](https://www.ipac.caltech.edu/doi/irsa/10.26131/IRSA539).
2. Retrieve difference images, corresponding science/reference images, image masks and metadata when available. Inspect file headers, units, pixel scale, astrometric solution and exposure start/end. Preserve original URLs and identifiers. Verify product semantics in the [ZTF data processing paper](https://doi.org/10.1088/1538-3873/aae8ac).
3. Use [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) or appropriate MPC services to obtain predicted coordinates and apparent motion for known objects from the correct observing location at UTC mid-exposure. Store epoch, observatory, target identifier and uncertainty. The present positional matching routine does not perform orbit determination.
4. Crop overlapping cutouts with WCS intact. Mark masked pixels as NaN in a derived copy; retain original masks and record every conversion. The current ingest routine does not automatically interpret archive-specific masks or variance extensions. Do not assume all difference-image pixels are valid.
5. Populate manifest.csv using actual paths, UTC MJD and product URLs. Never reuse the example placeholder as a real observation. Use at least four independent epochs; choose cadence and grid from the expected motion.
6. Run ingest, then search, then match. Examine individual difference and science images, not only the coadd. Record rejected tracks and likely artifacts.

## Archive pilot acceptance criteria (provisional)
- Four or more useful epochs with common sky coverage, verified time standard and celestial WCS.
- Known target located away from masks and image edges; all expected positions remain inside the search region.
- At least one independent known-target recovery within a predefined spatial and rate tolerance appropriate to the actual astrometry and grid.
- Empirical recovery-versus-flux curve from injections into real backgrounds, with uncertainty and a zero-injection control.
- No claims of novelty until independent nights, ephemeris review, orbit assessment and outside review.

## Grid construction
If baseline T is in days, grid step dv in pixels/day and candidate rate lies anywhere in a square cell, endpoint mismatch is at most T*dv/sqrt(2). Choose dv such that this is below a chosen fraction of PSF FWHM. For FWHM 2.8 px and T=1 day, an endpoint mismatch budget of 0.7 px implies dv <= 0.99 px/day. This is a calculation, not a measurement.

## Literature
Digital tracking is an established method, not a novel invention of this project. See Heinze et al., The Flux Distribution and Sky Density of 25th Magnitude Main Belt Asteroids (2019), https://doi.org/10.3847/1538-3881/ab48fa. The proposed research contribution is a tested uncertainty-aware selection function and robust comparison to baselines, not merely rediscovering stacking.
