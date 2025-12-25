# User Guide

Install and Run:
- Create venv, pip install -r requirements.txt, python main.py
- Or build EXE via scripts/build_exe.bat

Indexing:
- Open Settings, add folders, choose file types (check toggles) or set explicit extensions.
- Optionally enable OCR (install Tesseract separately) and select languages (e.g., vie,eng).
- Apply to start indexing.

Searching:
- Enter query: terms or "phrases"; use OR for boolean OR (AND is default).
- Use filter controls:
  - Extension: All or specific extension (from your index)
  - Folder: All or a specific configured folder
  - Modified: Any, 1d, 7d, 30d, 365d
- Click Save preset to persist your filter selection.

Highlight:
- Default: internal regex-based highlighting.
- Enable "Use FTS snippet" in Settings for more precise highlights using SQLite snippet().

Watcher:
- Enable in Settings to index changes in real-time.

View Data:
- Database menu -> View data: show stats, file count, line count, DB size; history (Save mode).
- Export history JSON; export/import settings JSON.

OCR:
- Install Tesseract-OCR and language packs. Ensure tesseract.exe is on PATH or set pytesseract.pytesseract.tesseract_cmd.
- Supported lang codes example: vie, eng, chi_sim, chi_tra.

Privacy:
- 100% offline. No data sent out.

Reset:
- Database menu -> Clean: deletes DB (in Save mode) or clears in-memory (Not save); re-index afterwards.