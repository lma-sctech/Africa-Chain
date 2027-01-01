import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "infra"))
from tunnel import WAIT, classify, resolve, should_block


class TunnelTests(unittest.TestCase):
    def test_remote_listener_can_expire(self):
        self.assertFalse(should_block(classify("remote port forwarding failed for listen port 18725")))
        for reason in ("auth", "identity", "policy"):
            self.assertTrue(should_block(reason))

    def test_local_socket_refusal_is_not_an_authentication_attempt(self):
        msg = "ssh: connect to host 100.64.1.2 port 22: Permission denied\r\n"
        self.assertEqual(classify(msg), "network")
        self.assertEqual(classify(msg + "Permission denied (publickey)."), "auth")
        self.assertEqual(classify('Load key "runner": Permission denied'), "auth")

    def test_never_retry_key_errors(self):
        self.assertEqual(classify("Host key verification failed"), "identity")
        self.assertEqual(classify("Permission denied (publickey)."), "auth")
        self.assertEqual(classify("remote port forwarding failed"), "port")
        self.assertEqual(classify("Connection timed out"), "network")
        self.assertEqual(WAIT, (5, 15, 30, 60, 120))

    def test_binding(self):
        cfg = dict(device="pc", server="srv", ip="100.64.1.2")
        peer = dict(
            ID="srv", Online=True, TailscaleIPs=["100.64.1.2"], Active=True, Relay="abc"
        )
        status = dict(
            BackendState="Running", Self=dict(Online=True, ID="pc"), Peer={"p": peer}
        )
        self.assertEqual(resolve(status, cfg), ("online", "relay"))
        peer["CurAddr"] = "test"
        self.assertEqual(resolve(status, cfg), ("online", "direct"))
        for field in cfg:
            self.assertNotEqual(resolve(status, {**cfg, field: "other"})[0], "online")
        status["BackendState"] = "NeedsLogin"
        self.assertEqual(resolve(status, cfg)[0], "offline")


if __name__ == "__main__":
    unittest.main()
