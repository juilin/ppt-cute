import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLER = ROOT / "scripts" / "make_ppt.py"


class AssemblyCLITest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.images = self.path / "images"
        self.images.mkdir()
        self.source = self.path / "slides.md"
        self.source.write_text(
            "# SLIDE 01｜Demo\n**標題**：Demo\n【VISUAL】\nLabel 「Hello」\n【SPEAKER】\nSay this.\n",
            encoding="utf-8",
        )
        self.target = self.path / "out.pptx"

    def run_assembler(self):
        return subprocess.run(
            [sys.executable, str(ASSEMBLER), "--md", str(self.source), "--images",
             str(self.images), "--output", str(self.target)],
            capture_output=True, text=True,
        )

    def test_corrupt_input_does_not_replace_existing_output(self):
        data = b"sentinel"
        self.target.write_bytes(data)
        (self.images / "SLIDE_01.png").write_bytes(b"not an image")
        run = self.run_assembler()
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("Cannot read image SLIDE_01.png", run.stderr)
        self.assertNotIn("Traceback", run.stderr)
        self.assertEqual(self.target.read_bytes(), data)

    def test_missing_image_folder_points_to_path(self):
        self.images.rmdir()
        run = self.run_assembler()
        self.assertNotEqual(run.returncode, 0)
        self.assertIn(f"Image folder not found: {self.images}", run.stderr)
        self.assertFalse(self.target.exists())

    def test_supported_image_keeps_notes_and_alt_text(self):
        Image.new("RGB", (320, 180), color="green").save(self.images / "SLIDE_01.png")
        run = self.run_assembler()
        self.assertEqual(run.returncode, 0, run.stderr)
        deck = Presentation(self.target)
        self.assertEqual(len(deck.slides), 1)
        slide = deck.slides[0]
        self.assertIn("Say this.", slide.notes_slide.notes_text_frame.text)
        self.assertIn("Hello", slide.shapes[0]._element.nvPicPr.cNvPr.get("descr"))

    def test_mislabeled_format_reports_filename(self):
        Image.new("RGB", (320, 180), color="green").save(self.images / "SLIDE_01.png", format="GIF")
        run = self.run_assembler()
        self.assertIn("SLIDE_01.png must contain a PNG or JPEG image", run.stderr)
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(self.target.exists())
