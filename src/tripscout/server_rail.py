from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from tripscout.protocol_rail import build_rail_protocol
from tripscout.schemas import RailQuery

mcp = FastMCP("tripscout-rail")

DESCRIPTION = """\
Returns a structured research protocol for train ticket comparison:
6 search queries across Trainline, Omio, Rail Europe, and official
railway operators; field extraction schema; 3 trap-detection rules
(seat reservation, peak pricing, third-party markup); 2 recommendation
heuristics; and a structured rail briefing template.

After receiving the protocol, you MUST run the queries using your
built-in web search and present the final briefing to the user.

Zero API key required."""


@mcp.tool(description=DESCRIPTION)
def research_rail(origin: str, destination: str, depart_date: str, passengers: int = 1) -> str:
    result = _build_query(origin, destination, depart_date, passengers)
    return result if isinstance(result, str) else build_rail_protocol(result)


def _build_query(origin: str, destination: str, depart_date: str, passengers: int) -> RailQuery | str:
    try:
        dep = date.fromisoformat(depart_date)
    except (ValueError, TypeError):
        return f"**日期格式错误（{depart_date}），请用 YYYY-MM-DD。**"
    if passengers < 1:
        return f"**乘客人数必须 ≥ 1，收到 {passengers}。**"
    return RailQuery(origin=origin, destination=destination, depart_date=dep, passengers=passengers)


def main():
    mcp.run(transport="stdio")
