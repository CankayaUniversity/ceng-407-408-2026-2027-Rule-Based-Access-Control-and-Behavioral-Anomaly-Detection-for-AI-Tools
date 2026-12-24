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


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "server.py")]
    )

    session_id = str(uuid.uuid4())
    logs = []

    tool_calls = [
        ("add_numbers", {"a": 5, "b": 3}),
        ("multiply_numbers", {"a": 4, "b": 6}),
        ("count_words", {"text": "This is our project"}),
        ("add_numbers", {"a": 10, "b": 20}),
        ("multiply_numbers", {"a": 7, "b": 8})
    ]

    async with Client(server_params) as client:

        start_time = None

        for tool_name, arguments in tool_calls:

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
                "session_id": session_id,
                "timestamp": timestamp,
                "tool_name": tool_name,
                "status": status,
                "elapsed_seconds": elapsed
            })

            print(tool_name, "-", status)

    # Save activity logs
    log_df = pd.DataFrame(logs)

    file_path = LOG_DIR / "mcp_activity_logs.csv"

    log_df.to_csv(
        file_path,
        mode="a",
        header=not file_path.exists(),
        index=False
    )

    print("\nSession ID:", session_id)
    print("Total tool calls:", len(logs))
    print("Logs saved successfully.")

    print(log_df.to_string(index=False))


if __name__ == "__main__":
    asyncio.run(main())