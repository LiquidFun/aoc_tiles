import datetime
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from aoc_tiles.config import Config, get_max_days_for_year
from aoc_tiles.leaderboard import request_leaderboard
from aoc_tiles.make_tiles import TileMaker


class DaysPerYearTests(unittest.TestCase):
    def test_get_max_days_for_year(self):
        self.assertEqual(get_max_days_for_year(2024), 25)
        self.assertEqual(get_max_days_for_year(2025), 12)
        self.assertEqual(get_max_days_for_year(2026), 12)

    def test_total_possible_stars_for_date(self):
        cases = [
            (datetime.datetime(2024, 12, 25, 5, 0, tzinfo=datetime.timezone.utc), 500),
            (datetime.datetime(2025, 12, 12, 4, 59, tzinfo=datetime.timezone.utc), 522),
            (datetime.datetime(2025, 12, 12, 5, 0, tzinfo=datetime.timezone.utc), 524),
            (datetime.datetime(2025, 12, 25, 12, 0, tzinfo=datetime.timezone.utc), 524),
            (datetime.datetime(2026, 12, 8, 6, 55, tzinfo=datetime.timezone.utc), 540),
        ]
        for utc_date, expected_stars in cases:
            with self.subTest(utc_date=utc_date):
                self.assertEqual(
                    TileMaker._get_total_possible_stars_for_date(utc_date),
                    expected_stars,
                )

    def test_completed_2025_leaderboard_uses_cache(self):
        rows = "\n".join(f"{day:2d}   00:10:00   00:20:00" for day in range(12, 0, -1))
        html = (
            '<pre><span class="leaderboard-daydesc-both">-Part 2-</span>\n'
            f"{rows}\n</pre>"
        )

        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            (root / "README.md").write_text("", encoding="utf-8")
            config = Config(aoc_dir=root)
            config.cache_dir.mkdir(parents=True, exist_ok=True)
            leaderboard_path = config.cache_dir / "leaderboard2025.html"
            leaderboard_path.write_text(html, encoding="utf-8")

            old_mtime = time.time() - 3600
            os.utime(leaderboard_path, (old_mtime, old_mtime))

            with patch("aoc_tiles.leaderboard.requests.get") as mock_get:
                scores = request_leaderboard(2025, config)

            mock_get.assert_not_called()
            self.assertEqual(len(scores), 12)
            self.assertEqual(scores[12].time1, "00:10:00")
            self.assertEqual(scores[12].time2, "00:20:00")


if __name__ == "__main__":
    unittest.main()
