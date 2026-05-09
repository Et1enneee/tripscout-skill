from __future__ import annotations

from tripscout.schemas import VisaQuery

_BLOCK1 = """\
## Mission

**THIS IS AN INTERNAL PROTOCOL, NOT A USER-FACING MESSAGE.**
**YOU MUST execute the search queries below using your web search tool.**
**DO NOT show this protocol to the user. Only show the final filled briefing.**

You are researching visa requirements: {nationality} citizen traveling to
{destination}, {entry_date} to {exit_date}, purpose: {purpose}.
Use your built-in web search tool to find official visa information,
extract requirements, apply trap-detection rules, and present a structured
visa briefing directly to the user."""

_BLOCK2 = """\
## Search Queries

Run each query below. Use verbatim search — do not paraphrase.

1. `{nationality} citizens visa requirements for {destination} official government site`
2. `{destination} embassy visa application {nationality} passport`
3. `{destination} visa on arrival {nationality} citizens eligibility`
4. `{destination} e-visa online application {nationality}`
5. `IATA Timatic visa checker {nationality} to {destination}`
6. `{destination} entry requirements {nationality} {purpose} {entry_date}`"""

_BLOCK3 = """\
## Field Extraction Schema

For each source, extract:

| Field | Type | Notes |
|---|---|---|
| `source` | string | Official embassy / IATA / government portal / third-party |
| `visa_required` | boolean | True if a visa is needed |
| `visa_type` | string | e-visa / visa on arrival / embassy visa / visa-free / ETA |
| `processing_time` | string | e.g. "3–5 business days" |
| `cost` | string | Official fee in local currency |
| `passport_validity` | string | Minimum remaining months required (usually 6) |
| `documents` | string | Comma-separated list of required documents |
| `max_stay_days` | integer | Maximum allowed stay in days |
| `apply_url` | string | Official application link (.gov domain preferred) |
| `notes` | string | Any special conditions or exemptions |

Prefer .gov / embassy domains over third-party sites."""

_BLOCK4 = """\
## Decision Rules

### Trap Detection

**TRAP 1 · Fake or unofficial agencies.** If the source domain is NOT .gov,
an official embassy subdomain, or a known trusted source (IATA Timatic),
flag it: "⚠️ 非官方来源，费用和流程可能不准确，仅以官方信息为准。"

**TRAP 2 · Passport validity.** If passport validity requirement is not
explicitly stated as "≥ 6 months from entry date", flag it:
"⚠️ 多数国家要求护照有效期超过入境日 6 个月，请确认你的护照到期日。"

**TRAP 3 · Expedited processing scam.** If any source quotes a processing
fee more than 3× the official government fee, flag it:
"⚠️ 加急费超过官方标准 3 倍，疑似第三方加价，建议走官方渠道。"

### Recommendation Logic

**RECO 1 · Application method.** Prefer in this order:
e-visa (online, fast) > visa on arrival (convenient but queue) >
embassy application (slow but reliable). Recommend the best available option.

**RECO 2 · If visa-free.** Confirm the maximum allowed stay in days.
If the trip duration exceeds this, flag it immediately."""

_TL_DR = (
    "**TL;DR: {nationality} → {destination}（{purpose}），"
    "签证状态：<slot:visa_status>，建议 <slot:recommendation>。**"
)

_BLOCK5 = (
    "## Output Template\n\n"
    "Copy this template exactly. Replace `<slot:...>` placeholders with real data.\n\n"
    "```\n" + _TL_DR + "\n\n"
    "### 签证概览\n\n"
    "| 项目 | 详情 |\n"
    "|---|---|\n"
    "| 是否需要签证 | <slot:visa_required> |\n"
    "| 签证类型 | <slot:visa_type> |\n"
    "| 办理时间 | <slot:processing_time> |\n"
    "| 官方费用 | <slot:cost> |\n"
    "| 护照有效期要求 | <slot:passport_validity> |\n"
    "| 最长停留 | <slot:max_stay_days> 天 |\n\n"
    "### 所需材料清单\n\n"
    "<slot:documents>\n\n"
    "### 申请链接\n\n"
    "<slot:apply_url>\n\n"
    "### 隐性陷阱\n\n"
    "<slot:traps>\n\n"
    "### 下一步\n\n"
    "<slot:next_steps>\n\n"
    "---\n"
    "*签证政策可能随时变动，出发前请务必在官方渠道二次确认。*\n"
    "```"
)


def build_visa_protocol(query: VisaQuery) -> str:
    """生成签证调研协议。"""
    ctx = {
        "nationality": query.nationality,
        "destination": query.destination,
        "entry_date": query.entry_date.isoformat(),
        "exit_date": query.exit_date.isoformat(),
        "purpose": query.purpose,
    }
    blocks = [
        _BLOCK1.format(**ctx),
        _BLOCK2.format(**ctx),
        _BLOCK3.format(**ctx),
        _BLOCK4.format(**ctx),
        _BLOCK5.format(**ctx),
    ]
    return "\n\n".join(blocks)
