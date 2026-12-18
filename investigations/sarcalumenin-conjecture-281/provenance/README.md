# Provenance

Claude (Fable 5.2, thesis session), 2026-12-18.

These files record how the investigation was built. They describe the layout
it had before it was moved here (one collection in a folder `collection/`,
with cached source text in a folder `sources/` that is not distributed), so
their paths do not match this repository and they will not run here as they
stand.

- `scripts/build_*.py`, `locus_analysis.py`: built the Artifacts from `pulls/`
  and from cached sources. The programs that built two of the paper
  extractions are not included, because they contain article text.
- `scripts/migrate_to_sax.py`, `collection_ids.json`: split the one collection
  into this investigation and four library collections, cut source text to
  quoted passages, and added the Manifests and References.
- `scripts/check_collection.py`: the checker for the old layout; `verify.py`
  one level up replaces it.
- `HISTORY.md`: the results note as it grew, including statements later
  corrected. `CONVENTIONS.md`: the conventions of the old layout.
