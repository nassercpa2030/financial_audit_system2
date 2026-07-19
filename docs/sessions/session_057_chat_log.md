# Session 057 Chat Log

## User direction
- Start the next package immediately.
- Include these fixes inside the package:
  - gross profit under total cost of sales
  - provisions created during the year = closing provision creditor balance - opening provision creditor balance
  - default zakat period for a 31-12-2025 file should start on 01-01-2025 with 365 days
  - year length logic should be file-level, with reviewer override for extended/short years
  - equity page needs review
  - zero-value rows should not appear by default

## Assistant execution summary
- Updated income statement ordering and section emission logic.
- Corrected adjusted-profit provision-created rule.
- Rebuilt zakat period calculation and exposed file-level override controls.
- Reworked equity closing bridge to align better with the balance sheet.
- Applied zero-row hiding across statement and note outputs.
- Added/updated tests and verified the suite passes.
