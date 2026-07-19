# Session 048 Summary

## Version
- V.2.5.4 — Financial Statement Layout & IFRS 18 Structure Refinement

## What changed
- Rebuilt balance sheet presentation hierarchy so that:
  - level 1 appears as the major section header
  - level 2 appears as a grouping header only
  - level 3 appears as the actual line item in the statement
  - group totals and section totals are shown after their child lines
- Added equity extraction directly from the standardized model instead of relying only on note payload totals, so rights/equity can appear even without dedicated note definitions.
- Rebuilt income statement display logic to follow an IFRS 18 style flow:
  - operating category
  - investing category
  - financing category
  - final result section
- Separated presentation structure from calculation logic more clearly in statement builders.
- Updated app version to V.2.5.4.

## Important notes
- This package improves statement hierarchy and layout for the balance sheet and income statement.
- It does not yet finalize the dynamic note-group engine for all notes.
- Comparative toggle logic from V.2.5.1 remains in place.
