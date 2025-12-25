# Localpedia Architecture

Goals:
- Windows desktop (PySide6), offline, local full-text search, Unicode-friendly.
- SQLite FTS5 per-line index with highlight similar to Wikipedia.
- Save vs Not save DB modes, settings, view data, clean, watcher (optional).

Modules:
- core/db.py
  - SQLite schema, including FTS5 tables lines_fts and lines_fts_norm with tokenize=unicode61 (configurable).
  - settings, search history, stats, JSON export/import for settings/history.
  - Search supports optional snippet() usage for precise highlights.

- core/indexer.py
  - Index folders or single file; supports .txt, .md; optional .docx, .pdf, .xlsx, .csv, .pptx; experimental .doc; OCR for images via pytesseract.
  - Incremental based on mtime + sha256(content).
  - Accent-insensitive mode creates normalized FTS.

- core/file_parsers.py
  - Encoding via chardet; readers for formats above; OCR with pytesseract (requires external Tesseract).

- core/watcher.py
  - watchdog-based filesystem observer to reindex on create/modify/move.

- core/highlight.py
  - Uses FTS snippet HTML when enabled; fallback to regex highlighter (accent-insensitive approximate).

- ui/*
  - main_window: layout, status bar, indexing thread, start watcher.
  - search_bar: query + filters (ext, folder, modified since), presets save/restore.
  - results_view: list with highlighted lines, metadata.
  - detail_panel: context lines and actions.
  - settings_dialog: configure folders, file types, OCR, tokenizer, snippet usage, theme (light/dark/custom), watcher.
  - database_menu + view_data_dialog: DB mode switch, detailed stats, history, export/import.

Tokenizer & Unicode:
- FTS5 'unicode61' tokenizer by default. 'simple' optional via settings (requires DB recreate to take effect).

Highlight optimization:
- Optional 'use_fts_snippet' uses snippet() to mark hits precisely.

Watcher:
- Disabled by default; enable in Settings. Runs with low overhead; indexes changed files incrementally.

Limitations:
- .doc support experimental (textract and external dependencies).
- OCR quality depends on Tesseract models; install language packs for vie, chi_sim/tra.