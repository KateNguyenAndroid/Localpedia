# Developer Guide

Requirements:
- Windows 10/11
- Python 3.11

Optional external tools:
- Tesseract OCR (for OCR): install from https://github.com/UB-Mannheim/tesseract/wiki and add tesseract.exe to PATH, or set pytesseract.pytesseract.tesseract_cmd.

Setup:
- python -m venv .venv && .venv\Scripts\activate
- pip install -r requirements.txt
- scripts\dev_run.bat

Building:
- scripts\build_exe.bat (bundles assets and sample_data)
- Output: dist\Localpedia.exe

Notes:
- FTS5 unicode61 tokenizer used by default; switching tokenizer requires recreating FTS tables (use Clean).
- Optional parsers require their libs; toggled in Settings.

OCR:
- Install Tesseract-OCR and desired language packs (vie, eng, chi_sim, chi_tra).
- In Settings enable OCR and configure languages (comma-separated, mapped to Tesseract codes).

Watcher:
- Enable in Settings to auto-reindex modified/created files.

Filters & Presets:
- Use filter controls on the search bar (extension, folder, modified). Click "Save preset" to persist.

Troubleshooting:
- If PyInstaller fails for heavy libs, ensure versions in requirements, and update PyInstaller hooks.