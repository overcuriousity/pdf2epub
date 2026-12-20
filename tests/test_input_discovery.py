"""Regression tests for #52: case-insensitive PDF and Markdown discovery."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_directory_input_accepts_uppercase_pdf(tmp_path):
    pdf2md = pytest.importorskip("modules.pdf2md")
    (tmp_path / "Book.PDF").write_bytes(b"%PDF")
    (tmp_path / "other.pdf").write_bytes(b"%PDF")
    (tmp_path / "readme.txt").write_text("x")
    queue = pdf2md.add_pdfs_to_queue(tmp_path)
    assert sorted(p.name for p in queue) == ["Book.PDF", "other.pdf"]


def test_convert_to_epub_accepts_uppercase_md(tmp_path, monkeypatch):
    from modules import mark2epub
    (tmp_path / "Book.MD").write_text("# Hi\n")
    called = []
    monkeypatch.setattr(mark2epub, "main", lambda args: called.append(args))
    mark2epub.convert_to_epub(tmp_path, tmp_path / "out.epub")
    assert called
