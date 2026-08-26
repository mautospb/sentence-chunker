import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from chunker import chunk_text, split_sentences


class SplitSentencesTest(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(split_sentences(" \n\t "), [])

    def test_three_sentences(self):
        self.assertEqual(
            split_sentences("One. Two! Three?"),
            ["One.", "Two!", "Three?"],
        )

    def test_tail_without_punctuation(self):
        self.assertEqual(split_sentences("First. Second"), ["First.", "Second"])


class ChunkTextTest(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(chunk_text("  ", 20, 5), [])

    def test_invalid_bounds(self):
        with self.assertRaisesRegex(ValueError, "positive"):
            chunk_text("One.", 0, 0)
        with self.assertRaisesRegex(ValueError, "non-negative"):
            chunk_text("One.", 10, -1)
        with self.assertRaisesRegex(ValueError, "smaller than size"):
            chunk_text("One.", 10, 10)

    def test_packs_sentences_with_overlap(self):
        text = (
            "Alpha beta gamma. "
            "Delta epsilon zeta. "
            "Eta theta iota. "
            "Kappa lambda mu."
        )
        chunks = chunk_text(text, size=45, overlap=20)
        self.assertEqual(len(chunks), 3)
        self.assertTrue(chunks[1].startswith("Delta epsilon zeta."))
        self.assertTrue(chunks[2].startswith("Eta theta iota."))
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 45)

    def test_zero_overlap_does_not_repeat(self):
        self.assertEqual(
            chunk_text("One. Two. Three.", 8, 0),
            ["One.", "Two.", "Three."],
        )

    def test_oversized_sentence_stays_whole(self):
        text = "word " * 30 + "end."
        self.assertEqual(chunk_text(text, 20, 5), [text.strip()])


class CliTest(unittest.TestCase):
    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.txt"
            path.write_text(
                "First sentence. Second sentence. Third sentence.",
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "chunker",
                    str(path),
                    "--size",
                    "25",
                    "--overlap",
                    "5",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            chunks = json.loads(result.stdout)
            self.assertGreaterEqual(len(chunks), 2)
            self.assertTrue(all(chunk.endswith(".") for chunk in chunks))

    def test_stdin_dash_path(self):
        result = subprocess.run(
            [sys.executable, "-m", "chunker", "-", "--size", "20", "--overlap", "0"],
            input="One. Two.",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--- chunk 1 ---", result.stdout)

    def test_invalid_overlap_exits_two(self):
        result = subprocess.run(
            [sys.executable, "-m", "chunker", "-", "--size", "10", "--overlap", "10"],
            input="One.",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("overlap must be smaller than size", result.stderr)


if __name__ == "__main__":
    unittest.main()
