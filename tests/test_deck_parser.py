import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_render_prompt.py"


class DeckParserTest(unittest.TestCase):
    def run_builder(self, markdown):
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / "input.md", Path(tmp) / "out.json"
            source.write_text(markdown, encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(BUILDER), str(source), "-o", str(target)],
                capture_output=True, text=True,
            )
            return run, json.loads(target.read_text(encoding="utf-8")) if target.exists() else None

    def test_bilingual_titles_and_heading_separators(self):
        run, out = self.run_builder(
            "# SLIDE 02 | English\n**Title**: An English title\n【VISUAL】\nLabel 「Hello」\n"
            "【SPEAKER】\nNot on the slide\n"
            "# SLIDE 01｜中文\n**標題**：中文字幕\n【KEY MESSAGE】\n保留字形\n"
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual([item["slide"] for item in out["items"]], [2, 1])
        self.assertIn("- An English title\n- Hello", out["items"][0]["prompt"])
        self.assertNotIn("Not on the slide", out["items"][0]["prompt"])
        self.assertIn("- 中文字幕\n- 保留字形", out["items"][1]["prompt"])

    def test_title_aliases_cannot_appear_twice(self):
        run, out = self.run_builder("# SLIDE 01 | Test\n**Title**: One\n**標題**：二\n")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("more than once", run.stderr)
        self.assertIsNone(out)

    def test_invalid_heading_has_actionable_error(self):
        run, out = self.run_builder("# SLIDE XX | Test\n**Title**: Example\n")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("replace any XX with a unique number", run.stderr)
        self.assertNotIn("renumber_slides.py", run.stderr)
        self.assertIsNone(out)
