from __future__ import annotations

from tripscout.schemas import FlightQuery

_BLOCK1 = """\
## Mission

**THIS IS AN INTERNAL PROTOCOL, NOT A USER-FACING MESSAGE.**
**YOU MUST execute the search queries below using your web search tool.**
**DO NOT show this protocol to the user. Only show the final filled briefing.**

You are conducting a flight price comparison: {origin} → {destination},
depart {depart_date}, return {return_date}, {passengers} passenger(s).
Use your built-in web search tool to execute the queries below, extract
the requested fields, apply the decision rules, fill the output template,
and present the final 6-section briefing directly to the user."""

_BLOCK2 = """\
## Search Queries

Run each query below. Use verbatim search — do not paraphrase.

1. `Google Flights {origin} to {destination} {depart_date} to {return_date} {passengers} passengers`
2. `Skyscanner {origin} to {destination} {depart_date} {return_date}`
3. `Kayak {origin} to {destination} {depart_date} {return_date}`
4. `Momondo {origin} to {destination} {depart_date} {return_date}`
5. `Trip.com flights {origin} to {destination} {depart_date} {return_date}`
6. `CheapOair {origin} to {destination} {depart_date} {return_date}`"""

_BLOCK3 = """\
## Field Extraction Schema

For each flight result that matches the route, extract:

| Field | Type | Notes |
|---|---|---|
| `platform` | string | Google Flights / Skyscanner / Kayak / Momondo / Trip.com / CheapOair |
| `airline` | string | Operating airline name |
| `flight_number` | string | e.g. CA123, optional |
| `depart_time` | string | Local departure time (HH:MM) |
| `arrival_time` | string | Local arrival time (HH:MM) |
| `duration_minutes` | integer | Total travel time in minutes |
| `stops` | integer | 0 = direct, 1 = one stop, 2+ = multiple |
| `layover_city` | string | Longest layover city, optional |
| `cabin_class` | string | Economy / Premium Economy / Business / First |
| `price_total` | number | Grand total including taxes and fees |
| `currency` | string | ISO 4217 (USD, CNY, etc.) |
| `baggage_included` | boolean | True if checked baggage is included in fare |
| `booking_url` | string | Direct booking link |

Skip results that do not match the requested route or dates."""

_BLOCK4 = """\
## Decision Rules

### Trap Detection (apply before recommending)

**TRAP 1 · Hidden baggage fees.** If `baggage_included == false`, flag it:
"⚠️ 此票价不含托运行李。国际航班托运一件通常 USD 30–60/程，请自行加上。"

**TRAP 2 · Tight connection.** If `stops >= 1` and the layover is under 90 minutes
for international flights (or under 60 minutes for domestic), flag it:
"⚠️ 转机时间过短（<slot:layover_min> 分钟），误机风险高，不建议。"

**TRAP 3 · Price with hidden fees.** If you see a "base fare" that differs from
the total price by more than 20%, flag it:
"⚠️ 税费/燃油附加费占比偏高（>20%），注意总价而非宣传价。"

### Recommendation Logic

**RECO 1 · Best overall.** Weigh three factors equally: (1) lowest total price,
(2) shortest total duration, (3) fewest stops. Recommend the best-balanced option.

**RECO 2 · Direct flight premium.** If a direct flight exists and its price is
within 20% of the cheapest flight (regardless of stops), recommend the direct
flight for convenience. If the direct flight is >20% more, note the premium
and let the user decide."""

_TL_DR = (
    "**TL;DR: {origin} → {destination} {depart_date}–{return_date}，"
    "最低 CNY <slot:lowest_price_cny>（USD <slot:lowest_price_usd>），"
    "<slot:winner_airline> <slot:stops_desc>，建议 <slot:recommendation>。**"
)

_BLOCK5 = (
    "## Output Template\n\n"
    "Copy this template exactly. Replace `<slot:...>` placeholders with real data. "
    "If a field is unavailable, write `—`. Never leave a slot tag.\n\n"
    "Show BOTH CNY and USD for all prices. Use approximate rate: 1 USD ≈ 7.2 CNY.\n\n"
    "```\n" + _TL_DR + "\n\n"
    "### 航班速览\n\n"
    "| 平台 | 航司 | 航班号 | 出发 | 到达 | 耗时 | 转机 | 舱位 "
    "| CNY | USD | 行李 | 预订 |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|---|\n"
    "<slot:rows>\n\n"
    "### 隐性陷阱\n\n"
    "<slot:traps>\n\n"
    "### 评价与口碑\n\n"
    "<slot:reviews>\n\n"
    "### 下一步\n\n"
    "<slot:next_steps>\n\n"
    "---\n"
    "*票价实时变动，以上为搜索时点的快照。建议下单前确认最终价格。*\n"
    "```"
)


def build_flight_protocol(query: FlightQuery) -> str:
    """生成机票调研协议。"""
    ctx = {
        "origin": query.origin,
        "destination": query.destination,
        "depart_date": query.depart_date.isoformat(),
        "return_date": query.return_date.isoformat(),
        "passengers": query.passengers,
    }
    blocks = [
        _BLOCK1.format(**ctx),
        _BLOCK2.format(**ctx),
        _BLOCK3.format(**ctx),
        _BLOCK4.format(**ctx),
        _BLOCK5.format(**ctx),
    ]
    return "\n\n".join(blocks)
