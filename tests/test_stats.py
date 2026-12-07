import sys
import unittest
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from update_stats import render


class StatsTest(unittest.TestCase):
    def test_render(self):
        svg = render((10, 7, 23), date(2026, 12, 7))
        ET.fromstring(svg)
        self.assertIn("10 public repositories, 7 non-fork repositories, 23 stars", svg)

    def test_invalid(self):
        for stats in [(-1, 0, 0), (1, 2, 0), (1, 1, "3")]:
            with self.assertRaises(ValueError):
                render(stats, date(2026, 12, 7))


if __name__ == "__main__":
    unittest.main()
