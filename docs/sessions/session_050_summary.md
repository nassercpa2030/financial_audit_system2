# Session 050 Summary

## Version
- V.2.6.1 — Trial Balance Retention & Archive Strategy Foundation

## What changed
- Added a first archive/retention workflow for trial balance versions.
- Added file-level archive metadata fields so each file can track:
  - archive status
  - archive timestamp
  - archive manifest path
  - final normalized JSON path
  - supporting-documents archive path
  - retained versions count
- Added trial-balance-version archive metadata fields so the current version can track:
  - storage mode
  - archived timestamp
  - final JSON path
  - archive manifest path
- Added a new archive service workflow that:
  - keeps all TB versions during work
  - on archive, retains only the current version
  - exports the current standardized TB to JSON
  - compresses the current original TB file to gzip
  - deletes previous TB version files and records
  - optionally zips supporting documents if present
  - writes an archive manifest JSON
  - closes the file and logs the change technically
- Added automatic restore support when a current stored TB path points to a gz archive, so the app can temporarily restore the file when needed.
- Added archive summary information and an archive action button to the file overview page.
- Updated app version to V.2.6.1.

## Important notes
- This is an archive/retention foundation, not the final long-term document-management solution.
- The workflow is intentionally focused on trial-balance lifecycle first.
- Supporting-document archiving is best-effort and will archive known supporting directories if they exist.
