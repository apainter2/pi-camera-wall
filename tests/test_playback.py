from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from playback import summarize


def fixture(previous=8, current=10):
    rows = []
    for stamp, skipped in [(10, previous), (20, current)]:
        for text in ["--- last 10s ---", "Alpha: decoded 20.0 fps  errors=0",
                     "Test: 60.0 commits/s",
                     f"viewport 0 (Alpha): presented 19.8 fps  skipped={skipped}"]:
            rows.append(dict(__MONOTONIC_TIMESTAMP=stamp * 1000000, MESSAGE=text))
    return rows


class Playback(unittest.TestCase):
    def test_deltas_and_privacy(self):
        result = summarize(fixture(), 0, 25, 1)
        self.assertEqual(result["estimated_skip_percent"], 1.0)
        self.assertEqual(result["skips"], 2)
        self.assertNotIn("Alpha", str(result))

    def test_incomplete_and_reset(self):
        for rows in [fixture()[:-1], fixture(8, 0), fixture()[:4]]:
            with self.assertRaises(ValueError):
                summarize(rows, 0, 25, 1)
