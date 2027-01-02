"""Shared test helpers.

Runs the real, unmodified application code without a display, a scoreboard or
real delays. Tk widgets, sockets, the clock timer and time.sleep are faked.
"""
import os
import socket as real_socket
import sys
import tempfile
import tkinter as tk
import types
import unittest
from unittest import mock

sys.dont_write_bytecode = True  # keep the app folder free of new .pyc files

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(REPO, "SMPScoreboardUI")
sys.path.insert(0, APP_DIR)

import scoreboardbackend as sbe  # noqa: E402
import SMPScoreboardUI as ui  # noqa: E402

# Fixed times, so tuning the real clock_config.ini does not break the tests.
TEST_CONFIG = """[DEFAULT]
MAIN_CLOCK_WARM_UP = 300
MAIN_CLOCK_PERIOD = 900
MAIN_CLOCK_INTERMISSION = 60
MAIN_CLOCK_OVERTIME = 240
PENALTY_CLOCK_MINOR = 120
PENALTY_CLOCK_MAJOR = 300
PENALTY_CLOCK_MISCONDUCT = 600
"""


class BackendTestCase(unittest.TestCase):
    """Runs in a temp folder, so save files never land in the repo."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        with open("clock_config.ini", "w") as f:
            f.write(TEST_CONFIG)
        self.backend = sbe.ScoreboardBackend()


class FakeVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value

    def get(self):
        return self.value


class FakeText:
    """The one-line custom time box."""

    def __init__(self, *args, **kwargs):
        self.content = ""

    def insert(self, index, text):
        assert index == "1.0"
        self.content = text + self.content

    def get(self, start, end):
        return self.content + "\n"  # a real Text widget adds a newline

    def tag_configure(self, *args, **kwargs):
        pass

    def tag_add(self, *args):
        pass

    def grid(self, **kwargs):
        pass


class FakeSocket:
    reachable = True

    def __init__(self, *args):
        self.sent = bytearray()
        self.broken = False
        self.address = None
        self.closed = False

    def settimeout(self, seconds):
        pass

    def connect(self, address):
        self.address = address
        if not self.reachable:
            raise real_socket.timeout("timed out")

    def send(self, data):
        if self.broken:
            raise ConnectionResetError("link lost")
        self.sent += data
        return len(data)

    def close(self):
        self.closed = True

    def frames(self):
        """Split what was sent into 12-byte payloads, checking the framing."""
        assert len(self.sent) % 14 == 0, "partial frame sent"
        frames = []
        for i in range(0, len(self.sent), 14):
            frame = self.sent[i:i + 14]
            assert frame[:1] == b"[" and frame[-1:] == b"]", "bad framing"
            frames.append(bytes(frame[1:-1]))
        return frames


def fake_tk_init(self, *args, **kwargs):
    self.tk = mock.MagicMock()
    self.children = {}
    self._w = "."


class UiTestCase(BackendTestCase):
    """Gives each test a Scoreboard window (self.sb) connected to fakes."""

    def setUp(self):
        super().setUp()
        FakeSocket.reachable = True
        self.sleeps = []
        fake_socket_module = types.SimpleNamespace(
            socket=FakeSocket, error=OSError,
            AF_INET=real_socket.AF_INET, SOCK_STREAM=real_socket.SOCK_STREAM)
        fake_time_module = types.SimpleNamespace(sleep=self.sleeps.append)
        for patch in (
            mock.patch.object(tk.Tk, "__init__", fake_tk_init),
            mock.patch.object(tk, "StringVar", FakeVar),
            mock.patch.object(tk, "Label", mock.MagicMock()),
            mock.patch.object(tk, "Button", mock.MagicMock()),
            mock.patch.object(tk, "Text", FakeText),
            mock.patch.object(ui.ttk, "Separator", mock.MagicMock()),
            mock.patch.object(ui, "socket", fake_socket_module),
            mock.patch.object(ui, "time", fake_time_module),
        ):
            patch.start()
            self.addCleanup(patch.stop)

        self.sb = ui.Scoreboard(self.backend)
        self.sb.scoreboard_messages = mock.MagicMock()
        self.sb.horn_button = mock.MagicMock()
        self.sb.destroy = mock.MagicMock()
        self.pending = {}  # fake Tk timer jobs
        self.sb.after = self._after
        self.sb.after_cancel = lambda job: self.pending.pop(job, None)
        # The app's methods refer to this module-level name.
        global_name = mock.patch.object(ui, "scoreboard", self.sb, create=True)
        global_name.start()
        self.addCleanup(global_name.stop)

        self.sb.connect_m9_2()
        self.sb.connect_m12_5()

    def _after(self, ms, callback):
        job = object()
        self.pending[job] = (ms, callback)
        return job

    def one_second_passes(self):
        """Fire the pending timer job, as Tk would."""
        (job, (ms, callback)), = self.pending.items()
        self.assertEqual(ms, 1000)
        del self.pending[job]
        callback()

    def status(self):
        return self.sb.scoreboard_messages.config.call_args.kwargs["text"]

    def last_m9_2(self):
        return self.sb.socket_m9_2.frames()[-1]

    def last_m12_5(self):
        return self.sb.socket_m12_5.frames()[-1]
