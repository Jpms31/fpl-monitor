"""Offline regression tests for reliable FPL fixture status handling."""
import unittest
from datetime import datetime, timezone

from fixture_guard import has_bonus_stats, is_provisionally_played, normalize_fixture


NOW = datetime(2026, 12, 6, 19, 30, tzinfo=timezone.utc)


def match(**overrides):
    fixture = {
        "id": 123,
        "event": 14,
        "kickoff_time": "2026-12-06T16:30:00Z",
        "team_h": 1,
        "team_a": 2,
        "team_h_score": 1,
        "team_a_score": 0,
        "started": True,
        "finished": False,
        "minutes": 90,
        "stats": [{"identifier": "bonus", "h": [], "a": []}],
    }
    fixture.update(overrides)
    return fixture


class TestProvisionalFixtureStatus(unittest.TestCase):
    def test_not_provisional_during_match(self):
        self.assertFalse(is_provisionally_played(match(minutes=89), NOW))

    def test_not_provisional_too_soon_after_kickoff(self):
        self.assertFalse(
            is_provisionally_played(
                match(kickoff_time="2026-12-06T17:30:00Z"), NOW
            )
        )

    def test_started_90_minutes_with_safety_buffer_is_provisional(self):
        self.assertTrue(is_provisionally_played(match(), NOW))

    def test_official_finished_overrides_missing_minutes(self):
        self.assertTrue(is_provisionally_played(match(finished=True, minutes=0), NOW))

    def test_unstarted_fixture_never_provisional(self):
        self.assertFalse(is_provisionally_played(match(started=False), NOW))

    def test_invalid_kickoff_never_provisional(self):
        self.assertFalse(
            is_provisionally_played(match(kickoff_time="invalid"), NOW)
        )

    def test_provisional_is_not_official_final(self):
        normalized = normalize_fixture(
            match(), {1: {"short_name": "ARS"}, 2: {"short_name": "TOT"}}
        )
        self.assertEqual(normalized["status"], "in_progress")
        self.assertFalse(normalized["score_final"])
        self.assertFalse(normalized["finished"])
        self.assertTrue(normalized["bonus_stats_present"])

    def test_official_final_is_final(self):
        normalized = normalize_fixture(
            match(finished=True), {1: {"short_name": "ARS"}, 2: {"short_name": "TOT"}}
        )
        self.assertEqual(normalized["status"], "finished")
        self.assertTrue(normalized["score_final"])

    def test_bonus_absence(self):
        self.assertFalse(has_bonus_stats(match(stats=[])))


if __name__ == "__main__":
    unittest.main()
