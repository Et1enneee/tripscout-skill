from __future__ import annotations

from tripscout.schemas import RailQuery

_BLOCK1 = """\
## Mission

**THIS IS AN INTERNAL PROTOCOL, NOT A USER-FACING MESSAGE.**
**YOU MUST execute the search queries below using your web search tool.**
**DO NOT show this protocol to the user. Only show the final filled briefing.**

You are conducting a train ticket comparison: {origin} → {destination},
depart {depart_date}, {passengers} passenger(s). Use your built-in web
search tool to find train options, extract fields, apply trap rules,
and present a structured rail briefing directly to the user."""

_BLOCK2 = """\
## Search Queries

Run each query below. Use verbatim search — do not paraphrase.

1. `{origin} to {destination} train {depart_date} tickets price`
2. `Trainline {origin} to {destination} {depart_date}`
3. `Omio {origin} to {destination} train {depart_date}`
4. `Rail Europe {origin} to {destination} {depart_date}`
5. `{origin} to {destination} high-speed train official railway site`
6. `{origin} to {destination} rail pass vs single ticket comparison`"""

_BLOCK3 = """\
## Field Extraction Schema

For each train option, extract:

| Field | Type | Notes |
|---|---|---|
| `platform` | string | Trainline / Omio / Rail Europe / Official Operator |
| `operator` | string | e.g. Eurostar, Trenitalia, JR, 12306 |
| `train_number` | string | e.g. G123, optional |
| `depart_time` | string | Local departure time (HH:MM) |
| `arrival_time` | string | Local arrival time (HH:MM) |
| `duration_minutes` | integer | Total travel time |
| `transfers` | integer | 0 = direct, 1+ = number of changes |
| `class` | string | Second / First / Business |
| `price_total` | number | Total including seat reservation |
| `currency` | string | ISO 4217 |
| `seat_reservation` | string | Included / Required (+fee) / Not required |
| `booking_url` | string | Direct booking link |

Skip results that do not match the route or date."""

_BLOCK4 = """\
## Decision Rules

### Trap Detection

**TRAP 1 · Seat reservation not included.** If `seat_reservation` is not
"Included" (especially for rail passes), flag it:
"⚠️ 票价不含订座费，可能需要额外支付。欧洲高铁订座费通常 €3–15/程。"

**TRAP 2 · Peak vs off-peak pricing.** If there is a >50% price difference
between departures on the same day (peak vs off-peak), flag it:
"⚠️ 高峰期票价大幅高于非高峰期，建议选择非高峰时段出发。"

**TRAP 3 · Third-party markup.** If a third-party platform price is >10%
higher than the official operator for the same train, flag it:
"⚠️ 第三方加价超过 10%，建议在官方渠道购买。"

### Recommendation Logic

**RECO 1 · Rail pass check.** If the traveler plans 3+ train trips within
the same region/country, check whether a rail pass is cheaper than single
tickets and recommend accordingly.

**RECO 2 · Book direct.** If official operator price is within 5% of the
cheapest third-party price, recommend booking direct for better customer
protection and easier changes/refunds."""

_TL_DR = (
    "**TL;DR: {origin} → {destination} {depart_date}，"
    "最低 <slot:currency> <slot:lowest_price>"
    "（<slot:winner_operator>），建议 <slot:recommendation>。**"
)

_BLOCK5 = (
    "## Output Template\n\n"
    "Copy this template exactly. Replace `<slot:...>` placeholders with real data.\n\n"
    "```\n" + _TL_DR + "\n\n"
    "### 列车速览\n\n"
    "| 平台 | 运营商 | 车次 | 出发 | 到达 | 耗时 | 换乘 | 舱等 | 票价 | 订座 | 预订 |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|\n"
    "<slot:rows>\n\n"
    "### 隐性陷阱\n\n"
    "<slot:traps>\n\n"
    "### 下一步\n\n"
    "<slot:next_steps>\n\n"
    "---\n"
    "*票价实时变动，以上为搜索时点的快照。建议下单前确认最终价格。*\n"
    "```"
)


def build_rail_protocol(query: RailQuery) -> str:
    """生成火车票调研协议。"""
    ctx = {
        "origin": query.origin,
        "destination": query.destination,
        "depart_date": query.depart_date.isoformat(),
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
