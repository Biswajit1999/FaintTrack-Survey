# First public archive pilot: ZTF metadata and temporal coverage
This is an archive-access test, not a search for a specific asteroid or a discovery. The fixed sky coordinate is the example in the official IRSA API documentation; the 30-day JD interval is an exploratory historical window chosen for a bounded public request. It is not a known-object ephemeris.

    python ztf_archive.py --ra 255.57691 --dec 12.28378 --jd-start 2458630 --jd-end 2458660 --band zr --out runs/ztf_pilot

The query returns candidate science exposure metadata, requires INFOBITS=0, keeps one band and deduplicates product identities. Product URLs are constructed according to the documented filename rule. Exposure-start JD is converted to mid-exposure MJD by adding half the exposure duration. Preserve the response hash and query URL. Zero rows are a valid metadata outcome, not a detection result.

Next gate: inspect actual difference-image availability, mask bits, calibrated units, PSF and WCS, select a short contiguous group and a known moving target with a topocentric ephemeris. Only then prepare actual difference-image cutouts and run the existing search. Do not download science images as substitutes for differences. The metadata script deliberately does not download images or select a target by looking at detection outcomes.

## Sources
- IRSA API: https://irsa.ipac.caltech.edu/docs/program_interface/ztf_api.html
- Product naming: https://irsa.ipac.caltech.edu/docs/program_interface/ztf_metadata.html
- ZTF DR6 documentation (timing, product descriptions): https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr06/src/dr06.html

The example coordinate and constructed URLs are not assertions of accessible difference files. Record HTTP failures rather than synthesizing observations.
