# Localpedia

Offline local file search with line-level results and highlighting (Wikipedia-like), Windows desktop, Python 3.11, PySide6, SQLite FTS5.

Key features:
- Index folders; supports .txt/.md; optional .docx/.pdf/.xlsx/.csv/.pptx; .doc experimental; OCR for images (optional).
- Line-level storage; highlight keywords; open file; context view.
- Filters by extension, folder, modified time; save filter presets.
- Database modes: Save / Not save / View data / Clean.
- Unicode-friendly; case-insensitive; accent-insensitive (experimental).
- Incremental re-index; watchdog real-time indexing (optional).
- Themes: light, dark, or custom QSS.

See docs/USER_GUIDE.md for usage and OCR/watcher notes. MIT License.