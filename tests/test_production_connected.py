import socket
import unittest

from factory.runtime.scaffolds import Case, Scaffold
from factory.runtime.tier_connected import build_program


class ConnectedProductionTests(unittest.TestCase):
    def setUp(self):
        self.runtime = {"__name__": "local_protocol_fixture"}
        exec(build_program(Scaffold, Case).source, self.runtime)
        self.state = self.runtime["Session"]("red", "red", self.runtime["LocalIdentity"]())
        self.exchange = self.runtime["exchange"]
        self.request = self.runtime["client_request"]

    def test_bad_frames_do_not_mutate_state_and_reconnection_advances_it(self):
        frame = self.request(self.state, 4)
        for invalid in (b"", b"{", b"1" * 513, {**frame, "session": "blue"},
                        {**frame, "delta": True}, {**frame, "version": 2}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.exchange(self.state, invalid)
        self.assertEqual(self.state.snapshot()["seq"], 0)
        self.assertEqual(self.exchange(self.state, frame)["value"], 4)
        with self.assertRaises(ValueError):
            self.exchange(self.state, frame)
        self.assertEqual(self.exchange(self.state, self.request(self.state, -2))["value"], 2)

    def test_idle_frame_times_out_and_wrong_subject_is_denied(self):
        left, right = socket.socketpair()
        with left, right:
            left.settimeout(0.02)
            with self.assertRaises(TimeoutError):
                self.runtime["decode_frame"](left)
        with self.assertRaises(PermissionError):
            self.runtime["Session"]("blue", "red", self.runtime["LocalIdentity"]())
