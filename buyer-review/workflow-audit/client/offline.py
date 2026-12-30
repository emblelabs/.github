"""Feed saved, synthetic results to two real SDK sessions with no network transport."""
import asyncio
from importlib.metadata import version
import json
from pathlib import Path

import httpx2
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client

from verify import probe, require

ROOT = Path(__file__).parent
URL = "https://example.invalid/recorded-exchange"


async def replay(previous):
    fixture = json.loads((ROOT / "fixtures.json").read_bytes())
    if previous:
        for tool in fixture["tools"]:
            tool.pop("outputSchema")
    replies = list(fixture["results"].values())
    initialization = {
        "protocolVersion": "2025-11-25", "capabilities": {"tools": {"listChanged": False}},
        "serverInfo": {"name": "com.emblelabs/workflow-audit", "version": "1.0.0"},
    }
    seen = []

    def respond(request):
        require(request.method == "POST" and str(request.url) == URL, "Unexpected transport request")
        payload = json.loads(request.content)
        method = payload["method"]
        seen.append(method)
        if method == "initialize":
            result = initialization
        elif method == "notifications/initialized":
            return httpx2.Response(202)
        elif method == "tools/list":
            result = {"tools": fixture["tools"]}
        elif method == "tools/call" and replies:
            row = replies.pop(0)
            args = payload["params"]
            require(args["name"] == row["name"] and args["arguments"] == row["args"], "Changed inputs")
            data = row["result"]
            result = {"structuredContent": data, "content": [{"type": "text", "text": json.dumps(data)}]}
        else:
            raise ValueError("Unexpected operation")
        return httpx2.Response(200, json={"jsonrpc": "2.0", "id": payload["id"], "result": result})

    async with httpx2.AsyncClient(transport=httpx2.MockTransport(respond), trust_env=False) as http:
        async with streamable_http_client(URL, http_client=http, terminate_on_close=False) as streams:
            async with ClientSession(*streams, read_timeout_seconds=10) as session:
                output = await probe(session, previous)
    require(not replies and seen == ["initialize", "notifications/initialized", "tools/list"] +
            ["tools/call"] * 5, "Incomplete test")
    name = "baseline" if previous else "candidate"
    recorded = json.loads((ROOT / (name + ".json")).read_bytes())
    require({"target": "loopback", **output} == recorded, "Different from the saved run")
    print(name, json.dumps(output["inMemoryControls"], sort_keys=True))
    return output["observed"]


async def main():
    require(version("mcp") == "2.4.1", "Use the pinned SDK from requirements.txt")
    first = await replay(True)
    second = await replay(False)
    require(first == second, "Unexpected change to valid results")
    print("Same five valid results. The SDK rejected all four altered copies with the new definitions.")


if __name__ == "__main__":
    asyncio.run(main())
