# Session 059 Summary

## Version
- V.3.1.0 — workflow UX + standardized model export + prior-year opening comparison

## What changed
- Fixed the **bulk classification apply** flow inside the standardized model accounts/exceptions screens by making the bulk action submit the updated row selections directly after applying them.
- Added a **reopen / unarchive** action for archived files so a closed archived file can return to active work state.
- Added a new standardized-model internal tab:
  - **مطابقة الافتتاحي**
  which compares the previous closed file's final closing balances against the current uploaded trial balance opening balances.
- Built the comparison on top of:
  - same client
  - previous closed file
  - nearest prior year file when available
  - account-code-first matching with account-name fallback
- Added **Excel export** for the standardized model with the requested ordered columns, yellow formatting, totals row, frozen header, and Excel table behavior.
- Converted the file-page sidebar into an **accordion** so only one main section remains open at a time.
- Kept all routes backward-compatible and preserved the current file workspace structure.

## Important notes
- The opening comparison lives inside the standardized model as a dedicated tab, not inside the main standardized rows table.
- The reopen action changes the file back to working state without deleting archived assets.
- The standardized Excel export currently targets the standardized model main sheet first; the same pattern can now be reused for other tabs later.
