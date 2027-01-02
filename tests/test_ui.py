"""Button behaviour, and the bytes sent to the scoreboard."""
import os
import socket
import threading
import unittest
from unittest import mock

from support import FakeSocket, UiTestCase, ui

DIGITS = ui.Scoreboard.int_to_smp_8_seg
HOME_TENS = ui.Scoreboard.int_to_smp_8_seg_home_tens
CLOCK_TENS = ui.Scoreboard.int_to_smp_8_seg_main_tens
OFF = 0


class TestSegmentTables(unittest.TestCase):
    def test_digits_light_the_right_segments(self):
        shapes = ["ABCDEF", "BC", "ABDEG", "ABCDG", "BCFG",
                  "ACDFG", "ACDEFG", "ABC", "ABCDEFG", "ABCDFG"]
        for digit, shape in enumerate(shapes):
            with self.subTest(digit):
                expected = sum(1 << "ABCDEFGL".index(s) for s in shape + "L")
                self.assertEqual(DIGITS[digit], expected)

    def test_home_tens_digit_is_wired_in_reverse_bit_order(self):
        for digit in range(11):
            with self.subTest(digit):
                reverse = int("{:08b}".format(DIGITS[digit])[::-1], 2)
                self.assertEqual(HOME_TENS[digit], reverse)


class TestFrames(UiTestCase):
    def test_main_clock_digits(self):
        self.backend.set_main_clock(12 * 60 + 34)
        self.sb.update_scoreboard()
        f = self.last_m9_2()
        self.assertEqual([f[11], f[10], f[7], f[6]],
                         [CLOCK_TENS[1], DIGITS[2], DIGITS[3], DIGITS[4]])

    def test_clock_at_zero_shows_0_00(self):
        self.sb.main_clock_clear()
        f = self.last_m9_2()
        self.assertEqual([f[11], f[10], f[7], f[6]],
                         [OFF, DIGITS[0], DIGITS[0], DIGITS[0]])

    def test_scores_and_period(self):
        self.backend.home_score, self.backend.guest_score = 23, 45
        self.backend.period = 3
        self.sb.update_scoreboard()
        f = self.last_m9_2()
        self.assertEqual([f[0], f[5]], [HOME_TENS[2], DIGITS[3]])
        self.assertEqual([f[2], f[4]], [DIGITS[4], DIGITS[5]])
        self.assertEqual(f[8], DIGITS[3])
        self.assertEqual([f[1], f[3], f[9]], [OFF, OFF, OFF])

    def test_single_digit_scores_have_a_blank_tens_digit(self):
        self.sb.update_scoreboard()
        f = self.last_m9_2()
        self.assertEqual([f[0], f[2]], [OFF, OFF])

    def test_penalty_digits(self):
        self.backend.home_penalty_clocks.extend([83, 165])      # 1:23 2:45
        self.backend.guest_penalty_clocks.extend([247, 310])    # 4:07 5:10
        self.sb.update_scoreboard()
        f = self.last_m12_5()
        for name, positions, digits in (
                ("home 1", (11, 10, 9), (1, 2, 3)),
                ("home 2", (2, 1, 0), (2, 4, 5)),
                ("guest 1", (3, 4, 5), (4, 0, 7)),
                ("guest 2", (6, 7, 8), (5, 1, 0))):
            with self.subTest(name):
                self.assertEqual([f[p] for p in positions], [DIGITS[d] for d in digits])

    def test_no_penalties_is_blank(self):
        self.sb.update_scoreboard()
        self.assertEqual(self.last_m12_5(), bytes(12))

    def test_only_first_two_penalties_reach_the_scoreboard(self):
        self.backend.home_penalty_clocks.extend([60, 61])
        self.sb.update_scoreboard()
        two = self.last_m12_5()
        self.backend.home_penalty_clocks.extend([62, 63])
        self.sb.update_scoreboard()
        self.assertEqual(self.last_m12_5(), two)
        self.assertEqual(self.sb.home_penalty_clock_4_text.get(), "1:03")

    def test_horn_button(self):
        self.sb.horn_on_press(None)
        self.assertEqual(self.last_m9_2()[11] & 1, 1)
        self.sb.horn_on_release(None)
        self.assertEqual(self.last_m9_2()[11] & 1, 0)

    @unittest.expectedFailure  # docs/known-issues.md #1
    def test_hundreds_lights_go_out_after_light_up_test(self):
        self.sb.light_up_scoreboard()
        self.sb.update_scoreboard()
        self.assertEqual(self.last_m9_2()[1], OFF)

    @unittest.expectedFailure  # docs/known-issues.md #1
    def test_guest_hundreds_is_stable_when_resent(self):
        self.backend.guest_score = 100
        self.sb.update_scoreboard()
        self.sb.update_scoreboard()
        self.assertEqual(self.last_m9_2()[1], 1)


class TestClockControls(UiTestCase):
    def test_runs_and_stops(self):
        self.sb.main_clock_start()
        self.one_second_passes()
        self.assertEqual(self.sb.main_clock_text.get(), "4:58")
        self.sb.main_clock_stop()
        self.assertEqual(self.pending, {})
        self.assertEqual(self.backend.main_clock, 298)

    def test_keyboard_start_is_ignored_when_already_running(self):
        self.sb.start_main_clock_using_keypress(None)
        self.sb.start_main_clock_using_keypress(None)
        self.assertEqual(self.backend.main_clock, 299)

    def test_space_toggles(self):
        self.sb.toggle_main_clock_using_keypress(None)
        self.assertTrue(self.sb.main_clock_enabled)
        self.sb.toggle_main_clock_using_keypress(None)
        self.assertFalse(self.sb.main_clock_enabled)

    @unittest.expectedFailure  # docs/known-issues.md #4
    def test_start_does_not_take_a_second_off_immediately(self):
        self.sb.main_clock_start()
        self.assertEqual(self.backend.main_clock, 300)

    def test_horn_sounds_once_for_3_seconds_at_zero(self):
        self.backend.set_main_clock(1)
        self.sb.main_clock_start()
        horn = [f[11] & 1 for f in self.sb.socket_m9_2.frames()]
        self.assertEqual(horn, [1, 0, 0])
        self.assertEqual(self.sleeps.count(3), 1)
        self.assertFalse(self.sb.main_clock_enabled)
        self.one_second_passes()
        self.assertEqual(self.sleeps.count(3), 1)

    def test_presets_only_work_when_clock_is_at_zero(self):
        self.sb.main_clock_period_push()
        self.assertEqual(self.backend.main_clock, 300)
        self.sb.main_clock_clear()
        self.sb.main_clock_period_push()
        self.assertEqual(self.backend.main_clock, 900)

    def test_clear_is_ignored_while_running_and_never_sounds_the_horn(self):
        self.sb.main_clock_start()
        self.sb.main_clock_clear()
        self.assertEqual(self.backend.main_clock, 299)
        self.sb.main_clock_stop()
        self.sb.main_clock_clear()
        self.assertEqual(self.backend.main_clock, 0)
        self.assertNotIn(3, self.sleeps)

    def test_custom_time(self):
        self.sb.main_clock_clear()
        self.sb.custom_clock_time.content = "7:30"
        self.sb.custom_clock_main_push()
        self.sb.custom_clock_home_push()
        self.sb.custom_clock_guest_push()
        self.assertEqual(self.backend.main_clock, 450)
        self.assertEqual(self.backend.home_penalty_clocks, [450])
        self.assertEqual(self.backend.guest_penalty_clocks, [450])

    @unittest.expectedFailure  # docs/known-issues.md #3
    def test_pushing_an_empty_custom_time_does_not_sound_the_horn(self):
        self.sb.main_clock_clear()
        self.sb.custom_clock_time.content = ""
        self.sb.custom_clock_main_push()
        self.assertNotIn(3, self.sleeps)


class TestResetSaveLoad(UiTestCase):
    def test_reset_only_works_when_clock_is_at_zero(self):
        b = self.backend
        b.home_score, b.guest_score, b.period = 4, 2, 3
        b.home_penalty_clocks.append(60)
        self.sb.reset_scoreboard()
        self.assertEqual(b.home_score, 4)
        self.sb.main_clock_clear()
        self.sb.reset_scoreboard()
        self.assertEqual((b.home_score, b.guest_score, b.period, b.home_penalty_clocks),
                         (0, 0, 1, []))

    def test_save_then_load(self):
        self.backend.home_score = 7
        self.backend.guest_penalty_clocks.append(45)
        self.sb.save_scoreboard()
        self.backend.home_score = 0
        self.sb.load_scoreboard()
        self.assertEqual(self.sb.scoreboard_backend.home_score, 7)
        self.assertEqual(self.sb.scoreboard_backend.guest_penalty_clocks, [45])
        self.assertEqual(self.sb.home_score_text.get(), "7")


class TestConnection(UiTestCase):
    def test_status_and_partial_operation(self):
        self.sb.update_scoreboard()
        self.assertEqual(self.status(), "Connected (M9-2 & M12-5)")
        self.sb.socket_m12_5.broken = True
        self.sb.update_scoreboard()
        self.assertEqual(self.status(), "Connected (M9-2 Only)")
        self.assertEqual(len(self.sb.socket_m9_2.frames()), 2)
        self.sb.socket_m9_2.broken = True
        self.sb.update_scoreboard()
        self.assertEqual(self.status(), "Not Connected")

    def test_reconnect_replaces_only_the_lost_connection(self):
        self.sb.socket_m12_5.broken = True
        self.sb.update_scoreboard()
        kept = self.sb.socket_m9_2
        self.sb.reconnect_scoreboard()
        self.sb.update_scoreboard()
        self.assertIs(self.sb.socket_m9_2, kept)
        self.assertEqual(self.status(), "Connected (M9-2 & M12-5)")

    def test_game_can_be_run_with_no_scoreboard(self):
        FakeSocket.reachable = False
        self.sb.connect_m9_2()
        self.sb.connect_m12_5()
        self.sb.home_score_plus()
        self.assertEqual(self.sb.home_score_text.get(), "1")
        self.assertEqual(self.status(), "Not Connected")

    def test_closing_blanks_the_scoreboard_and_autosaves(self):
        self.sb.update_scoreboard()
        self.sb.on_closing()
        self.assertEqual(self.last_m9_2(), bytes(12))
        self.assertEqual(self.last_m12_5(), bytes(12))
        self.assertTrue(os.path.exists("auto_saved_data.bin"))
        self.sb.destroy.assert_called_once_with()

    @unittest.expectedFailure  # docs/known-issues.md #2
    def test_window_closes_even_if_the_link_was_just_lost(self):
        self.sb.socket_m9_2.broken = True
        try:
            self.sb.on_closing()
        except OSError:
            pass  # Tk prints callback errors and carries on
        self.sb.destroy.assert_called_once_with()

    @unittest.expectedFailure  # docs/known-issues.md #6
    def test_closing_blanks_the_half_that_is_still_connected(self):
        self.sb.socket_m12_5_connected = False
        self.sb.update_scoreboard()
        self.sb.on_closing()
        self.assertEqual(self.last_m9_2(), bytes(12))


class TestOverRealTcp(UiTestCase):
    """Sends one update through real sockets on this computer."""

    def test_frames_arrive_intact(self):
        received = {}

        def controller(name, server):
            connection, _ = server.accept()
            with connection:
                connection.settimeout(5)
                data = b""
                while len(data) < 14:
                    data += connection.recv(64)
                received[name] = data

        threads = []
        with mock.patch.object(ui, "socket", socket):
            for name in ("m9_2", "m12_5"):
                server = socket.create_server(("127.0.0.1", 0))
                server.settimeout(5)
                self.addCleanup(server.close)
                setattr(self.sb, "socket_%s_ip_address" % name, "127.0.0.1")
                setattr(self.sb, "socket_%s_port" % name, server.getsockname()[1])
                thread = threading.Thread(target=controller, args=(name, server))
                thread.start()
                threads.append(thread)
                getattr(self.sb, "connect_" + name)()
            self.addCleanup(self.sb.socket_m9_2.close)
            self.addCleanup(self.sb.socket_m12_5.close)
            self.sb.update_scoreboard()
            for thread in threads:
                thread.join(10)
        self.assertEqual(received["m9_2"], b"[" + bytes(self.sb.data_m9_2) + b"]")
        self.assertEqual(received["m12_5"], b"[" + bytes(self.sb.data_m12_5) + b"]")


if __name__ == "__main__":
    unittest.main()
