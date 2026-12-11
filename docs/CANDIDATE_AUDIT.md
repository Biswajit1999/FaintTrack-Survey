# Candidate audit — 2019-05-29 ZTF pilot

The four unreviewed tracks from [run 48734634014](https://github.com/Biswajit1999/FaintTrack-Survey/actions/runs/48734634014) were inspected using the actual downloaded artifact (ID 16496099924). The registered cube SHA-256 is 21b6496630b7cfd3879d28db3c7c3183b7285b4889e2399762f6e1efcb04e5db. The image shape is 4×100×99, baseline 0.0879051 d.

| ID | Score | Initial x,y (px) | Minimum edge distance (px) | Decision |
|---|---:|---|---:|---|
| 0 | 112.3804 | 4,4 | 4 | Reject edge gate |
| 1 | 58.9142 | 4,5 | 4 | Reject edge gate |
| 2 | 46.5759 | 8,4 | 4 | Reject edge gate |
| 3 | 44.1014 | 4,8 | 4 | Reject edge gate |

Visual inspection of the actual four registered frames shows a persistent bright positive/negative structure in the lower-left corner and an adjacent rectangular dark region. The four apparent motions remain in or converge on that structure; they are not four independently credible moving sources. The real maximum score 112.3804 is comparable to the three permutation maxima 112.3988, 113.9052 and 105.2870; two exceed the real score. With three non-independent controls this is a diagnostic, not a calibrated p-value. The observed morphology is consistent with a subtraction or edge artifact, but the underlying mechanism has not been independently verified using native masks and science/reference frames.

A retrospective 10-pixel edge margin rejects all four from promotion. This is a conservative quality decision, not a claim that every near-edge source is false. The original unreviewed candidate list is preserved. No known-object crossmatch or independent orbit was obtained for these rejected tracks. The new candidate_audit.py records trajectory minimum edge distance and the permutation maxima, without silently deleting candidates.

    python candidate_audit.py runs/real_images --out runs/candidate_audit

Future survey validation must freeze masks and margins before examining independent fields. Zero promoted candidates from this pilot is a valid negative result, not evidence that the sky region contains no moving objects.
