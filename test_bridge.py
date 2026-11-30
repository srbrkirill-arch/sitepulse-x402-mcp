import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp_bridge import call_sitepulse, handle_rpc  # noqa: E402


class BridgeTests(unittest.TestCase):
    def test_mcp_tools_list(self) -> None:
        resp = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(resp["result"]["tools"][0]["name"], "sitepulse_x402_call")

    def test_invalid_audit_type_raises(self) -> None:
        with self.assertRaises(ValueError):
            call_sitepulse("invalid", "https://srbrkirill-arch.github.io")


if __name__ == "__main__":
    unittest.main()
