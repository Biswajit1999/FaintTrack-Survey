# Research integrity and reproducibility

Research lead: Biswajit Jana. Development is AI-assisted; research claims and final authorship require human review. This repository is a development project, not a peer-reviewed publication.

## Evidence levels

- E0: theoretical calculation or design. No observations.
- E1: deterministic or seeded synthetic verification. Known simulated truth.
- E2: recovery of a published reference result or a calibration against an independent standard.
- E3: independent held-out real-data validation with uncertainty, selection effects and baseline comparisons.
- E4: scientifically defensible new finding, independent review and appropriate dissemination.

Never promote a result on the basis of a single attractive plot. Separate synthetic truth, real observations, inferred parameters and untested hypotheses. Preserve failed analyses and rejected candidates. Do not place unpublished collaborator data, personal information or credentials in this public repository.

## Data and run record

For each run retain the date/time in UTC, product IDs, data source, access and processing versions, checksums, software dependencies, configuration, code commit, masks, random seed, outputs, uncertainty and interpretation. Record exclusions and the reason for each exclusion. Large data remain in local ignored directories; publish only authorized, documented derivatives.

## Statistical practice

Freeze analysis decisions before examining holdout results. Prefer a baseline with identical inputs and splits. Report effect size and confidence intervals, not significance alone. Count the actual independent experimental units (nights, fields, acquisitions, targets), not adjacent correlated pixels. Treat exploratory and confirmatory tests separately. Archive null results. Do not claim independent observations where multiple products derive from the same exposure or reference.
