import unittest
from datetime import datetime, timezone
from core import labels

NOW = datetime(2026, 12, 12, 20, 0, tzinfo=timezone.utc)


class StateTests(unittest.TestCase):
    def test_started_detection(self):
        self.assertEqual(labels.live_state("TIMED", "2026-12-12T19:30:00Z", NOW), "STARTED")
        self.assertEqual(labels.live_state("TIMED", "2026-12-12T20:30:00Z", NOW), "TIMED")
        self.assertEqual(labels.live_state("TIMED", "2026-12-12T16:00:00Z", NOW), "TIMED")
        self.assertEqual(labels.live_state("IN_PLAY", "2026-12-12T19:30:00Z", NOW), "IN_PLAY")
        self.assertEqual(labels.live_state("FINISHED", "2026-12-12T19:30:00Z", NOW), "FINISHED")


if __name__ == "__main__":
    unittest.main()
