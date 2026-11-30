from pathlib import Path
from unittest import TestCase, mock

from tools import lab_network


class LabNetworkTest(TestCase):
    def test_stop_ignores_reused_supervisor_pid(self):
        with (
            mock.patch.object(lab_network.os, "pidfd_open", return_value=42),
            mock.patch.object(lab_network.os, "close") as close,
            mock.patch.object(lab_network, "start_time", return_value="200"),
            mock.patch.object(lab_network, "signal_worker") as signal_worker,
            mock.patch.object(lab_network.signal, "pidfd_send_signal") as send,
        ):
            self.assertFalse(lab_network.stop_supervisor(123, "100"))
        close.assert_called_once_with(42)
        signal_worker.assert_not_called()
        send.assert_not_called()

    def test_stop_ignores_child_that_has_left_the_supervisor(self):
        with (
            mock.patch.object(Path, "read_text", side_effect=["123", "456"]),
            mock.patch.object(lab_network.os, "pidfd_open", return_value=42),
            mock.patch.object(lab_network.os, "close") as close,
            mock.patch.object(lab_network.signal, "pidfd_send_signal") as send,
        ):
            self.assertFalse(lab_network.signal_worker(100, mock.Mock()))
        close.assert_called_once_with(42)
        send.assert_not_called()

    def test_stop_ignores_child_if_supervisor_has_exited(self):
        supervisor_exit = mock.Mock()
        supervisor_exit.poll.return_value = [(10, 1)]
        with (
            mock.patch.object(Path, "read_text", return_value="123"),
            mock.patch.object(lab_network.os, "pidfd_open", return_value=42),
            mock.patch.object(lab_network.os, "close") as close,
            mock.patch.object(lab_network.signal, "pidfd_send_signal") as send,
        ):
            self.assertFalse(lab_network.signal_worker(100, supervisor_exit))
        close.assert_called_once_with(42)
        send.assert_not_called()
