"""Regression tests for #48: chapter XHTML must be well-formed."""
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules import mark2epub  # noqa: E402


def test_escaped_dollars_are_not_math(tmp_path):
    md = "It cost \\$2 billion.\n\nLater it cost \\$3,000 & more.\n\nReal math: $x^2$\n"
    xhtml, _ = mark2epub.get_chapter_XML(str(tmp_path), "ch.md", [], content=md)
    ElementTree.fromstring(xhtml)
    assert xhtml.count("<math") == 1
    assert "$2 billion" in xhtml and "$3,000" in xhtml


def test_raw_br_becomes_well_formed(tmp_path):
    md = "| a | b |\n|---|---|\n| one<br>two | three |\n"
    xhtml, _ = mark2epub.get_chapter_XML(str(tmp_path), "ch.md", [], content=md)
    ElementTree.fromstring(xhtml)
