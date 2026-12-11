# Mathematical and computational foundations
**FaintTrack Survey — Biswajit Jana.** Technical notes; AI-assisted draft for review.

## 1. Observational coordinates and time
An exposure is represented by an image \(D_i(x,y)\), observation time \(t_i\), WCS \(W_i\), mask \(M_i\), and a calibrated variance map \(V_i\) when available. The FITS WCS maps pixel centres to celestial coordinates; reprojecting to a reference grid changes the sampling and covariance. Let \(t_0\) be the first epoch; MJD is JD minus 2400000.5. The approximate midpoint of a UTC exposure with a verified start time is \(t_{\rm mid}=t_{\rm start}+t_{\rm exp}/(2\times86400)\) in days. Never add this correction to a time that already represents the midpoint.

For a small field the tangent-plane displacement satisfies
$$\Delta \xi \simeq (\alpha-\alpha_0)\cos\delta_0,\qquad \Delta\eta \simeq \delta-\delta_0.$$
Use full spherical/WCS transformations for actual measurements. The reference-image pixel coordinates are not a substitute for a celestial orbit. The rate reported in pixels/day cannot be compared directly with arcsec/hour without a WCS Jacobian. A local Jacobian \(J=\partial(\xi,\eta)/\partial(x,y)\) in arcsec/pixel gives \(\boldsymbol\mu=J\boldsymbol v/24\) in arcsec/hour.

## 2. Kinematic grid
A short-baseline trial uses
$$\boldsymbol r_i=\boldsymbol r_0+\boldsymbol v(t_i-t_0).$$
Acceleration and parallax can invalidate this model over longer arcs. For a square velocity grid with spacing \(\Delta v\) per coordinate and baseline \(T\), the maximum nearest-grid endpoint displacement is \(T\Delta v/\sqrt{2}\). Require that bound to be smaller than a chosen PSF fraction. If \(T=0.0879051\) d and \(\Delta v=22.7518\) px/day, the bound is 1.414 px, which is relatively coarse against the nominal Gaussian FWHM \(2.355(1.2)=2.826\) px. This pilot grid is for feasibility, not precision astrometry.

For an isotropic Gaussian PSF of standard deviation \(\sigma\), the normalized overlap with a displaced template is approximately
$$\rho(\boldsymbol d)=\exp[-\|\boldsymbol d\|^2/(4\sigma^2)].$$
This follows by integrating the product of two equal Gaussians. It describes template mismatch under continuous independent noise, not interpolation, trailing or undersampling. Motion during a single exposure also broadens the effective PSF: for a uniform linear trail of length \(L\), the additional variance along the trail is \(L^2/12\).

## 3. Difference images and noise
A simplified difference product is \(D=S-K*R-B\) where \(S\) is a science image, \(R\) is a reference, \(K\) matches PSFs and scales, and \(B\) is a background correction. Under independent science/reference pixels the variance includes the convolved reference variance; however shared reference images and resampling correlate both pixels and epochs. Positive/negative dipoles may indicate registration or subtraction residuals. Strong finite pixels are not necessarily trustworthy. Use native masks, inspect science and reference frames, and check saturation, bad pixels, boundaries and nearby bright sources.

The current pilot normalizes each frame with
$$m_i=\operatorname{median}(D_i),\qquad s_i=1.4826\operatorname{median}|D_i-m_i|,\qquad Z_i=(D_i-m_i)/s_i.$$
MAD scaling is robust but not a full photometric calibration. In particular \(s_i\) is not a pixel-dependent variance map and dividing by it does not whiten the data.

## 4. Matched filters and optimal flux
For a known position and a normalized sampled PSF \(p_{ij}\), with background-subtracted pixel values \(d_{ij}\), assume independent Gaussian noise with variance \(v_{ij}>0\), common flux \(F\), and a known PSF. Minimize
$$\chi^2(F)=\sum_{ij\in\mathcal V}(d_{ij}-Fp_{ij})^2/v_{ij}.$$
Differentiation gives
$$\hat F=\frac{\sum p_{ij}d_{ij}/v_{ij}}{\sum p_{ij}^2/v_{ij}},\qquad \sigma_F=\left(\sum p_{ij}^2/v_{ij}\right)^{-1/2}.$$
For general covariance \(C\), replace sums by \(\hat F=(p^\top C^{-1}d)/(p^\top C^{-1}p)\) and \(\sigma_F^2=(p^\top C^{-1}p)^{-1}\). If a background must be fitted, include background columns in the design matrix; do not pretend it is known. The implemented photometry assumes independent variances. The current detection statistic is instead a robustly scaled Gaussian-filtered stack and is **not** this formal SNR.

## 5. Coherent stacking and trial multiplicity
For independent equal-quality observations and perfect alignment, SNR improves approximately as \(\sqrt N\); shared reference noise, interpolation and exposure-dependent PSFs reduce or modify this gain. A nominal threshold of five in the current robust score is not a Gaussian five-sigma detection. If \(K\) independent tests each have tail probability \(p\), the chance of at least one exceedance is \(1-(1-p)^K\). The actual search has highly correlated trials; effective trial count is not simply the grid size times the pixel count. Empirical null experiments must repeat the *entire* search, including selection and deduplication. Report field/night-level false detections, not just pointwise score tails.

## 6. Candidate quality and astrometric diagnostics
For a trajectory in an \(N_x\times N_y\) cutout, use a conservative margin
$$d_{\rm edge}=\min_i\{x_i,y_i,N_x-1-x_i,N_y-1-y_i\}.$$
The pilot audit rejects promotion when \(d_{\rm edge}<10\) pixels. This margin is a retrospective quality screen, not an independently calibrated threshold. Compare temporal permutation maxima to the real peak; large values even after shuffling suggest poor discrimination. A persistent dipole or corner structure is an artifact warning, not a valid orbit. Inspect multi-epoch stamps, archive masks, science/reference images and independent nights. Check point-source morphology, predicted topocentric ephemerides and apparent rates. All four original pilot tracks failed the edge screen.

For angular comparison use spherical separation
$$\cos\theta=\sin\delta_1\sin\delta_2+\cos\delta_1\cos\delta_2\cos(\alpha_1-\alpha_2),$$
or stable vector cross/dot methods. Propagate astrometric covariance and timing uncertainty; a positional match at one epoch is not sufficient. A credible new object requires independent measurements and appropriate orbit determination; a dwarf-planet interpretation additionally requires physical and dynamical evidence.

## 7. Recovery and uncertainty
The observed recovery fraction for \(k\) of \(n\) trials is \(\hat p=k/n\). The Wilson interval at normal quantile \(z\) has centre \((\hat p+z^2/(2n))/(1+z^2/n)\) and half-width \(z\sqrt{\hat p(1-\hat p)/n+z^2/(4n^2)}/(1+z^2/n)\). It assumes independent binomial trials. Repeated injections on the same field violate that assumption; treat the pilot intervals as illustrative. For credible survey completeness, inject native-detector flux with realistic PSFs/noise, sample independent fields and nights, and resample independent groups. A zero-injection local match rate is not a global false-alarm rate.

## 8. Reproducible validation ladder
1. Unit-test deterministic signs, transforms and flux estimators.
2. Compare against synthetic truth with disjoint development and test seeds.
3. Recover a predeclared known object on actual data, including failures.
4. Test native-mask-aware injections and null searches on independent nights and fields.
5. Review candidate stamps and crossmatch positions/rates with independent ephemerides.
6. Report null results; only promote candidates after independent observations and review.

## Further reading
- ZTF data processing: https://doi.org/10.1088/1538-3873/aae8ac
- ZTF IRSA documentation: https://irsa.ipac.caltech.edu/Missions/ztf.html
- FITS WCS: https://www.atnf.csiro.au/people/mcalabre/WCS/
- Minor Planet Center: https://minorplanetcenter.net/
- JPL Horizons: https://ssd.jpl.nasa.gov/horizons/
