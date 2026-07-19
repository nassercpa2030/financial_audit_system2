# Session 057 Summary

## Version
- V.3.0.1 — Statement ordering + zakat period logic + equity/zero-row cleanup

## What changed
- Moved **مجمل الربح** to appear immediately after **إجمالي تكلفة المبيعات** inside the operating section of the IFRS 18 income statement.
- Rebuilt the income-statement row assembly so empty zero sections are not emitted by default.
- Fixed financing classification so financing-income rows are no longer forced into financing-expense classification.
- Added **gross profit** to the profit tab and hid zero-value profit-tab rows by default.
- Reworked **المخصصات المكونة خلال العام** in the adjusted-profit engine to use:
  - closing creditor provision balance
  - minus opening creditor provision balance
  - with display only for the positive created amount.
- Limited automatic adjusted-profit keyword scanning to income-statement rows so balance-sheet rows do not create duplicate adjustment matches.
- Applied the project rule that **zero-value rows are hidden by default** in:
  - adjusted-profit additions/deductions
  - zakat-base additions/deductions
  - equity statement movement rows
  - profit tab
- Rebuilt zakat period logic so the default normal period is:
  - same-file full period
  - start = previous-year same date + 1 day
  - end = file period end
  - days counted inclusively
- For a file ending **31/12/2025**, the zakat period now becomes:
  - start = **01/01/2025**
  - end = **31/12/2025**
  - days = **365**
- Replaced the fixed-rate shortcut with the proportional rule:
  - `zakat = base × 2.5% × (actual_days ÷ 354)`
  - and display the derived effective rate (for example ~2.578% for 365 days).
- Added file-level zakat-period controls to the profile page:
  - normal year
  - extended year
  - short year
  - optional manual zakat period start date
- Added database/model support for:
  - `zakat_period_mode`
  - `zakat_period_start_override`
- Rebuilt the equity statement to use the rendered financial-position equity closing values as the closing bridge source, reducing the prior mismatch/confusion.
- Hid zero movement rows in the equity statement so only effective movements remain visible.
- Updated automated tests to cover:
  - gross-profit placement / summary path
  - positive provision-created logic
  - 365-day zakat period default
  - equity bridge alignment

## Important notes
- The balance-sheet page was intentionally left stable except for upstream link consistency; user feedback confirmed it is in a good state.
- Equity is improved materially, but still may need a later professional refinement pass for richer decomposition of reserve transfers, distributions, and capital changes when more explicit source tagging is available.
- The default zakat-period logic is now more accurate, and reviewer override is available at file level for long/short years.
- Zero rows are hidden by default unless a future explicit requirement says a specific zero row must still be shown.
