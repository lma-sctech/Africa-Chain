import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "runner"))
import private_link as gate


class Boundaries(unittest.TestCase):
    def test_local(self):
        for path in ("/api/pull", "/api/show", "/api/v1/runner/status", "/api/chat?x",
                     "https://example.invalid/", "/api/ps?token=secret"):
            self.assertIsNone(gate.Local.forward(None, "POST", path, b"{}"))
        self.assertIsNone(gate.Local.forward(None, "POST", "/api/chat", b'{"model":"other"}'))
        self.assertIsNone(gate.Diagnostic.forward(None, "GET", "/other", b""))
        self.assertIsNone(gate.Diagnostic.forward(None, "GET", "/check", b"secret"))

    @patch.object(gate.http.client, "HTTPSConnection")
    def test_probe(self, connect):
        conn = connect.return_value
        response = conn.getresponse.return_value
        response.status = 302
        self.assertFalse(gate.probe())
        response.status = 200
        response.read.return_value = b'{"IsTor":false}'
        self.assertFalse(gate.probe())
        response.read.return_value = b'{"IsTor":true,"IP":"127.0.0.1"}'
        self.assertFalse(gate.probe())
        conn.set_tunnel.assert_called_with("check.torproject.org", 443)
        conn.request.assert_called_with("GET","/api/ip",headers={"User-Agent":"SC-Hub-Diagnostic/1.0"})
        conn.getresponse.side_effect = OSError()
        with self.assertRaises(OSError):
            gate.probe()

    def test_no_raw_log(self):
        with patch("sys.stderr", new_callable=io.StringIO) as output:
            gate.Quiet.log_message(None, "private-canary")
            self.assertEqual(output.getvalue(), "")

    @patch.object(gate.socket, "if_nameindex", return_value=[(1,"lo"),(2,"eth0")])
    def test_non_isolated(self, _):
        self.assertFalse(gate.isolated())


if __name__ == "__main__":
    unittest.main()
