import asyncio
import sys
import time
import uuid
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone

from mcp import Client
from mcp.client.stdio import StdioServerParameters


BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)


# Available MCP tools
tools = [
    ("add_numbers", {"a": 5, "b": 3}),
    ("multiply_numbers", {"a": 4, "b": 6}),
    ("count_words", {"text": "This is our project"})
]


# Scenario name, call count, tool count, delay
scenarios = [
    ("S1", 5, 3, 0),
    ("S2", 15, 3, 0.5),
    ("S3", 30, 3, 0.2),
    ("S4", 50, 1, 0),
    ("S5", 100, 3, 0),
    ("S6", 100, 1, 0)
]


async def run_session(name, call_count, tool_count, delay):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "server.py")]
    )

    session_id = str(uuid.uuid4())
    logs = []

    async with Client(server_params) as client:

        start_time = None

        for i in range(call_count):

            tool_name, arguments = tools[i % tool_count]

            timestamp = datetime.now(timezone.utc).isoformat()
            current_time = time.perf_counter()

            if start_time is None:
                start_time = current_time

            elapsed = current_time - start_time

            result = await client.call_tool(
                tool_name,
                arguments
            )

            status = "error" if result.is_error else "success"

            logs.append({
                "scenario": name,
                "session_id": session_id,
                "timestamp": timestamp,
                "tool_name": tool_name,
                "status": status,
                "elapsed_seconds": elapsed
            })

            if delay > 0 and i < call_count - 1:
                await asyncio.sleep(delay)

    print(f"{name} completed - {len(logs)} calls")

    return logs


async def main():

    all_logs = []

    for scenario in scenarios:
        logs = await run_session(*scenario)
        all_logs.extend(logs)

    df = pd.DataFrame(all_logs)

    df.to_csv(
        LOG_DIR / "pilot_activity_logs.csv",
        index=False
    )

    print("\n--- Pilot Session Summary ---")

    print("Total sessions:", df["session_id"].nunique())
    print("Total calls:", len(df))
    print("Successful calls:", (df["status"] == "success").sum())
    print("Failed calls:", (df["status"] == "error").sum())


if __name__ == "__main__":
    asyncio.run(main())