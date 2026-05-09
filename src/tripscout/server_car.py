from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from tripscout.protocol_car import build_car_protocol
from tripscout.schemas import CarRentalQuery

mcp = FastMCP("tripscout-car")

DESCRIPTION = """\
Returns a structured research protocol for car rental comparison:
6 search queries across Rentalcars.com, Kayak, Expedia, AutoEurope,
local companies, and official rental sites; field extraction schema;
3 trap-detection rules (CDW not included, mileage limits, young driver /
cross-border fees); 2 recommendation heuristics; and a structured
car rental briefing template.

After receiving the protocol, you MUST run the queries using your
built-in web search and present the final briefing to the user.

Zero API key required."""


@mcp.tool(description=DESCRIPTION)
def research_car(
    pickup_location: str,
    dropoff_location: str,
    pickup_date: str,
    dropoff_date: str,
    driver_age: int = 30,
) -> str:
    result = _build_query(pickup_location, dropoff_location, pickup_date, dropoff_date, driver_age)
    return result if isinstance(result, str) else build_car_protocol(result)


def _build_query(
    pickup_location: str,
    dropoff_location: str,
    pickup_date: str,
    dropoff_date: str,
    driver_age: int,
) -> CarRentalQuery | str:
    try:
        pu, do = date.fromisoformat(pickup_date), date.fromisoformat(dropoff_date)
    except (ValueError, TypeError):
        return f"**日期格式错误（{pickup_date}/{dropoff_date}），请用 YYYY-MM-DD。**"
    if pu >= do:
        return f"**取车日期必须早于还车日期：{pickup_date} ≥ {dropoff_date}。**"
    return CarRentalQuery(
        pickup_location=pickup_location,
        dropoff_location=dropoff_location,
        pickup_date=pu,
        dropoff_date=do,
        driver_age=driver_age,
    )


def main():
    mcp.run(transport="stdio")
