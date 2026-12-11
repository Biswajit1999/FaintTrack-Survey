# Research evidence database

The database builder recreates the SQLite snapshot from the original GitHub Actions artifacts, not fabricated records. ZIP digests are fixed in build.py, all source members are hashed, and foreign-key and SQLite integrity checks are performed. The normalized tables preserve exposure metadata, image provenance, candidate decisions, injections, target controls, point classifications, terrain metrics and fusion metrics where applicable. The shared schema has 15 tables; only tables relevant to this laboratory contain observational records. The optional repository index includes Markdown documents and versioned result JSON/CSV files.

## Reconstruct
Download ZIP artifacts from these runs, naming them github-actions-artifact-<id>.zip in an artifacts directory:
- Artifact 16494578884 (see corresponding run under Actions)
- Artifact 16496099924 (see corresponding run under Actions)
- Artifact 16496692513 (see corresponding run under Actions)
- Artifact 16496262600 (see corresponding run under Actions)

    python database/build.py fainttrack --artifacts artifacts --out runs/research.sqlite --repo .

Dependencies: Python 3.10+, NumPy. Existing output files are not overwritten. Artifacts have finite retention; preserve authorized original ZIPs locally. If an artifact is missing or expired, the build fails instead of inventing data. A new retrieval may produce a distinct checksum and needs a new versioned record. The live repository document index reflects the checkout being built, so its database hash may differ from the original offline snapshot.

## Query
    SELECT name,evidence,run_url FROM experiment;
    SELECT path,sha256 FROM source_file;
    SELECT path FROM knowledge_document WHERE content LIKE '%uncertainty%';
    SELECT * FROM injection_summary;
    SELECT candidate_id,score,disposition FROM candidate;
The raw point coordinates remain in source native CRS units; conversion factors are stored per patch. A record is not a confirmed discovery or a calibrated measurement merely because it is in the database.
