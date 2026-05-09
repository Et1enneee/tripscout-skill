from __future__ import annotations

from tripscout.schemas import CarRentalQuery

_BLOCK1 = """\
## Mission

**THIS IS AN INTERNAL PROTOCOL, NOT A USER-FACING MESSAGE.**
**YOU MUST execute the search queries below using your web search tool.**
**DO NOT show this protocol to the user. Only show the final filled briefing.**

You are conducting a car rental comparison: pickup at {pickup_location},
dropoff at {dropoff_location}, {pickup_date} to {dropoff_date},
driver age {driver_age}. Use your built-in web search tool to find
rental options, extract fields, apply trap-detection rules, and present
a structured car rental briefing directly to the user."""

_BLOCK2 = """\
## Search Queries

Run each query below. Use verbatim search — do not paraphrase.

1. `Rentalcars.com {pickup_location} {pickup_date} to {dropoff_date}`
2. `Kayak car rental {pickup_location} {pickup_date} {dropoff_date}`
3. `Expedia car rental {pickup_location} {pickup_date} to {dropoff_date}`
4. `AutoEurope {pickup_location} car rental {pickup_date}`
5. `{pickup_location} local car rental companies comparison`
6. `{pickup_location} car rental official site best rate {pickup_date}`"""

_BLOCK3 = """\
## Field Extraction Schema

For each rental option, extract:

| Field | Type | Notes |
|---|---|---|
| `platform` | string | Rentalcars / Kayak / Expedia / AutoEurope / Local / Official |
| `company` | string | e.g. Hertz, Avis, Enterprise, Sixt, Europcar |
| `car_type` | string | e.g. Economy, Compact, SUV, Luxury |
| `price_per_day` | number | Daily rate |
| `total_price` | number | Grand total for the rental period |
| `currency` | string | ISO 4217 |
| `insurance_cdw` | boolean | Collision Damage Waiver included? |
| `unlimited_mileage` | boolean | Unlimited km/miles included? |
| `cancellation` | string | Free cancellation / Partial / Non-refundable |
| `booking_url` | string | Direct booking link |

Skip results that do not match the location or dates."""

_BLOCK4 = """\
## Decision Rules

### Trap Detection

**TRAP 1 · CDW/LDW not included.** If `insurance_cdw == false`, flag it:
"⚠️ 不含碰撞损坏豁免（CDW），单独购买通常 USD 15–30/天。建议选含 CDW 的报价
或确认个人信用卡是否自带租车险。"

**TRAP 2 · Mileage limits.** If `unlimited_mileage == false` or not stated,
flag it: "⚠️ 可能有里程限制，超出部分通常按 USD 0.20–0.50/公里收取。"

**TRAP 3 · Young driver / cross-border fees.** If `driver_age < 25`, flag:
"⚠️ 年轻驾驶员附加费通常 USD 20–35/天。" If pickup and dropoff are in
different countries, flag: "⚠️ 跨境还车可能产生高额附加费（USD 200–500）。"

### Recommendation Logic

**RECO 1 · Best overall.** Recommend the cheapest option that includes CDW,
unlimited mileage, and free cancellation. Price-per-day is the primary metric.

**RECO 2 · Book direct.** If an official rental company website offers a
price within 8% of the cheapest aggregator, recommend booking direct for
better roadside support and easier dispute resolution."""

_TL_DR = (
    "**TL;DR: {pickup_location} {pickup_date}–{dropoff_date}，"
    "最低 <slot:currency> <slot:lowest_price>/天"
    "（<slot:winner_company>），建议 <slot:recommendation>。**"
)

_BLOCK5 = (
    "## Output Template\n\n"
    "Copy this template exactly. Replace `<slot:...>` placeholders with real data.\n\n"
    "```\n" + _TL_DR + "\n\n"
    "### 租车速览\n\n"
    "| 平台 | 公司 | 车型 | 日租价 | 总价 | CDW | 不限里程 | 退改 | 预订 |\n"
    "|---|---|---|---|---|---|---|---|---|\n"
    "<slot:rows>\n\n"
    "### 隐性陷阱\n\n"
    "<slot:traps>\n\n"
    "### 下一步\n\n"
    "<slot:next_steps>\n\n"
    "---\n"
    "*价格实时变动。建议取车前 24 小时再次确认。跨境行程请提前告知租车公司。*\n"
    "```"
)


def build_car_protocol(query: CarRentalQuery) -> str:
    """生成租车调研协议。"""
    ctx = {
        "pickup_location": query.pickup_location,
        "dropoff_location": query.dropoff_location,
        "pickup_date": query.pickup_date.isoformat(),
        "dropoff_date": query.dropoff_date.isoformat(),
        "driver_age": query.driver_age,
    }
    blocks = [
        _BLOCK1.format(**ctx),
        _BLOCK2.format(**ctx),
        _BLOCK3.format(**ctx),
        _BLOCK4.format(**ctx),
        _BLOCK5.format(**ctx),
    ]
    return "\n\n".join(blocks)
