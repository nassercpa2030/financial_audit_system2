# Session 051 Summary

## Version
- V.2.6.2 — Archive Visibility, Standardized Model Memory & Review UX

## What changed
- Added archive visibility inside the file workspace through a dedicated Archive subpage and richer overview archive details.
- Added archive visibility inside the Technical Console with a new Archives tab.
- Added downloadable archive assets from the UI for:
  - archive manifest
  - final standardized-model JSON
  - current compressed original TB file
  - supporting-documents archive when available
- Added a new searchable memory layer `standardized_account_memory` seeded from the archived standardized model JSON.
- Updated runtime tab suggestion logic to consult standardized-model memory before conventional classification memory.
- Added a new Technical Console tab for standardized-model memory.
- Added bulk exclusion / bulk re-include actions for initial analysis rows.
- Added scroll preservation support for row include/exclude actions so the reviewer stays near the same row after refresh.
- Added zebra-row styling for tables and improved visual hierarchy for statement rows.
- Added a Home button to file detail and client detail pages.
- Updated app version to V.2.6.2.

## Important notes
- This package improves review UX and memory/search behavior without changing the core accounting logic.
- Standardized-model memory is seeded during archive retention, so its effect grows as archived files accumulate.
- Bulk exclusions are implemented for the initial-analysis exclusion workflow first.
