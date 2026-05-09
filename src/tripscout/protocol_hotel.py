from __future__ import annotations

from tripscout.schemas import HotelQuery

_BLOCK1 = """\
## Mission

**THIS IS AN INTERNAL PROTOCOL, NOT A USER-FACING MESSAGE.**
**YOU MUST execute the search queries below using your web search tool.**
**DO NOT show this protocol to the user. Only show the final filled briefing.**

You are conducting a hotel price comparison for {name} in {city},
{checkin} to {checkout}, {guests} guests. Use your built-in web search
tool to execute the queries below, extract the requested fields, apply
the decision rules, fill the output template, and present the final
6-section briefing directly to the user."""

_BLOCK2 = """\
## Search Queries

Run each query below. Use verbatim search — do not paraphrase.

1. `Booking.com {name} {city} {checkin} to {checkout} {guests} adults`
2. `Agoda {name} {city} {checkin} to {checkout} {guests} adults`
3. `Trip.com {name} {city} {checkin} to {checkout} {guests} adults`
4. `Hotels.com {name} {city} {checkin} to {checkout} {guests} adults`
5. `Expedia {name} {city} {checkin} to {checkout} {guests} adults`
6. `{name} {city} official website booking {checkin}`"""

_BLOCK3 = """\
## Field Extraction Schema

For each search result that matches the target hotel, extract:

| Field | Type | Notes |
|---|---|---|
| `platform` | string | Booking.com / Agoda / Trip.com / Hotels.com / Expedia / Official |
| `nightly_price` | number | Per-night rate before taxes |
| `currency` | string | ISO 4217 (HKD, USD, CNY, etc.) |
| `total_with_taxes` | number | Grand total for the stay, optional |
| `cancellation_policy` | string | `free` / `partial` / `non-refundable` / `unknown` |
| `rating` | number | 0–10 scale, optional |
| `review_count` | integer | Optional |
| `booking_url` | string | Direct booking link |

Skip results that do not match the target hotel name."""

_BLOCK4 = """\
## Decision Rules

### Trap Detection (apply before recommending)

**TRAP 1 · Non-refundable premium.** If `cancellation_policy == "non-refundable"`
and the nightly_price is NOT at least 10% cheaper than the cheapest free-cancellation
option, flag it: "不可退款且价格无优势，不建议选择。"

**TRAP 2 · Foreign currency.** If `currency != "HKD"`, note the approximate HKD
equivalent (use current rate) and remind: "外币支付可能产生 1–3% 货币转换费。"

**TRAP 3 · High hidden taxes.** If `total_with_taxes` is available and
`total_with_taxes - nightly_price * nights > 15% * nightly_price * nights`,
flag: "税费/服务费占比偏高（>15%），注意总价。"

### Recommendation Logic

**RECO 1 · Best overall.** Recommend the option with the lowest `nightly_price`
among those with `cancellation_policy != "non-refundable"`. If all are
non-refundable, pick the cheapest and warn explicitly.

**RECO 2 · Official site check.** If the official website price exists and is
within 5% of the lowest OTA price, recommend booking direct for better
cancellation terms and loyalty points."""

_TL_DR = (
    "**TL;DR: {name} {checkin}–{checkout}，最低 HKD <slot:lowest_price>"
    "（<slot:winner_platform>），建议 <slot:recommendation>。**"
)

_BLOCK5 = (
    "## Output Template\n\n"
    "Copy this template exactly. Replace `<slot:...>` placeholders with real data. "
    "If a field is unavailable, write `—`. Never leave a slot tag.\n\n"
    "```\n" + _TL_DR + "\n\n"
    "### 数据速览\n\n"
    "| 平台 | 单晚价 | 总价（含税） | 退订 | 评分 | 预订 |\n"
    "|---|---|---|---|---|---|\n"
    "<slot:rows>\n\n"
    "### 隐性陷阱\n\n"
    "<slot:traps>\n\n"
    "### 评价聚合\n\n"
    "<slot:reviews>\n\n"
    "### 下一步\n\n"
    "<slot:next_steps>\n\n"
    "---\n"
    "*想要 PDF 离线版？告诉我「导出 PDF」即可。*\n"
    "```"
)


def build_hotel_protocol(query: HotelQuery) -> str:
    """生成酒店调研协议。"""
    ctx = {
        "name": query.name,
        "city": query.city,
        "checkin": query.checkin.isoformat(),
        "checkout": query.checkout.isoformat(),
        "guests": query.guests,
    }
    blocks = [
        _BLOCK1.format(**ctx),
        _BLOCK2.format(**ctx),
        _BLOCK3.format(**ctx),
        _BLOCK4.format(**ctx),
        _BLOCK5.format(**ctx),
    ]
    return "\n\n".join(blocks)
