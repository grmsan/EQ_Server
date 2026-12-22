import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "runtime_inventory.py"


class RuntimeInventoryTests(unittest.TestCase):
    def invoke(self, *documents):
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for index, document in enumerate(documents):
                path = Path(directory) / f"private-{index}.json"
                if document is not None:
                    path.write_text(document, encoding="utf-8")
                paths.append(str(path))
            result = subprocess.run(
                [sys.executable, str(SCRIPT), *paths], cwd=directory,
                text=True, capture_output=True, timeout=10,
            )
            output = result.stdout + result.stderr
            self.assertNotIn("private-", output)
            self.assertNotIn("Traceback", output)
            return result

    def test_ports_and_target_comparison(self):
        db = dict(host="private-host", db="private-db", port="3306",
                  username="private-user", password="private-password")
        server = dict(database=db, qsdatabase=db, ucs=dict(port="7778"),
                      world=dict(tcp=dict(port=9001)),
                      zones=dict(ports=dict(low=7100, high="7199")))
        first = json.dumps(dict(server=server))
        result = self.invoke(first, first)
        self.assertEqual(result.returncode, 0)
        for port in ("7778", "9001", "7100", "7199"):
            self.assertIn(port, result.stdout)
        self.assertIn("same", result.stdout.lower())
        db["db"] = "private-other"
        self.assertIn("different", self.invoke(first, json.dumps(dict(server=server))).stdout.lower())

    def test_untrusted_input(self):
        for document in (None, "{private-invalid", "[]", '{"server": null}'):
            with self.subTest(document=document):
                self.assertNotEqual(self.invoke(document).returncode, 0)
        self.invoke('{"server":{"ucs":{"port":"private-value"}}}')


if __name__ == "__main__":
    unittest.main()
