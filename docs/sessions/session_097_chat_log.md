User asked to start the next package focused on zakat precision and balance integration.
We analyzed the remaining failing test in `test_financial_engine_bundle_v300.py` and traced the issue to zakat-base handling of fair value reserve rows.
The builder was classifying fair-value reserve under generic reserves before the dedicated exclusion logic, and it was using opening balances for exclusions.
We fixed the ordering and switched fair-value reserve and treasury-share exclusions to closing balances.
We also added new cross-checks to compare zakat exclusions against the closing equity row.
Verification completed successfully with full test suite result: 46 passed / 0 failed.
