from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from tripscout.protocol_hotel import build_hotel_protocol
from tripscout.schemas import HotelQuery

mcp = FastMCP("tripscout-hotel")

DESCRIPTION = """\
Returns a structured research protocol for hotel comparison: 6 search
queries across Booking.com, Agoda, Trip.com, Hotels.com, Expedia, and
the official hotel website; field extraction schema; 3 trap-detection
rules; 2 recommendation heuristics; and a 6-section Markdown template.

After receiving the protocol, you MUST run the queries using your
built-in web search, extract the fields, apply the rules, fill the
template, and present the final briefing to the user.

Zero API key required."""


@mcp.tool(description=DESCRIPTION)
def research_hotel(name: str, city: str, checkin: str, checkout: str, guests: int = 2) -> str:
    result = _build_query(name, city, checkin, checkout, guests)
    return result if isinstance(result, str) else build_hotel_protocol(result)


def _build_query(name: str, city: str, checkin: str, checkout: str, guests: int) -> HotelQuery | str:
    try:
        ci, co = date.fromisoformat(checkin), date.fromisoformat(checkout)
    except (ValueError, TypeError):
        return f"**日期格式错误（{checkin}/{checkout}），请用 YYYY-MM-DD。**"
    if ci >= co:
        return f"**入住日期必须早于退房日期：{checkin} ≥ {checkout}。**"
    if guests < 1:
        return f"**入住人数必须 ≥ 1，收到 {guests}。**"
    return HotelQuery(name=name, city=city, checkin=ci, checkout=co, guests=guests)


def main():
    mcp.run(transport="stdio")
