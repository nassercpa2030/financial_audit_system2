# Session 085 Summary

- Continued the decomposition pass with a stricter single-purpose focus.
- Split `app/services/statements/note_mapping_registry.py` into dedicated parts for models, financial-position notes, income-statement notes, note network, and lookup logic, while keeping the original module as a compatibility wrapper.
- Split `app/repositories/access_control_repository.py` into focused repository parts for roles/permissions, users/teams, classification paths, and organization lookup, with the original file preserved as a wrapper.
- Split `app/core/access_control.py` into role codes, permission groups, and defaults/role-permission assignments, while preserving the original import path.
- Split `app/api/file_routes_trial_balance_parts/upload_and_structure.py` into separate upload and structure handlers with a shared request/context helper.
- Split `app/services/tb_parser/preview_builder.py` into payload-building and standardized-preview modules, with the original file preserved as a wrapper.
- Split `app/services/mapping/suggestions.py` into constants, helpers, classifiers, and service modules.
- Fixed a helper inheritance regression in balance-sheet builder helpers so formatting utilities remain available after the decomposition.
- Fixed a relative import issue in `upload_and_structure_parts/common.py` after the split.
- Verification: `compileall` succeeded, smoke imports succeeded, and targeted pytest suites passed (13 passed across reporting foundation, mapping workflow, tab settings/import bundle, and file detail lazy loading).
