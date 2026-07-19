# Session 037 Summary

- Applied usability/layout fixes requested during live testing.
- Compressed repeated stat-card sections into tighter inline summary chips across similar screens.
- Redesigned bulk-apply toolbars in accounts/exceptions to be cleaner and more consistent.
- Improved bulk-apply behavior so it applies to checked rows, or all visible rows when none are checked.
- Added manual trial balance row support:
  - add row under the clicked row
  - persist manual rows in current file/version
  - inline editor for manual rows in initial analysis
  - delete manual rows
- Ensured manual rows are not auto-excluded merely for being blank placeholders.
- Added database fields for manual rows on engagement files and trial balance versions.
