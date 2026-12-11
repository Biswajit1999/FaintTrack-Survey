# Predeclared targeted known-asteroid diagnostic

Target: asteroid (438973) Masci, the worked example in the ZTF DR6 archive documentation: https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr06/src/dr06.html . Search the published example date range 2018-03-17 to 2018-12-31 using IRSA MOST (https://irsa.ipac.caltech.edu/applications/MOST/MOSTProgramInterface.html). Select the first eight distinct UTC dates by metadata, one product per date, before examining images. Use the documented mid-exposure prediction columns.

Request a 70 arcsec difference-image cutout at each predicted position, no science-image substitution. Apply Gaussian smoothing and an empirical robust background scale. Record maximum score within two reference pixels of the predicted position and eight offset-control local peaks. The exploratory positive criterion is score >=5 and greater than every control. Preserve all failed downloads and non-detections. At least three scoreable dates are required to consider the diagnostic executed. Even if the criterion is passed, do not call this independent orbital recovery, astrometric confirmation or a calibrated false-positive rate. Archive mask, image quality, predicted uncertainty and independent ephemeris comparison are outstanding.

    python known_object.py --out runs/known_object

This provides a reproducible positive-control experiment; the asteroid is already known, and cannot count as a discovery.

### Live schema observation
The first MOST response used ra_obj, dec_obj and obsjd. The revised parser accepts this schema and converts JD to MJD without an unverified half-exposure correction. Predictions are evaluated only as supplied by MOST; independent topocentric ephemerides and verified exposure midpoints remain necessary for astrometric interpretation. See run 48734222983 for the preserved parser failure.
