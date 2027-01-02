"""Game rules: scores, period, clocks and penalties."""
import configparser
import os
import unittest

from support import APP_DIR, BackendTestCase, sbe


class TestStartup(BackendTestCase):
    def test_initial_state(self):
        b = self.backend
        self.assertEqual((b.main_clock, b.period, b.home_score, b.guest_score),
                         (300, 1, 0, 0))
        self.assertEqual((b.home_penalty_clocks, b.guest_penalty_clocks), ([], []))
        self.assertFalse(b.horn)
        self.assertTrue(b.penalty_clocks_enabled)

    def test_times_come_from_config_file(self):
        self.assertEqual(sbe.MAIN_CLOCK_OVERTIME, 240)
        self.assertEqual(sbe.PENALTY_CLOCK_MINOR, 120)

    def test_shipped_config_is_usable(self):
        config = configparser.ConfigParser()
        config.read(os.path.join(APP_DIR, "clock_config.ini"))
        for key in ("MAIN_CLOCK_WARM_UP", "MAIN_CLOCK_PERIOD",
                    "MAIN_CLOCK_INTERMISSION", "MAIN_CLOCK_OVERTIME",
                    "PENALTY_CLOCK_MINOR", "PENALTY_CLOCK_MAJOR",
                    "PENALTY_CLOCK_MISCONDUCT"):
            with self.subTest(key):
                seconds = config["DEFAULT"].getint(key)
                self.assertGreater(seconds, 0)
                self.assertLessEqual(seconds, sbe.MAIN_CLOCK_MAX)


class TestLimits(BackendTestCase):
    def test_period_stays_between_0_and_9(self):
        self.backend.change_period(-5)
        self.assertEqual(self.backend.period, 0)
        self.backend.change_period(50)
        self.assertEqual(self.backend.period, 9)

    def test_scores_stay_between_0_and_199(self):
        b = self.backend
        b.change_home_score(-1)
        b.change_guest_score(-1)
        self.assertEqual((b.home_score, b.guest_score), (0, 0))
        b.change_home_score(500)
        b.change_guest_score(500)
        self.assertEqual((b.home_score, b.guest_score), (199, 199))

    def test_scores_are_independent(self):
        self.backend.change_home_score(1)
        self.assertEqual((self.backend.home_score, self.backend.guest_score), (1, 0))

    def test_main_clock_stays_between_0_and_39_59(self):
        self.backend.set_main_clock(-1)
        self.assertEqual(self.backend.main_clock, 0)
        self.backend.set_main_clock(45 * 60)
        self.assertEqual(self.backend.main_clock, 39 * 60 + 59)

    def test_setting_main_clock_arms_auto_horn(self):
        self.backend.set_main_clock(60)
        self.assertFalse(self.backend.auto_horn_sounded)


class TestPenalties(BackendTestCase):
    def test_penalties_queue_per_team(self):
        b = self.backend
        b.set_penalty_clock(home=True, seconds=120)
        b.set_penalty_clock(home=True, seconds=300)
        b.set_penalty_clock(home=False, seconds=60)
        self.assertEqual(b.home_penalty_clocks, [120, 300])
        self.assertEqual(b.guest_penalty_clocks, [60])

    def test_zero_or_negative_penalty_is_ignored(self):
        self.backend.set_penalty_clock(home=True, seconds=0)
        self.backend.set_penalty_clock(home=True, seconds=-5)
        self.assertEqual(self.backend.home_penalty_clocks, [])

    def test_ten_minute_penalty_is_capped_at_9_59(self):
        self.backend.set_penalty_clock(home=True, seconds=600)
        self.assertEqual(self.backend.home_penalty_clocks, [599])

    def test_clear_removes_one_and_moves_the_rest_up(self):
        for home, clocks in ((True, self.backend.home_penalty_clocks),
                             (False, self.backend.guest_penalty_clocks)):
            with self.subTest(home=home):
                clocks.extend([10, 20, 30])
                self.backend.clear_penalty_clock(home, 2)
                self.assertEqual(clocks, [10, 30])
                self.backend.clear_penalty_clock(home, 4)  # empty slot: no-op
                self.assertEqual(clocks, [10, 30])


class TestTick(BackendTestCase):
    def test_all_clocks_count_down(self):
        b = self.backend
        b.home_penalty_clocks.extend([120, 300])
        b.guest_penalty_clocks.append(60)
        b.update_clocks()
        self.assertEqual(b.main_clock, 299)
        self.assertEqual(b.home_penalty_clocks, [119, 299])
        self.assertEqual(b.guest_penalty_clocks, [59])

    def test_main_clock_stops_at_zero(self):
        self.backend.set_main_clock(0)
        self.backend.update_clocks()
        self.assertEqual(self.backend.main_clock, 0)

    def test_disabled_penalty_clocks_hold_while_main_clock_runs(self):
        self.backend.home_penalty_clocks.append(120)
        self.backend.toggle_penalty_clocks_enabled()
        self.backend.update_clocks()
        self.assertEqual(self.backend.main_clock, 299)
        self.assertEqual(self.backend.home_penalty_clocks, [120])

    def test_expired_penalty_is_removed_and_the_next_moves_up(self):
        self.backend.home_penalty_clocks.extend([1, 50])
        self.backend.update_clocks()
        self.assertEqual(self.backend.home_penalty_clocks, [49])

    @unittest.expectedFailure  # docs/known-issues.md #7
    def test_penalties_expiring_together_are_all_removed(self):
        self.backend.home_penalty_clocks.extend([1, 1])
        self.backend.update_clocks()
        self.assertEqual(self.backend.home_penalty_clocks, [])


if __name__ == "__main__":
    unittest.main()
