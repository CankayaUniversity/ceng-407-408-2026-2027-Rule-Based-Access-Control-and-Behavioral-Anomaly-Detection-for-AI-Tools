"""Isolated stdio policy fixture for the three arithmetic and text pilot tools."""

import argparse
import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

POLICY = Path(__file__).with_name("policy.json")


def add_numbers(a: int, b: int) -> int:
    return a + b


def multiply_numbers(a: int, b: int) -> int:
    return a * b


def count_words(text: str) -> int:
    return len(text.split())


TOOLS = {fn.__name__: fn for fn in (add_numbers, multiply_numbers, count_words)}


def permissions(profile, path=POLICY):
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    names = config.get(profile) if isinstance(config, dict) else None
    if not isinstance(names, list) or not all(isinstance(n, str) and n in TOOLS for n in names):
        return set()
    return set(names)


def check(allowed, name, args):
    if name not in allowed:
        return "not_allowed"
    if name == "count_words":
        text = args.get("text")
        valid = set(args) == {"text"} and isinstance(text, str) and len(text) <= 1000 and text.strip()
    else:
        valid = set(args) == {"a", "b"} and all(
            type(x) is int and abs(x) <= 1_000_000 for x in args.values()
        )
    return "valid" if valid else "invalid_arguments"


class PilotServer(MCPServer):
    def __init__(self, profile, audit):
        super().__init__("Policy checks")
        self.allowed = permissions(profile)
        self.audit = audit
        self.session_id = uuid.uuid4().hex
        for fn in TOOLS.values():
            self.tool()(fn)

    async def call_tool(self, name, arguments, context=None):
        start = time.perf_counter_ns()
        reason = check(self.allowed, name, arguments)
        elapsed = time.perf_counter_ns() - start
        allowed = reason == "valid"
        event = dict(
            utc=datetime.now(timezone.utc).isoformat(),
            session=self.session_id,
            tool=name if name in TOOLS else "unknown",
            decision="ALLOW" if allowed else "DENY",
            reason=reason,
            check_ns=elapsed,
            outcome="blocked",
        )
        try:
            if not allowed:
                message = TextContent(type="text", text=f"DENY {reason}")
                return CallToolResult(is_error=True, content=[message])
            event["outcome"] = "failed"
            result = await super().call_tool(name, arguments, context)
            if not result.is_error:
                event["outcome"] = "success"
            return result
        finally:
            with self.audit.open("a", encoding="utf-8") as log:
                print(json.dumps(event), file=log)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile")
    parser.add_argument("audit", type=Path)
    args = parser.parse_args()
    PilotServer(args.profile, args.audit).run(transport="stdio")
