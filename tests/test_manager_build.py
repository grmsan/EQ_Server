"""Exercise the build UI without creating a Tk window or starting processes."""
import unittest
from unittest.mock import Mock, patch

import server_manager


class ManagerBuildTests(unittest.TestCase):
    def run_build(self, code, lines):
        app = Mock()
        app.build_dir = "."
        app.build_target_var.get.return_value = "zone"
        app._run_streamed_command.return_value = (0, [])
        app._build_cmake_target_once.return_value = (code, lines)
        app._is_lock_related_build_line = server_manager.ServerManagerApp._is_lock_related_build_line.__get__(app)
        with patch.object(server_manager.time, "sleep"), patch.object(
            server_manager.os, "remove"
        ) as remove, patch.object(server_manager.subprocess, "run") as run, patch.object(
            server_manager.os, "name", "nt"
        ), patch.object(server_manager.glob, "glob", return_value=["example.pdb"]):
            server_manager.ServerManagerApp.run_build(app)
            remove.assert_not_called()
            run.assert_not_called()
        app._kill_all_server_processes.assert_called_once_with()
        app._attempt_lock_recovery.assert_not_called()
        app._kill_process_images.assert_not_called()
        app._build_cmake_target_once.assert_called_once_with("zone")
        app.ui_call.assert_called_with(app._set_build_controls_enabled, True)
        return app

    def test_locked_output_stops_build(self):
        app = self.run_build(1, ["fatal error LNK1168: cannot open zone.exe for writing"])
        app.find_bin_dir.assert_not_called()
        app.ui_call.assert_any_call(app._set_build_status, "Build Failed (File Lock)")

    def test_missing_header_is_not_a_lock(self):
        app = self.run_build(1, ["fatal error C1083: Cannot open include file: 'missing.h'"])
        app.ui_call.assert_any_call(app._set_build_status, "Build Failed")

    def test_success_refreshes_binary_directory(self):
        app = self.run_build(0, [])
        app.find_bin_dir.assert_called_once_with()
        app.ui_call.assert_any_call(app._set_build_status, "Build Complete")
