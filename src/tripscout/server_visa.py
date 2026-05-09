from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from tripscout.protocol_visa import build_visa_protocol
from tripscout.schemas import VisaQuery

mcp = FastMCP("tripscout-visa")

DESCRIPTION = """\
Returns a structured research protocol for visa requirements: 6 search
queries targeting official embassy sites, e-visa portals, IATA Timatic,
and government sources; field extraction schema; 3 trap-detection rules
(fake agencies, passport validity, expedited fees); 2 recommendation
heuristics; and a structured visa briefing template.

After receiving the protocol, you MUST run the queries using your
built-in web search, extract the fields, apply the rules, fill the
template, and present the visa briefing to the user.

Zero API key required. Always prefer .gov and embassy domains."""


@mcp.tool(description=DESCRIPTION)
def research_visa(
    nationality: str,
    destination: str,
    entry_date: str,
    exit_date: str,
    purpose: str = "tourism",
) -> str:
    result = _build_query(nationality, destination, entry_date, exit_date, purpose)
    return result if isinstance(result, str) else build_visa_protocol(result)


def _build_query(
    nationality: str, destination: str, entry_date: str, exit_date: str, purpose: str
) -> VisaQuery | str:
    try:
        entry, exit_ = date.fromisoformat(entry_date), date.fromisoformat(exit_date)
    except (ValueError, TypeError):
        return f"**日期格式错误（{entry_date}/{exit_date}），请用 YYYY-MM-DD。**"
    if entry >= exit_:
        return f"**入境日期必须早于出境日期：{entry_date} ≥ {exit_date}。**"
    return VisaQuery(
        nationality=nationality, destination=destination, entry_date=entry, exit_date=exit_, purpose=purpose
    )


def main():
    mcp.run(transport="stdio")
