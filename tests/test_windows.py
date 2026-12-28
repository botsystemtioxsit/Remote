"""What differs on Windows, checked from Linux with the operating system faked."""

import os
import socket
import struct
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fake_adb import opus_packets  # noqa: E402

from phonecast import adb as adb_mod  # noqa: E402
from phonecast import media, osenv  # noqa: E402


class FolderTest(unittest.TestCase):
    def test_windows_folders(self):
        with mock.patch.object(osenv, "IS_WINDOWS", True), \
                mock.patch.dict(os.environ, {"APPDATA": "C:\\U\\AppData\\Roaming",
                                             "LOCALAPPDATA": "C:\\U\\AppData\\Local"}):
            self.assertEqual(osenv.config_dir(), os.path.join("C:\\U\\AppData\\Roaming", "Phonecast"))
            self.assertEqual(osenv.data_dir(), os.path.join("C:\\U\\AppData\\Local", "Phonecast"))
            self.assertTrue(osenv.log_path().endswith("phonecast.log"))

    def test_linux_folders_keep_xdg(self):
        with mock.patch.object(osenv, "IS_WINDOWS", False), \
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": "/x/c", "XDG_DATA_HOME": "/x/d"}):
            self.assertEqual(osenv.config_dir(), "/x/c/phonecast")
            self.assertEqual(osenv.data_dir(), "/x/d/phonecast")


class AdbLookupTest(unittest.TestCase):
    def test_windows_prefers_adb_shipped_with_the_program(self):
        with tempfile.TemporaryDirectory() as d:
            tools = os.path.join(d, "platform-tools")
            os.makedirs(tools)
            exe = os.path.join(tools, "adb.exe")
            open(exe, "w").close()
            with mock.patch.object(osenv, "IS_WINDOWS", True), \
                    mock.patch.object(osenv, "app_dir", return_value=d):
                self.assertEqual(adb_mod.adb_path(), exe)

    def test_windows_without_adb_says_what_to_do(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(osenv, "IS_WINDOWS", True), \
                mock.patch.object(osenv, "app_dir", return_value=d), \
                mock.patch.object(osenv, "data_dir", return_value=d), \
                mock.patch("shutil.which", return_value=None):
            with self.assertRaises(adb_mod.AdbError) as cm:
                adb_mod.adb_path()
            self.assertIn("adb.exe", str(cm.exception))

    def test_no_root_restart_on_windows(self):
        with mock.patch.object(osenv, "IS_WINDOWS", True):
            a = adb_mod.Adb.__new__(adb_mod.Adb)
            a.adb, a.serial = "adb.exe", None
            self.assertFalse(a.restart_server_as_root())


class FakeSoundDevice(types.ModuleType):
    """Collects what would be played."""
    played = bytearray()

    class RawOutputStream:
        def __init__(self, **kw):
            self.kw, self.active = kw, False

        def start(self):
            self.active = True

        def write(self, data):
            FakeSoundDevice.played += bytes(data)

        def stop(self):
            self.active = False

        def close(self):
            pass


class WindowsAudioTest(unittest.TestCase):
    def test_audio_goes_through_the_sound_library(self):
        fake = FakeSoundDevice("sounddevice")
        fake.RawOutputStream = FakeSoundDevice.RawOutputStream
        FakeSoundDevice.played = bytearray()
        with mock.patch.object(osenv, "IS_WINDOWS", True), mock.patch.dict(sys.modules, {"sounddevice": fake}):
            self.assertEqual(media.find_audio_player(), media.IN_PROCESS)
            head, packets = opus_packets(0.5)
            a, b = socket.socketpair()
            player = media.AudioPlayer(b, media.IN_PROCESS, "opus")
            player.start()
            a.sendall(struct.pack(">QI", 1 << 63, len(head)) + head)
            for p in packets:
                a.sendall(struct.pack(">QI", 0, len(p)) + p)
            a.close()
            player.join(5)
        self.assertGreater(len(FakeSoundDevice.played), 40000)

    def test_no_sound_library_means_no_player(self):
        with mock.patch.object(osenv, "IS_WINDOWS", True), mock.patch.dict(sys.modules, {"sounddevice": None}):
            self.assertIsNone(media.find_audio_player())


if __name__ == "__main__":
    unittest.main()
