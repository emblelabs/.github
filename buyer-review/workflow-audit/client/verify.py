"""Check the Emble Labs workflow tools with the public MCP Python SDK."""
import argparse
import asyncio
from importlib.metadata import version
import json
import re
from urllib.parse import urlsplit

import httpx2
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client

PUBLIC = "https://emblelabs.com/api/workflow-audit"
CLINIC = "audit_clinic_bookings"
SUPPLY = "compare_odoo_confirmation"
MATCH = {"currentCents": 1000, "offeredCents": 1000}
CUSTOM = [
    {"call": "C004", "start": "17:00", "status": "booked"},
    {"call": "C005", "start": "17:00", "status": "booked"},
    {"call": "C006", "start": "17:30", "status": "booked"},
    {"call": "C007", "start": "17:45", "status": "cancelled"},
]
# Five distinct calls. Compare critical fields independently of schema validation.
CASES = {
    "clinic": (CLINIC, {"scenario": "checked"},
               {"exclusiveMatches": 4, "booked": 4, "cancelled": 0}),
    "custom": (CLINIC, {"events": CUSTOM},
               {"exclusiveMatches": 1, "booked": 3, "cancelled": 1}),
    "price_cut": (SUPPLY, {"offeredCents": 1000},
                  {"currentDeltaCents": -300, "decision": "hold_for_review"}),
    "dispatch": (SUPPLY, {**MATCH, "timing": "dispatch"},
                 {"shortageByDeadline": None, "decision": "hold_for_review"}),
    "matched": (SUPPLY, {**MATCH, "timing": "arrival"},
                {"shortageByDeadline": 0, "decision": "matches_checked_fields"}),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


async def probe(session, baseline):
    info = await session.initialize()
    require(info.server_info.name == "com.emblelabs/workflow-audit", "Unexpected tool server")
    listed = await session.list_tools()
    schemas = {t.name: t.output_schema is not None for t in listed.tools}
    require(schemas == {CLINIC: not baseline, SUPPLY: not baseline},
            "Unexpected tool set or schemas. Use --baseline only for the old build.")
    answers, observed = {}, {}
    for case, (name, arguments, expected) in CASES.items():
        reply = await session.call_tool(name, arguments)
        data = reply.structured_content
        require(not reply.is_error and isinstance(data, dict), f"{case}: no successful result")
        require(len(reply.content) == 1 and json.loads(reply.content[0].text) == data,
                f"{case}: text and structured answers disagree")
        fields = {k: data[k] for k in expected}
        require(fields == expected and all(type(fields[k]) is type(v) for k, v in expected.items()),
                f"{case}: unexpected fields")
        answers[case], observed[case] = reply, fields

    # Modify deep copies only. validate_tool_result uses the cached tools/list schemas.
    altered = {
        "missing_occupancy": ("clinic", lambda d: d["promises"][0].pop("occupancy")),
        "string_cents": ("price_cut", lambda d: d.update(currentDeltaCents="-300")),
        "match_with_unknown_shortage": ("matched", lambda d: d.update(shortageByDeadline=None)),
        "exclusive_with_two_bookings": ("clinic", lambda d: d["promises"][0].update(occupancy=2)),
    }
    first = answers["clinic"].structured_content["promises"][0]
    require(first["exclusive"] is True and first["occupancy"] == 1, "Invalid clinic control")
    checks = {}
    for case, (source, change) in altered.items():
        copy = answers[source].model_copy(deep=True)
        change(copy.structured_content)
        copy.content[0].text = json.dumps(copy.structured_content)
        try:
            await session.validate_tool_result(CASES[source][0], copy)
        except RuntimeError as exc:
            if not str(exc).startswith("Invalid structured content returned by tool "):
                raise
            checks[case] = "rejected"
        else:
            checks[case] = "accepted"
    require(all(value == ("accepted" if baseline else "rejected") for value in checks.values()),
            f"Unexpected handling of altered replies: {checks}")
    return {"sdk": "mcp " + version("mcp"), "protocol": info.protocol_version,
            "serverVersion": info.server_info.version, "outputSchemas": schemas,
            "observed": observed, "inMemoryControls": checks}


async def run(url, baseline):
    require(version("mcp") == "2.4.1", "Install mcp==2.4.1")
    if url != PUBLIC:
        require(re.fullmatch(r"http://127\.0\.0\.1:[1-9][0-9]{0,4}/api/workflow-audit", url)
                and urlsplit(url).port <= 65535, "Use the documented loopback or Emble URL")
    require(url != PUBLIC or not baseline, "Baseline is for a local historical build only")
    expected = iter(["initialize", "notifications/initialized", "tools/list"] + ["tools/call"] * len(CASES))

    async def guard(request):
        require(request.method == "POST" and str(request.url) == url
                and json.loads(request.content)["method"] == next(expected, None),
                "Unexpected request, redirect or retry")

    async with httpx2.AsyncClient(trust_env=False, timeout=20, event_hooks={"request": [guard]}) as http:
        async with streamable_http_client(url, http_client=http, terminate_on_close=False) as streams:
            async with ClientSession(*streams, read_timeout_seconds=25) as session:
                result = await probe(session, baseline)
    require(next(expected, None) is None, "Incomplete exchange")
    return {"target": "public" if url == PUBLIC else "loopback", **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--baseline", action="store_true", help="Require no output schemas on the old local build")
    args = parser.parse_args()
    print(json.dumps(asyncio.run(run(args.url, args.baseline)), indent=2))
