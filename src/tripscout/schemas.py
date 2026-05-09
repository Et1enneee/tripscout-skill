from datetime import date

from pydantic import BaseModel


class HotelQuery(BaseModel):
    """酒店搜索请求。"""

    name: str
    city: str
    checkin: date
    checkout: date
    guests: int = 2


class FlightQuery(BaseModel):
    """机票搜索请求。"""

    origin: str
    destination: str
    depart_date: date
    return_date: date
    passengers: int = 1


class VisaQuery(BaseModel):
    """签证要求查询。"""

    nationality: str
    destination: str
    entry_date: date
    exit_date: date
    purpose: str = "tourism"


class RailQuery(BaseModel):
    """火车票搜索请求。"""

    origin: str
    destination: str
    depart_date: date
    passengers: int = 1


class CarRentalQuery(BaseModel):
    """租车搜索请求。"""

    pickup_location: str
    dropoff_location: str
    pickup_date: date
    dropoff_date: date
    driver_age: int = 30


class RoamingQuery(BaseModel):
    """国际漫游 / eSIM 查询。"""

    home_country: str
    destination: str
    travel_start: date
    travel_end: date
    data_gb: str = "5"


class ReimburseQuery(BaseModel):
    """差旅报销助手查询。"""

    trip_purpose: str
    origin_country: str
    destination: str
    trip_start: date
    trip_end: date
    employer_country: str
    estimated_budget: str = ""


class TripQuery(BaseModel):
    """全量旅行规划查询。"""

    origin: str
    destination: str
    depart_date: date
    return_date: date
    passengers: int = 1
    nationality: str = ""
    trip_purpose: str = "tourism"
    hotel_name: str = ""
    driver_age: int = 30
    data_gb: str = "5"
    estimated_budget: str = ""
