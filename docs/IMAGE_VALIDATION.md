# Image-level validation protocol (exploratory)
The original archive pilot returned 152 metadata records. Metadata availability alone is not evidence of a detection.

The new real_image_pilot.py makes a bounded request for same-field, same-detector, same-band ZTF difference-image FITS cutouts around the fixed public API example coordinate. Windows are selected using metadata alone: four distinct, approximately evenly spaced epochs, span 0.04–1.5 days, longest available span first, at most three windows and twelve image requests with 12 MB per request. Unsuccessful downloads are recorded. Actual difference images, not science images, are required. Raw received FITS and SHA-256 hashes are saved in an artifact; avoid publishing raw data without confirming rights.

The rate grid spans ±6 reference pixels across the observing baseline in each direction with a step of two pixels, a small exploratory domain and not a physically complete asteroid survey. Empirical score threshold 5 is not a Gaussian five-sigma probability. The eight injected positions are reused across amplitudes 0,1,2,4,8 on one registered real background. The reported nominal Wilson intervals assume independent trials; here that assumption is not satisfied and the intervals are descriptive only. Archive-specific science/difference masks and variance models are not yet incorporated. Injecting after reprojection does not reproduce detector PSF, flux calibration or shot noise. The first candidate list is unreviewed; no discovery is claimed.

## Known-object recovery gate
Use NASA IRSA MOST to obtain a predeclared known object's predicted positions and relevant ZTF images: https://irsa.ipac.caltech.edu/applications/MOST/instructions.html and https://irsa.ipac.caltech.edu/applications/MOST/MOSTProgramInterface.html . Use actual mid-exposure times and topocentric JPL Horizons coordinates when needed. Independently verify the predicted track and astrometric solution, image masks and photometry before assigning a match. A targeted recovery is distinct from a blind search. Independent nights and orbit fitting remain mandatory for discovery.

## Reproduce
    python real_image_pilot.py --out runs/real_images

Sources: https://irsa.ipac.caltech.edu/docs/program_interface/ztf_metadata.html ; https://irsa.ipac.caltech.edu/ibe/cutouts.html ; https://ssd.jpl.nasa.gov/horizons/

## Recorded failure and correction
The first execution ([run 48733780624](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48733780624)) produced zero eligible consecutive four-exposure windows and no attempted image downloads. The diagnostic ZIP contained the 152-row response; 143 records belonged to field 535, CCD 11, quadrant 3, on 2019-05-29, spanning approximately 126.58 minutes. The revised algorithm selects four nonconsecutive time-spaced records within an allowed span using metadata only. This is an exploratory design correction, not an observed detection. Preserve the original failed artifact and evaluate the revised run independently.
