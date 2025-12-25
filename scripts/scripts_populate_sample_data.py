from __future__ import annotations

from pathlib import Path

base = Path("sample_data")
base.mkdir(exist_ok=True)
(base / "sample.txt").write_text("Hello world\nThis is Localpedia\n", encoding="utf-8")
(base / "sample.md").write_text("# Sample\nLocalpedia sample data\n", encoding="utf-8")
print("Sample data populated.")