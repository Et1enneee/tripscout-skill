from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import FastMCP

from tripscout.protocol_car import build_car_protocol
from tripscout.protocol_flight import build_flight_protocol
from tripscout.protocol_hotel import build_hotel_protocol
from tripscout.protocol_rail import build_rail_protocol
from tripscout.protocol_reimburse import build_reimburse_protocol
from tripscout.protocol_roaming import build_roaming_protocol
from tripscout.protocol_visa import build_visa_protocol
from tripscout.schemas import (
    CarRentalQuery,
    FlightQuery,
    HotelQuery,
    RailQuery,
    ReimburseQuery,
    RoamingQuery,
    VisaQuery,
)

mcp = FastMCP("tripscout")

DESCRIPTION = """\
Returns a COMPLETE structured research protocol for an entire trip,
covering up to 7 travel dimensions: hotel, flight, visa, rail, car
rental, roaming/eSIM, and expense reimbursement.

Provide as many details as you can — the tool generates protocols
for every applicable dimension. The host LLM then executes each
protocol's search queries using its built-in web search.

Zero API key required. One tool, one trip, everything covered."""


@mcp.tool(description=DESCRIPTION)
def research_trip(
    origin: str = "",
    destination: str = "",
    depart_date: str = "",
    return_date: str = "",
    passengers: int = 1,
    nationality: str = "",
    trip_purpose: str = "tourism",
    hotel_name: str = "",
    driver_age: int = 30,
    data_gb: str = "5",
    estimated_budget: str = "",
) -> str:
    try:
        dep = date.fromisoformat(depart_date) if depart_date else None
        ret = date.fromisoformat(return_date) if return_date else None
    except (ValueError, TypeError):
        return f"**日期格式错误，请用 YYYY-MM-DD。收到 depart={depart_date}, return={return_date}。**"

    parts: list[str] = [
        "# TripScout · 全量旅行调研协议\n\n"
        "**THIS IS AN INTERNAL PROTOCOL, NOT A USER-FACING MESSAGE.**\n"
        "**Execute each section's search queries below using your web search tool.**\n"
        "**Present only the final filled briefing to the user — never the raw protocol.**\n"
    ]

    section_num = 0

    if origin and destination and dep and ret:
        section_num += 1
        fq = FlightQuery(
            origin=origin, destination=destination, depart_date=dep, return_date=ret, passengers=passengers
        )
        parts.append(f"\n---\n## Section {section_num}: Flight\n\n{build_flight_protocol(fq)}")

    if hotel_name and destination and dep and ret:
        section_num += 1
        hq = HotelQuery(name=hotel_name, city=destination, checkin=dep, checkout=ret, guests=passengers)
        parts.append(f"\n---\n## Section {section_num}: Hotel\n\n{build_hotel_protocol(hq)}")

    if nationality and destination and dep and ret:
        section_num += 1
        vq = VisaQuery(
            nationality=nationality,
            destination=destination,
            entry_date=dep,
            exit_date=ret,
            purpose=trip_purpose,
        )
        parts.append(f"\n---\n## Section {section_num}: Visa\n\n{build_visa_protocol(vq)}")

    if origin and destination and dep:
        section_num += 1
        rq = RailQuery(origin=origin, destination=destination, depart_date=dep, passengers=passengers)
        parts.append(f"\n---\n## Section {section_num}: Rail\n\n{build_rail_protocol(rq)}")

    if destination and dep and ret:
        section_num += 1
        cq = CarRentalQuery(
            pickup_location=destination,
            dropoff_location=destination,
            pickup_date=dep,
            dropoff_date=ret,
            driver_age=driver_age,
        )
        parts.append(f"\n---\n## Section {section_num}: Car Rental\n\n{build_car_protocol(cq)}")

    if destination and dep and ret:
        section_num += 1
        rmq = RoamingQuery(
            home_country=origin or nationality,
            destination=destination,
            travel_start=dep,
            travel_end=ret,
            data_gb=data_gb,
        )
        parts.append(f"\n---\n## Section {section_num}: Roaming / eSIM\n\n{build_roaming_protocol(rmq)}")

    if destination and dep and ret and trip_purpose:
        section_num += 1
        ebq = ReimburseQuery(
            trip_purpose=trip_purpose,
            origin_country=origin or nationality,
            destination=destination,
            trip_start=dep,
            trip_end=ret,
            employer_country=nationality or origin,
            estimated_budget=estimated_budget,
        )
        parts.append(f"\n---\n## Section {section_num}: Reimbursement\n\n{build_reimburse_protocol(ebq)}")

    if section_num == 0:
        return "**至少需要 destination + depart_date + return_date。当前收到的数据不足以生成任何调研协议。**"

    parts.insert(1, f"\n*{section_num} protocols generated. Execute ALL search queries in each section.*\n")
    return "".join(parts)


def main():
    mcp.run(transport="stdio")
