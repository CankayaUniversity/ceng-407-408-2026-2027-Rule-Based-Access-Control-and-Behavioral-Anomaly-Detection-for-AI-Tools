import json
import operator
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

from server import permissions

SERVER = Path(__file__).with_name("server.py")


def requests():
    for name, op in [("add_numbers", operator.add), ("multiply_numbers", operator.mul)]:
        for a, b in [(1, 2), (-4, 6), (0, 7), (1_000_000, -1_000_000)]:
            yield "math", name, dict(a=a, b=b), "valid", str(op(a, b))
        for args in [dict(a=True, b=1), dict(a="5", b=2), dict(a=1),
                     dict(a=1_000_001, b=1), dict(a=2, b=1, x=0)]:
            yield "math", name, args, "invalid_arguments", None
    for text, count in [("hello", 1), ("two words", 2), ("a b c", 3), ("x" * 1000, 1)]:
        yield "text", "count_words", dict(text=text), "valid", str(count)
    for args in [dict(text="  "), dict(text="x" * 1001), dict(text=8), {}]:
        yield "text", "count_words", args, "invalid_arguments", None
    for name in ["add_numbers", "multiply_numbers", "count_words"]:
        is_text = name == "count_words"
        for profile in ["none", "math" if is_text else "text"]:
            for i in [1, 2]:
                args = dict(text="word " * i) if is_text else dict(a=i, b=3)
                yield profile, name, args, "not_allowed", None
    yield "all", "unknown_tool", {}, "not_allowed", None


class AccessTests(unittest.IsolatedAsyncioTestCase):
    def test_invalid_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "policy.json"
            self.assertFalse(permissions("math", path))
            for data in ['{', 'null', '{"math":["*"]}', '{"math":"add_numbers"}', '{}']:
                path.write_text(data)
                self.assertFalse(permissions("math", path))

    async def test_stdio(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit = Path(tmp) / "events.jsonl"
            for profile in ["math", "text", "none", "all"]:
                params = StdioServerParameters(
                    command=sys.executable, args=[str(SERVER), profile, str(audit)]
                )
                async with Client(params) as client:
                    for p, tool, args, reason, value in requests():
                        if profile != p:
                            continue
                        with self.subTest(profile=p, tool=tool, args=args):
                            result = await client.call_tool(tool, args)
                            event = json.loads(audit.read_text().splitlines()[-1])
                            denied = reason != "valid"
                            self.assertEqual(result.is_error, denied)
                            self.assertEqual(result.content[0].text, value or f"DENY {reason}")
                            self.assertEqual(event["reason"], reason)
                            self.assertEqual(event["decision"], "DENY" if denied else "ALLOW")
                            self.assertEqual(event["outcome"], "blocked" if denied else "success")
                            self.assertGreaterEqual(event["check_ns"], 0)
                            self.assertEqual(set(event), {
                                "utc", "session", "tool", "decision", "reason", "check_ns", "outcome"
                            })
            self.assertEqual(len(audit.read_text().splitlines()), 39)
