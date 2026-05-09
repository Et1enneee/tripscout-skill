from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from tripscout.protocol_flight import build_flight_protocol
from tripscout.schemas import FlightQuery

mcp = FastMCP("tripscout-flight")

DESCRIPTION = """\
Returns a structured research protocol for flight comparison: 6 search
queries across Google Flights, Skyscanner, Kayak, Momondo, Trip.com, and
CheapOair; field extraction schema; 3 trap-detection rules (baggage,
connections, hidden fees); 2 recommendation heuristics; and a 6-section
Markdown template with dual-currency pricing (CNY + USD).

After receiving the protocol, you MUST run the queries using your
built-in web search, extract the fields, apply the rules, fill the
template, and present the final briefing to the user.

Zero API key required."""


@mcp.tool(description=DESCRIPTION)
def research_flight(
    origin: str, destination: str, depart_date: str, return_date: str, passengers: int = 1
) -> str:
    result = _build_query(origin, destination, depart_date, return_date, passengers)
    return result if isinstance(result, str) else build_flight_protocol(result)


def _build_query(
    origin: str, destination: str, depart_date: str, return_date: str, passengers: int
) -> FlightQuery | str:
    try:
        dep, ret = date.fromisoformat(depart_date), date.fromisoformat(return_date)
    except (ValueError, TypeError):
        return f"**日期格式错误（{depart_date}/{return_date}），请用 YYYY-MM-DD。**"
    if dep >= ret:
        return f"**出发日期必须早于返程日期：{depart_date} ≥ {return_date}。**"
    if passengers < 1:
        return f"**乘客人数必须 ≥ 1，收到 {passengers}。**"
    return FlightQuery(
        origin=origin, destination=destination, depart_date=dep, return_date=ret, passengers=passengers
    )


def main():
    mcp.run(transport="stdio")
