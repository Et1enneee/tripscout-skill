from __future__ import annotations

from tripscout.schemas import RoamingQuery

_BLOCK1 = """\
## Mission

**THIS IS AN INTERNAL PROTOCOL, NOT A USER-FACING MESSAGE.**
**YOU MUST execute the search queries below using your web search tool.**
**DO NOT show this protocol to the user. Only show the final filled briefing.**

You are researching international roaming / eSIM / local SIM options:
{home_country} traveler going to {destination}, {travel_start} to {travel_end},
needs approximately {data_gb} GB data. Use your built-in web search tool
to compare options, extract fields, apply trap-detection rules, and present
a structured connectivity briefing directly to the user."""

_BLOCK2 = """\
## Search Queries

Run each query below. Use verbatim search — do not paraphrase.

1. `Airalo eSIM {destination} {data_gb}GB data plan price`
2. `Holafly {destination} unlimited data eSIM price`
3. `Nomad eSIM {destination} data plan {data_gb}GB`
4. `{destination} local prepaid SIM card tourist best deal`
5. `{home_country} carrier international roaming {destination} daily rate`
6. `{destination} pocket WiFi rental vs eSIM comparison`"""

_BLOCK3 = """\
## Field Extraction Schema

For each option, extract:

| Field | Type | Notes |
|---|---|---|
| `provider` | string | Airalo / Holafly / Nomad / Local Carrier / Home Carrier / Pocket WiFi |
| `plan_type` | string | eSIM / Physical SIM / Roaming add-on / Pocket WiFi |
| `data_amount` | string | e.g. "5 GB" or "Unlimited" |
| `validity_days` | integer | Number of days the plan is valid |
| `price_total` | number | Total cost |
| `currency` | string | ISO 4217 |
| `network` | string | Which local network it uses (e.g. SoftBank, Vodafone) |
| `speed_throttle` | string | Speed after cap, e.g. "128 kbps" or "None" |
| `phone_compatible` | string | eSIM requires unlocked phone; state compatibility |
| `coverage_notes` | string | Any known coverage gaps |
| `buy_url` | string | Purchase link |

Skip options that don't cover the full travel period."""

_BLOCK4 = """\
## Decision Rules

### Trap Detection

**TRAP 1 · Throttled speed after cap.** If the plan has a data cap and
speed drops below 1 Mbps after the cap, flag it:
"⚠️ 超出流量后降速至 <slot:speed>，基本无法使用地图和视频。"

**TRAP 2 · eSIM compatibility.** If the user's phone is carrier-locked
(common with US carrier plans), flag it:
"⚠️ eSIM 仅支持无锁手机。如果你的手机是运营商锁定的，请改用实体 SIM 或漫游。"

**TRAP 3 · Coverage gaps.** If the provider uses a network with known
rural or indoor coverage issues, flag it:
"⚠️ 该网络在偏远地区/室内可能信号较弱，建议检查覆盖地图。"

### Recommendation Logic

**RECO 1 · Short vs long trip.** If trip ≤ 5 days: home carrier roaming
day-pass is often most convenient. If > 5 days: eSIM is cheaper per day.
Recommend accordingly.

**RECO 2 · Heavy data user.** If data_gb > 5 GB, recommend an unlimited
plan over pay-per-GB. Holafly and some local carriers offer true unlimited."""

_TL_DR = (
    "**TL;DR: {home_country} → {destination} {travel_start}–{travel_end}，"
    "最佳方案：<slot:best_plan_type>（<slot:best_provider>），"
    "总价 <slot:currency> <slot:best_price>，建议 <slot:recommendation>。**"
)

_BLOCK5 = (
    "## Output Template\n\n"
    "Copy this template exactly. Replace `<slot:...>` placeholders with real data.\n\n"
    "```\n" + _TL_DR + "\n\n"
    "### 上网方案速览\n\n"
    "| 方案商 | 类型 | 流量 | 天数 | 价格 | 币种 | 网络 | 限速后 | 购买 |\n"
    "|---|---|---|---|---|---|---|---|---|\n"
    "<slot:rows>\n\n"
    "### 隐性陷阱\n\n"
    "<slot:traps>\n\n"
    "### 下一步\n\n"
    "<slot:next_steps>\n\n"
    "---\n"
    "*eSIM 通常出发前安装激活，到达目的地即用。实体 SIM 需在当地购买和实名认证。*\n"
    "```"
)


def build_roaming_protocol(query: RoamingQuery) -> str:
    """生成漫游/eSIM 调研协议。"""
    ctx = {
        "home_country": query.home_country,
        "destination": query.destination,
        "travel_start": query.travel_start.isoformat(),
        "travel_end": query.travel_end.isoformat(),
        "data_gb": query.data_gb,
    }
    blocks = [
        _BLOCK1.format(**ctx),
        _BLOCK2.format(**ctx),
        _BLOCK3.format(**ctx),
        _BLOCK4.format(**ctx),
        _BLOCK5.format(**ctx),
    ]
    return "\n\n".join(blocks)
