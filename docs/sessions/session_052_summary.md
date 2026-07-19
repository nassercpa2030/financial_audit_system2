# Session 052 Summary

## Version
- V.2.6.3 — Statement & Notes Structure with Reporting Profile Foundation

## What changed
- Added file-level reporting profile settings:
  - country_code
  - reporting_framework
  - tax_profile
  - retained_earnings_method
- Added a new profile form inside the file workspace to edit these settings from the UI.
- Rebuilt the balance-sheet builder to read hierarchy directly from the standardized model (main -> sub -> detail) instead of relying only on note payload totals.
- Added retained earnings injection logic into equity using the selected retained-earnings method.
- Rebuilt the income-statement builder to structure rows by IFRS 18 categories and subcategories using standardized-model data.
- Added raw numeric summary values for income statement outputs so other statements can consume them safely.
- Improved note-group matching to support keyword-based grouping and row de-duplication within a note.
- Added a basic tax-profile switch to the zakat note so non-zakat files can suppress the zakat note logically.
- Refined statement/note presentation templates and added a profile-specific workspace view.
- Updated app version to V.2.6.3.

## Important notes
- This package focuses on statement/note structure and reporting profile readiness, not final printable disclosure polish.
- The balance-sheet equation now uses display-oriented assets/liabilities totals with equity linkage, but full accounting accuracy still depends on the standardized model and future note-specific builders.
- Zakat, fixed assets, and cash flow still need deeper domain-specific builders later.
