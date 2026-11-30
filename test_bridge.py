import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp_bridge import ALLOWED_ROUTES, call_hub, handle_rpc  # noqa: E402


class BridgeTests(unittest.TestCase):
    def test_mcp_tools_list_and_40_routes(self) -> None:
        self.assertEqual(len(ALLOWED_ROUTES), 40)
        resp = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        names = [t["name"] for t in resp["result"]["tools"]]
        self.assertEqual(names, ["x402_hub_catalog", "x402_hub_call"])
        for t in resp["result"]["tools"]:
            self.assertTrue(t["annotations"]["readOnlyHint"])

    def test_invalid_route_raises(self) -> None:
        with self.assertRaises(ValueError):
            call_hub("/v1/unknown", {"url": "https://srbrkirill-arch.github.io"})


if __name__ == "__main__":
    unittest.main()
