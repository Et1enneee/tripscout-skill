from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from tripscout.protocol_roaming import build_roaming_protocol
from tripscout.schemas import RoamingQuery

mcp = FastMCP("tripscout-roaming")

DESCRIPTION = """\
Returns a structured research protocol for international roaming /
eSIM / local SIM comparison: 6 search queries across Airalo, Holafly,
Nomad, local carriers, home carrier roaming, and pocket WiFi; field
extraction schema; 3 trap-detection rules (throttled speed, eSIM
compatibility, coverage gaps); 2 recommendation heuristics; and a
structured connectivity briefing template.

After receiving the protocol, you MUST run the queries using your
built-in web search and present the final briefing to the user.

Zero API key required."""


@mcp.tool(description=DESCRIPTION)
def research_roaming(
    home_country: str,
    destination: str,
    travel_start: str,
    travel_end: str,
    data_gb: str = "5",
) -> str:
    result = _build_query(home_country, destination, travel_start, travel_end, data_gb)
    return result if isinstance(result, str) else build_roaming_protocol(result)


def _build_query(
    home_country: str, destination: str, travel_start: str, travel_end: str, data_gb: str
) -> RoamingQuery | str:
    try:
        ts, te = date.fromisoformat(travel_start), date.fromisoformat(travel_end)
    except (ValueError, TypeError):
        return f"**日期格式错误（{travel_start}/{travel_end}），请用 YYYY-MM-DD。**"
    if ts >= te:
        return f"**出发日期必须早于返回日期：{travel_start} ≥ {travel_end}。**"
    return RoamingQuery(
        home_country=home_country,
        destination=destination,
        travel_start=ts,
        travel_end=te,
        data_gb=data_gb,
    )


def main():
    mcp.run(transport="stdio")
