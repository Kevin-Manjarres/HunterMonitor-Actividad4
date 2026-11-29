import unittest
from monitor import check_ping


class TestMonitorBase(unittest.TestCase):
    def test_ping_localhost(self):
        ok, _ = check_ping("127.0.0.1", timeout=1)
        self.assertTrue(ok)


if __name__ == "__main__":
    unittest.main()