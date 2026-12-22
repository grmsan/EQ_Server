import json
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import Mock, patch

import dev_server_manager as manager
import server_manager
from dev_preflight import check_database
from tools.deploy_dev_binaries import deploy
from tools.stage_dev import _sanitized_eqemu_template, _sanitized_login_template


class DevIsolationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.server = self.root / "server"
        self.server.mkdir()
        (self.root / "db").mkdir()
        self.conn = dict(host="127.0.0.1", port=13308, db="peq_dev",
                         username="eqdev", password="fixture")
        self.login = dict(self.conn)
        self.login["user"] = self.login.pop("username")
        self.config = dict(database=self.conn.copy(), qsdatabase=self.conn.copy(),
                           world=dict(loginserver1=dict(host="127.0.0.1", port=15998)))

    def validate(self):
        for path, data in [
            (self.root / "db/connection.json", self.conn),
            (self.server / "login.json", {
                "database": self.login, "general": {"listen_port": 15998, "default_loginserver_name": "local"},
                "security": {"mode": 13},
                "web_api": {"enabled": False},
                "client_configuration": {"sod_port": 15999, "titanium_port": 15998, "larion_port": 15900},
            }),
            (self.server / "eqemu_config.json", {"server": self.config}),
        ]:
            path.write_text(json.dumps(data), encoding="utf-8")
        manager.validate_dev_database(self.server)

    def test_reject_cross_environment_settings(self):
        self.validate()
        for section, key, bad in [
            (self.config["database"], "db", "production"),
            (self.config["qsdatabase"], "port", 3308),
            (self.config["world"]["loginserver1"], "host", "example.invalid"),
            (self.login, "password", "wrong"),
            (self.login, "user", "root"),
            (self.login, "port", "13308"),
        ]:
            with self.subTest(key=key):
                previous = section[key]
                section[key] = bad
                with self.assertRaises(ValueError):
                    self.validate()
                section[key] = previous
        self.config["content_database"] = self.conn.copy()
        with self.assertRaises(ValueError):
            self.validate()

    def test_only_deploy_loopback_build_and_verify_hashes(self):
        build = self.root / "build"
        binaries = build / "bin/RelWithDebInfo"
        binaries.mkdir(parents=True)
        for name in manager.DEV_BINARY_NAMES:
            (binaries / name).write_bytes(name.encode())
        cache = build / "CMakeCache.txt"
        cache.write_text("EQEMU_DEV_LOOPBACK:BOOL=OFF")
        with self.assertRaises(ValueError):
            deploy(self.root)
        self.assertFalse(list(self.server.iterdir()))
        cache.write_text("EQEMU_DEV_LOOPBACK:BOOL=ON")
        deploy(self.root)
        manager.validate_dev_binaries(self.server)
        game = _sanitized_eqemu_template()
        login = _sanitized_login_template()
        for name in ("database", "qsdatabase"):
            game["server"][name].update(self.conn)
        login["database"].update(self.login)
        (self.root / "db/connection.json").write_text(json.dumps(self.conn))
        (self.server / "login.json").write_text(json.dumps(login))
        config = self.server / "eqemu_config.json"
        config.write_text(json.dumps(game))
        manager.validate_runtime(self.server)
        game["server"]["directories"]["quest_paths"] = ["../other/quests"]
        config.write_text(json.dumps(game))
        with self.assertRaises(ValueError):
            manager.validate_runtime(self.server)
        (self.server / "zone.exe").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            manager.validate_dev_binaries(self.server)

    def test_busy_udp_port(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(("127.0.0.1", 0))
            self.assertTrue(manager.is_udp_port_in_use(sock.getsockname()[1]))

    @patch("dev_preflight.mysql.connector.connect")
    def test_refuse_wrong_database_instance(self, connect):
        data = self.root / "db/data"
        data.mkdir()
        (data.parent / "connection.json").write_text(json.dumps(self.conn))
        cursor = connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
        identity = (13308, "127.0.0.1", "DISABLED", "peq_dev")
        cursor.fetchone.return_value = (str(self.root / "other"), *identity)
        with self.assertRaises(ValueError):
            check_database(self.server)
        cursor.fetchone.side_effect = [(str(data), *identity), (9328, 0, 0)]
        self.assertEqual(check_database(self.server), (9328, 0, 0))

    def test_stop_uses_only_owned_process(self):
        owned, other = Mock(), Mock()
        owned.poll.return_value = None
        app = Mock(processes={"world": owned, "zone": other})
        manager.DevServerManagerApp.stop_process(app, "world")
        owned.terminate.assert_called_once()
        other.terminate.assert_not_called()
        other.kill.assert_not_called()

    @patch.object(server_manager, "select_manager_profile", return_value=None)
    @patch.object(server_manager, "ServerManagerApp")
    @patch.object(manager, "DevServerManagerApp")
    def test_profile_choice_and_cancel(self, dev, existing, selector):
        self.assertEqual(server_manager.main([]), 0)
        selector.assert_called_once()
        existing.assert_not_called()
        dev.assert_not_called()
        server_manager.main(["--profile", "dev"])
        dev.return_value.mainloop.assert_called_once()
        existing.assert_not_called()
        with patch.object(server_manager.os, "chdir") as change_directory:
            server_manager.main(["--profile", "existing"])
            change_directory.assert_called_once()
        existing.return_value.mainloop.assert_called_once()
        dev.assert_called_once()
