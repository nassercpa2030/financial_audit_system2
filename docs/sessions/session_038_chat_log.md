# Session 038 Chat Log

- User approved starting the internal refactor work.
- Focus agreed for this session: begin the structural cleanup rather than adding new business screens.
- Refactor scope for this step:
  1. extract `TBParserService` from `file_service.py`
  2. split `templates/files/detail.html` into Jinja partials
  3. add `.gitignore` and stop packaging Python cache files
- `FileService` remains the high-level entry point in this phase to keep route changes minimal and low-risk.
