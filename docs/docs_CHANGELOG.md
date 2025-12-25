# Changelog

## 0.2.0 - 2025-12-01
- Added OCR (pytesseract) with languages toggle
- Added parsers for .xlsx (openpyxl), .csv, .pptx (python-pptx); .doc experimental via textract
- Improved search filters (ext, folder, modified) and presets
- Optional precise highlight via FTS snippet()
- FTS5 tokenizer set to unicode61 by default (configurable)
- Added dark theme QSS and custom QSS support
- Integrated watchdog for real-time incremental indexing (optional)
- View Data dialog with stats, history, export/import config

## 0.1.0 - 2025-12-01
- Initial release of Localpedia
- Basic indexing (.txt, .md), optional .docx/.pdf
- SQLite FTS5 line-level index, accent-insensitive option using second FTS
- UI with search, results, detail context, database menu, settings, progress
- Save/Not save modes, view data, clean
- Logging, tests, CI, PyInstaller packaging