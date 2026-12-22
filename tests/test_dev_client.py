import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import dev_client_launcher as launcher


class ClientIsolationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.client = self.root / "client"
        self.client.mkdir()
        for key, value in (("DEV_CLIENT_ROOT", self.client), ("__file__", str(self.root / "launcher.py"))):
            mock = patch.object(launcher, key, value)
            mock.start()
            self.addCleanup(mock.stop)
        self.dll = self.client / "dinput8.dll"
        reference = self.root / "extras/eq-core-dll-main/bin/sm/dinput8.dll"
        reference.parent.mkdir(parents=True)
        reference.write_bytes(b"test build")
        self.dll.write_bytes(reference.read_bytes())
        (self.client / "eqgame.exe").write_bytes(b"fixture")
        self.host = self.client / "eqhost.txt"
        self.host.write_text("[LoginServer]\nHost=127.0.0.1:15999\n")
        (self.client / "eqclient.ini").write_text("[Defaults]\nWindowedMode=TRUE\n")

    def test_reject_changed_dll_or_second_login_target(self):
        self.assertEqual(launcher.validate_client_install(), self.client / "eqgame.exe")
        self.dll.write_bytes(b"other")
        with self.assertRaises(ValueError):
            launcher.validate_client_install()
        self.dll.write_bytes(b"test build")
        self.host.write_text(self.host.read_text() + "Host=127.0.0.1:5999\n")
        with self.assertRaises(ValueError):
            launcher.validate_client_install()

    def test_wildcard_listener_does_not_count_as_local(self):
        entry = Mock(laddr=Mock(ip="0.0.0.0", port=15999), pid=42)
        with patch("psutil.net_connections", return_value=[entry]):
            self.assertNotIn((15999, 42), launcher._local_bindings("udp"))

    @patch("dev_server_manager.validate_runtime")
    @patch("dev_preflight.check_database")
    @patch.object(launcher, "_local_bindings")
    def test_launch_requires_owned_listeners(self, bindings, _check, _validate):
        server = {"world": {"tcp": {"port": "19000"}}, "zones": {"ports": {"low": 17000, "high": 17099}}}
        login = {"general": {"listen_port": 15998}, "client_configuration": {"sod_port": 15999}}
        (self.root / "eqemu_config.json").write_text(json.dumps({"server": server}))
        (self.root / "login.json").write_text(json.dumps(login))
        processes = {name: Mock(pid=i, **{"poll.return_value": None})
                     for i, name in enumerate(("loginserver", "world", "zone"), 1)}
        sockets = {"tcp": [(15998, 1), (19000, 2)], "udp": [(15998, 1), (15999, 1), (17000, 3)]}
        bindings.side_effect = sockets.__getitem__
        launch = Mock()
        with self.assertRaises(ValueError):
            launcher.launch_dev_client(self.root, processes, launch)
        launch.assert_not_called()
        sockets["udp"].append((9000, 2))
        launcher.launch_dev_client(self.root, processes, launch)
        launch.assert_called_once_with([str(self.client / "eqgame.exe"), "patchme"], cwd=str(self.client))
