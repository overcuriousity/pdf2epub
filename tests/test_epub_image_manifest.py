from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

from PIL import Image

from modules import mark2epub


class ImageManifestTest(TestCase):
    def test_mixed_case_image_extensions_are_manifested_without_renaming(self):
        images = {
            "Photo.JPG": ("JPEG", "image/jpeg"),
            "Diagram.PnG": ("PNG", "image/png"),
            "control.png": ("PNG", "image/png"),
        }
        with TemporaryDirectory() as directory:
            work_dir = Path(directory)
            image_dir = work_dir / "images"
            image_dir.mkdir()
            for filename, (image_format, _) in images.items():
                Image.new("RGB", (4, 4)).save(image_dir / filename, format=image_format)
            (work_dir / "chapter.md").write_text(
                "# Photos\n\n"
                "![Photo](images/photo.jpg)\n\n"
                "![Diagram](images/Diagram.PnG)\n\n"
                "![Control](images/control.png)\n",
                encoding="utf-8",
            )
            output = work_dir / "book.epub"
            with patch("builtins.input", side_effect=[""] * 7 + ["n"]):
                mark2epub.main([str(work_dir), str(output)])

            with ZipFile(output) as epub:
                self.assertCountEqual(
                    [name for name in epub.namelist() if name.startswith("OPS/images/")],
                    [f"OPS/images/{name}" for name in images],
                )
                chapter = ElementTree.fromstring(epub.read("OPS/s00000-chapter.xhtml"))
                self.assertCountEqual(
                    [img.attrib["src"] for img in chapter.findall(".//{http://www.w3.org/1999/xhtml}img")],
                    [f"images/{name}" for name in images],
                )
                package = ElementTree.fromstring(epub.read("OPS/package.opf"))
                manifest = {
                    item.attrib["href"]: item.attrib["media-type"]
                    for item in package.findall(".//{http://www.idpf.org/2007/opf}item")
                    if item.attrib["href"].startswith("images/")
                }
                self.assertEqual(manifest, {f"images/{name}": kind for name, (_, kind) in images.items()})
