# Predeclared targeted known-asteroid diagnostic

Target: asteroid (438973) Masci, the worked example in the ZTF DR6 archive documentation: https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr06/src/dr06.html . Search the published example date range 2018-03-17 to 2018-12-31 using IRSA MOST (https://irsa.ipac.caltech.edu/applications/MOST/MOSTProgramInterface.html). Select the first eight distinct UTC dates by metadata, one product per date, before examining images. Use the documented mid-exposure prediction columns.

Request a 70 arcsec difference-image cutout at each predicted position, no science-image substitution. Apply Gaussian smoothing and an empirical robust background scale. Record maximum score within two reference pixels of the predicted position and eight offset-control local peaks. The exploratory positive criterion is score >=5 and greater than every control. Preserve all failed downloads and non-detections. At least three scoreable dates are required to consider the diagnostic executed. Even if the criterion is passed, do not call this independent orbital recovery, astrometric confirmation or a calibrated false-positive rate. Archive mask, image quality, predicted uncertainty and independent ephemeris comparison are outstanding.

    python known_object.py --out runs/known_object

This provides a reproducible positive-control experiment; the asteroid is already known, and cannot count as a discovery.

### Live schema observation
The first MOST response used ra_obj, dec_obj and obsjd. The revised parser accepts this schema and converts JD to MJD without an unverified half-exposure correction. Predictions are evaluated only as supplied by MOST; independent topocentric ephemerides and verified exposure midpoints remain necessary for astrometric interpretation. See run 48734222983 for the preserved parser failure.

## Executed Masci result and brighter-control design
The second attempt of [run 48734872215](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48734872215) succeeded in retrieving and scoring eight images, but none exceeded the predeclared criterion. The highest target score was 2.4294. Inspection of the actual MOST metadata found predicted V magnitudes 22.76–23.16. These are predicted V values, not measured ZTF magnitudes. The low apparent brightness is a plausible contributor to the non-recovery; timing, PSF, masks and calibration remain unresolved. Preserve the negative result in results/masci_known_object.csv and .json. A second, prospectively selected brighter-control experiment uses asteroid Ganymed, 2019 May 1–June 30, and predicted V magnitude 15–19, with the original score criterion and one exposure per date. No claim that this date window contains eligible observations until the archive responds.

    python known_object.py --object Ganymed --start '2019 05 01' --end '2019 06 30' --vmag 15 19 --out runs/bright_control
