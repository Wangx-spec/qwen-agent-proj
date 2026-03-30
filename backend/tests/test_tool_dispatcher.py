import unittest

from backend.tools import ToolDispatcher


class ToolDispatcherTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.dispatcher = ToolDispatcher()

    def test_dispatch_success_with_dict_params(self) -> None:
        result = self.dispatcher.dispatch("calculate_sum", {"a": 1, "b": 2})
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], "3")

    def test_dispatch_success_with_json_string(self) -> None:
        result = self.dispatcher.dispatch("calculate_sum", '{"a": 5, "b": 6}')
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], "11")

    def test_dispatch_missing_required_params(self) -> None:
        result = self.dispatcher.dispatch("calculate_sum", {"a": 1})
        self.assertFalse(result["ok"])
        self.assertIn("Missing required params", result["error"])

    def test_dispatch_unknown_tool(self) -> None:
        result = self.dispatcher.dispatch("not_exists", {})
        self.assertFalse(result["ok"])
        self.assertIn("Tool not found", result["error"])


if __name__ == "__main__":
    unittest.main()
