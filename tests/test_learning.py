"""Regression tests for the offline English learning outputs (Python stdlib only)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_practice  # noqa: E402


class LearningSkillTests(unittest.TestCase):
    def test_renders_three_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            p = subprocess.run([sys.executable, str(ROOT / "scripts" / "cli.py"),
                                "render", str(ROOT / "assets" / "sample_words.json"),
                                "-o", directory, "--json"],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(p.returncode, 0, p.stderr or p.stdout)
            d = json.loads(p.stdout)["data"]
            for key in ("csv", "html", "practice"):
                self.assertTrue(Path(d[key]).is_file(), key)
            page = Path(d["practice"]).read_text(encoding="utf-8")
            self.assertIn('const STORAGE_KEY=', page)
            self.assertIn('id="grades"', page)
            self.assertNotIn('src="https://', page)

    def test_escape_input_from_json_to_inline_script(self):
        sample = {
            "meta": {"title": '<script>alert("oops")</script>', "source": "test"},
            "words": [{"word": "safe", "pos": "adj.", "cefr": "B1",
                       "meaning_zh": "</script><script>malicious()</script>"}],
        }
        result = build_practice.render(build_practice.build_data(sample))
        self.assertNotIn('</script><script>malicious()', result)
        self.assertIn('\\u003c/script\\u003e', result)
        self.assertIn('&lt;script&gt;', result)

    def test_finish_rejects_fabricated_video_quote(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = json.loads((ROOT / "assets" / "sample_words.json").read_text("utf-8"))
            sample["words"][0]["example_from_video"] = "This exact fabricated sentence is not in subtitles."
            source = Path(directory) / "words.json"
            source.write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")
            p = subprocess.run([sys.executable, str(ROOT / "scripts" / "cli.py"),
                                "finalize", str(source), "-o", directory, "--srt",
                                str(ROOT / "assets" / "sample_subtitle.srt"), "--json"],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(p.returncode, 0)
            message = json.loads(p.stdout)
            self.assertEqual(message["stage"], "validation")
            self.assertIn("视频原句逐字来自字幕", message["invalid_checks"])
            self.assertFalse((Path(directory) / "vocab_practice.html").exists())

    def test_prepare_handoff_with_local_subtitle(self):
        with tempfile.TemporaryDirectory() as directory:
            p = subprocess.run([sys.executable, str(ROOT / "scripts" / "cli.py"),
                                "run", str(ROOT / "assets" / "sample_subtitle.srt"),
                                "-o", directory, "--json"],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(p.returncode, 0, p.stderr or p.stdout)
            d = json.loads(p.stdout)
            self.assertEqual(d["status"], "needs_llm")
            self.assertTrue(Path(d["data"]["llm_request"]).is_file())
            prompt = json.loads(Path(d["data"]["llm_request"]).read_text("utf-8"))
            self.assertIn("Output Format", prompt["system_prompt"])


if __name__ == '__main__':
    unittest.main()
