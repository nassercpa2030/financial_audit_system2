# Session 038 Summary

- Started architectural refactor to reduce oversized service/template files.
- Extracted trial balance preview/Excel parsing logic from `app/services/file_service.py` into new `app/services/tb_parser_service.py`.
- Kept `FileService` as the main coordinator/facade so routes do not need to change in this phase.
- Split `templates/files/detail.html` into partial templates under `templates/files/partials/` while preserving the existing section logic.
- Added `.gitignore` to exclude Python cache files and local virtualenv folders from future clean project snapshots.
- Prepared project packaging to avoid shipping `__pycache__` and `*.pyc` artifacts in the next zip.
