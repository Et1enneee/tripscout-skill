from __future__ import annotations

from datetime import date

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

_hotel = HotelQuery(
    name="Peninsula", city="Hong Kong", checkin=date(2026, 6, 1), checkout=date(2026, 6, 3), guests=2
)
_flight = FlightQuery(
    origin="Beijing",
    destination="Tokyo",
    depart_date=date(2026, 7, 1),
    return_date=date(2026, 7, 5),
    passengers=1,
)
_visa = VisaQuery(
    nationality="China",
    destination="Japan",
    entry_date=date(2026, 7, 1),
    exit_date=date(2026, 7, 5),
    purpose="tourism",
)
_rail = RailQuery(origin="Paris", destination="London", depart_date=date(2026, 8, 1), passengers=1)
_car = CarRentalQuery(
    pickup_location="LAX",
    dropoff_location="LAX",
    pickup_date=date(2026, 9, 1),
    dropoff_date=date(2026, 9, 5),
    driver_age=30,
)
_roaming = RoamingQuery(
    home_country="China",
    destination="Japan",
    travel_start=date(2026, 7, 1),
    travel_end=date(2026, 7, 5),
    data_gb="5",
)
_reimburse = ReimburseQuery(
    trip_purpose="Conference",
    origin_country="China",
    destination="Singapore",
    trip_start=date(2026, 10, 1),
    trip_end=date(2026, 10, 5),
    employer_country="China",
    estimated_budget="20000",
)


def _check_basics(md, tags):
    for t in tags:
        assert t in md, f"Missing: {t}"
    assert len(md) > 500


HOTEL_TAGS = [
    "Booking.com",
    "Agoda",
    "Trip.com",
    "Hotels.com",
    "Expedia",
    "TRAP 1",
    "TRAP 3",
    "RECO 1",
    "RECO 2",
    "数据速览",
    "隐性陷阱",
    "TL;DR",
]
FLIGHT_TAGS = [
    "Google Flights",
    "Skyscanner",
    "Kayak",
    "Momondo",
    "Trip.com",
    "CheapOair",
    "TRAP 1",
    "TRAP 2",
    "TRAP 3",
    "航班速览",
    "CNY",
    "USD",
]
VISA_TAGS = [
    "embassy",
    "e-visa",
    "Timatic",
    "TRAP 1",
    "TRAP 2",
    "TRAP 3",
    "RECO 1",
    "RECO 2",
    "签证概览",
    "材料清单",
]
RAIL_TAGS = [
    "Trainline",
    "Omio",
    "Rail Europe",
    "seat reservation",
    "TRAP 1",
    "TRAP 2",
    "TRAP 3",
    "RECO 1",
    "RECO 2",
    "列车速览",
]
CAR_TAGS = [
    "Rentalcars.com",
    "Kayak",
    "Expedia",
    "AutoEurope",
    "CDW",
    "TRAP 1",
    "TRAP 2",
    "TRAP 3",
    "RECO 1",
    "RECO 2",
    "租车速览",
]
ROAM_TAGS = [
    "Airalo",
    "Holafly",
    "Nomad",
    "eSIM",
    "TRAP 1",
    "TRAP 2",
    "TRAP 3",
    "RECO 1",
    "RECO 2",
    "上网方案速览",
]
REIM_TAGS = ["per diem", "VAT", "TRAP 1", "TRAP 2", "TRAP 3", "RECO 1", "RECO 2", "报销速览", "checklist"]


def test_hotel_protocol():
    _check_basics(build_hotel_protocol(_hotel), HOTEL_TAGS)


def test_flight_protocol():
    _check_basics(build_flight_protocol(_flight), FLIGHT_TAGS)


def test_visa_protocol():
    _check_basics(build_visa_protocol(_visa), VISA_TAGS)


def test_rail_protocol():
    _check_basics(build_rail_protocol(_rail), RAIL_TAGS)


def test_car_protocol():
    _check_basics(build_car_protocol(_car), CAR_TAGS)


def test_roaming_protocol():
    _check_basics(build_roaming_protocol(_roaming), ROAM_TAGS)


def test_reimburse_protocol():
    _check_basics(build_reimburse_protocol(_reimburse), REIM_TAGS)


def test_mission_preamble():
    pairs = [
        (build_hotel_protocol, _hotel),
        (build_flight_protocol, _flight),
        (build_visa_protocol, _visa),
        (build_rail_protocol, _rail),
        (build_car_protocol, _car),
        (build_roaming_protocol, _roaming),
        (build_reimburse_protocol, _reimburse),
    ]
    for build, query in pairs:
        md = build(query)
        assert "INTERNAL PROTOCOL" in md
        assert "NOT A USER-FACING MESSAGE" in md


def test_no_external_io():
    import glob
    import os

    src_dir = os.path.dirname(os.path.dirname(__file__)) + "/src/tripscout/"
    for f in glob.glob(src_dir + "*.py"):
        with open(f) as fh:
            src = fh.read()
        for banned in ["httpx", "aiohttp", "urllib.request", "requests."]:
            assert banned not in src, f"{f} imports {banned}"


def test_trip_all_in_one():
    from tripscout.server_trip import research_trip

    md = research_trip(
        origin="Beijing",
        destination="Tokyo",
        depart_date="2026-07-01",
        return_date="2026-07-05",
        passengers=1,
        nationality="China",
        trip_purpose="tourism",
        hotel_name="The Peninsula",
        driver_age=30,
        data_gb="5",
    )
    assert len(md) > 5000
    for tag in ["Flight", "Hotel", "Visa", "Rail", "Car Rental", "Roaming", "Reimbursement"]:
        assert tag in md, f"Missing section: {tag}"


def test_trip_empty_input():
    from tripscout.server_trip import research_trip

    md = research_trip()
    assert "至少需要" in md
