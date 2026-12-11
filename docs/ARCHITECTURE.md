# Analysis architecture

![Workflow](figures/workflow.svg)

| Stage | Inputs | Outputs | Failure modes |
|---|---|---|---|
| Acquisition | Public products and headers | Immutable files and metadata | Missing epochs, restricted products |
| Ingest | Local difference FITS + manifest | Reprojected cube and checksum provenance | Invalid WCS, wrong units, inconsistent times |
| Detection | Cube and trial velocity grid | Ranked unreviewed candidates | Subtraction artifacts, trial multiplicity, edge masking |
| Targeted photometry | Native-grid cutouts, variance and motion | Flux and formal uncertainty | Model mismatch, correlated noise, incorrect flux scale |
| Validation | Known-object ephemerides, injections, held-out data | Recovery and false detections | Selection bias, non-independent trials |
| Review | Candidate evidence and independent epochs | Rejected or follow-up candidates | Inadequate orbit constraints |

The initial search and targeted photometry are separate. The latter assumes calibrated independent pixel variances on the input grid; do not feed interpolated images and interpret the resulting formal errors as calibrated uncertainties.
