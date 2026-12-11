"""Targeted PSF photometry for a hypothesized linear trajectory.
Independent Gaussian pixel noise, known normalized PSF, known sky background,
common flux units. Formal uncertainty is conditional on these assumptions.
"""
import numpy as np

def gaussian_template(shape, x, y, sigma):
    if sigma <= 0 or not np.isfinite(sigma):
        raise ValueError("sigma must be finite and positive")
    yy, xx = np.indices(shape, dtype=float)
    # Continuous unit-integral Gaussian sampled at pixel centers.
    # Undersampling and edge truncation require a proper pixel-integrated PSF.
    return np.exp(-((xx-x)**2+(yy-y)**2)/(2*sigma**2))/(2*np.pi*sigma**2)

def trajectory_flux(images, variance, times, x0, y0, vx, vy, sigma=1.5,
                    backgrounds=0.0, radius_sigma=4):
    """Estimate common total flux and standard error for a supplied track."""
    d = np.asarray(images, float)
    v = np.asarray(variance, float)
    t = np.asarray(times, float)
    if d.ndim != 3 or v.shape != d.shape or t.shape != (len(d),) or len(d)<2:
        raise ValueError("Need matching image/variance cubes and >=2 times")
    if not np.isfinite(t).all() or np.any(np.diff(t)<=0):
        raise ValueError("Times must increase")
    if not np.isfinite([x0,y0,vx,vy,sigma,radius_sigma]).all() or sigma<=0 or radius_sigma<=0:
        raise ValueError("Invalid track or PSF")
    b = np.broadcast_to(np.asarray(backgrounds,float), (len(d),))
    yy, xx = np.indices(d.shape[1:])
    numerator, denominator, epochs = 0.0, 0.0, []
    for i, dt in enumerate(t-t[0]):
        x, y = x0+vx*dt, y0+vy*dt
        p = gaussian_template(d.shape[1:],x,y,sigma)
        good = (np.isfinite(d[i]) & np.isfinite(v[i]) & (v[i]>0)
                & ((xx-x)**2+(yy-y)**2 <= (radius_sigma*sigma)**2))
        if not np.isfinite(b[i]) or not np.any(good):
            epochs.append(False)
            continue
        num = np.sum(p[good]*(d[i][good]-b[i])/v[i][good])
        den = np.sum(p[good]**2/v[i][good])
        numerator += float(num); denominator += float(den); epochs.append(bool(den>0))
    if denominator<=0 or sum(epochs)<2:
        raise ValueError("Insufficient valid PSF support")
    flux = numerator/denominator
    error = 1/np.sqrt(denominator)
    return dict(flux=flux, formal_error=float(error),
                conditional_snr=float(flux/error), valid_epochs=sum(epochs))

def wilson_interval(successes, trials, z=1.959963984540054):
    if not (isinstance(trials,(int,np.integer)) and isinstance(successes,(int,np.integer))
            and trials>0 and 0<=successes<=trials and np.isfinite(z) and z>0):
        raise ValueError("Require integer counts, 0 <= successes <= trials")
    p=successes/trials
    den=1+z*z/trials
    center=(p+z*z/(2*trials))/den
    half=z*np.sqrt(p*(1-p)/trials+z*z/(4*trials*trials))/den
    return max(0.0,float(center-half)), min(1.0,float(center+half))
