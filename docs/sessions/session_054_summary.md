# Session 054 Summary

## Version
- V.2.7.1 — Income Statement First, Then Financial Position Refinement

## What changed
- Rebuilt the IFRS 18 income statement flow so the sequence is now:
  - operating category
  - investing category
  - financing category
  - final result section
- Added a new subtotal for **profit before financing and tax adjustments**.
- Made tax/result labels dynamic according to the file tax profile, so the statement no longer hardcodes one wording path only.
- Improved income-statement amount extraction to rely on normalized balances first, then debit/credit fallback.
- Improved notes builder to read signed balances more consistently and to add a fallback “other items within the note” group when rows remain unmatched.
- Refined balance-sheet construction after the income statement by keeping the retained-earnings injection tied to the selected method and adding a final table row for **total liabilities and equity**.
- Updated app version to `V.2.7.1`.

## Important notes
- This package focuses on the accounting output core, starting from the income statement as agreed.
- The balance sheet may still require another pass for equation refinement depending on the underlying mapped data quality and retained-earnings policy.
- This package does not yet rebuild cash flow, detailed zakat logic, or the separate fixed-assets Excel workflow.
