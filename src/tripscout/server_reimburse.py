from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from tripscout.protocol_reimburse import build_reimburse_protocol
from tripscout.schemas import ReimburseQuery

mcp = FastMCP("tripscout-reimburse")

DESCRIPTION = """\
Returns a structured research protocol for business travel expense
reimbursement: 6 search queries targeting per diem rates, employer
T&E policies, tax deduction rules, VAT refund eligibility, and digital
receipt best practices; field extraction schema; 3 trap-detection rules;
2 recommendation heuristics; and a structured expense report template.

After receiving the protocol, you MUST run the queries using your
built-in web search and present the expense guide to the user.

Zero API key required. Always confirm with your company's written policy."""


@mcp.tool(description=DESCRIPTION)
def research_reimburse(
    trip_purpose: str,
    origin_country: str,
    destination: str,
    trip_start: str,
    trip_end: str,
    employer_country: str,
    estimated_budget: str = "",
) -> str:
    result = _build_query(
        trip_purpose,
        origin_country,
        destination,
        trip_start,
        trip_end,
        employer_country,
        estimated_budget,
    )
    return result if isinstance(result, str) else build_reimburse_protocol(result)


def _build_query(
    trip_purpose: str,
    origin_country: str,
    destination: str,
    trip_start: str,
    trip_end: str,
    employer_country: str,
    estimated_budget: str,
) -> ReimburseQuery | str:
    try:
        ts, te = date.fromisoformat(trip_start), date.fromisoformat(trip_end)
    except (ValueError, TypeError):
        return f"**日期格式错误（{trip_start}/{trip_end}），请用 YYYY-MM-DD。**"
    if ts >= te:
        return f"**出发日期必须早于返回日期：{trip_start} ≥ {trip_end}。**"
    return ReimburseQuery(
        trip_purpose=trip_purpose,
        origin_country=origin_country,
        destination=destination,
        trip_start=ts,
        trip_end=te,
        employer_country=employer_country,
        estimated_budget=estimated_budget,
    )


def main():
    mcp.run(transport="stdio")
