"""Unit tests for colab_anim_studio (pure Python — no GPU, FFmpeg, or TTS needed)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from colab_anim_studio import (  # noqa: E402
    ass_time,
    build_ass_subtitles,
    clean_ass_text,
    validate_episode,
    validate_notebook,
)


class TestStudioHelpers(unittest.TestCase):
    def test_ass_time_formatting(self) -> None:
        self.assertEqual(ass_time(0), "0:00:00.00")
        self.assertEqual(ass_time(-3.5), "0:00:00.00")
        self.assertEqual(ass_time(65.25), "0:01:05.25")
        self.assertEqual(ass_time(3661.5), "1:01:01.50")

    def test_clean_ass_text(self) -> None:
        self.assertEqual(clean_ass_text("{bad}\nline"), "bad line")

    def test_build_ass_subtitles(self) -> None:
        timeline = [
            {
                "chapter": "Opening Hook",
                "start": 0.0,
                "clip_dur": 5.0,
                "words": [
                    {"text": "Hello", "start": 0.1, "end": 0.4},
                    {"text": "world", "start": 0.5, "end": 0.9},
                ],
            }
        ]
        out = build_ass_subtitles(timeline, width=1280, height=720, chunk_size=5)
        self.assertIn("PlayResX: 1280", out)
        self.assertIn("01  |  OPENING HOOK", out)
        self.assertIn(r"{\c&H0015E6FF&\fscx108\fscy108}Hello", out)
        self.assertIn(r"{\c&H0015E6FF&\fscx108\fscy108}world", out)

    def test_build_ass_rejects_bad_chunk_size(self) -> None:
        with self.assertRaises(ValueError):
            build_ass_subtitles([], chunk_size=0)

    def test_validate_episode_catches_errors(self) -> None:
        self.assertTrue(validate_episode({}))
        bad = {
            "title": "Demo",
            "scenes": [
                {"id": "s1", "chapter": "A", "narration": "Hi", "prompt_summary": "x"},
                {"id": "s1", "chapter": "B", "narration": "", "prompt_summary": "y"},
            ],
        }
        errs = validate_episode(bad)
        self.assertTrue(any("Duplicate" in e for e in errs))
        self.assertTrue(any("narration" in e for e in errs))

    def test_repo_manifest_is_valid(self) -> None:
        manifest = ROOT / "script_and_scenes.json"
        self.assertTrue(manifest.exists())
        data = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(validate_episode(data), [])

    def test_repo_notebooks_parse_cleanly(self) -> None:
        notebooks = sorted(ROOT.glob("*.ipynb"))
        self.assertGreaterEqual(len(notebooks), 1)
        for nb in notebooks:
            self.assertEqual(validate_notebook(nb), [], f"Notebook error in {nb.name}")


if __name__ == "__main__":
    unittest.main()
