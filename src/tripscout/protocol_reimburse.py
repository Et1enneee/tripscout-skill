from __future__ import annotations

from tripscout.schemas import ReimburseQuery

_BLOCK1 = """\
## Mission

**THIS IS AN INTERNAL PROTOCOL, NOT A USER-FACING MESSAGE.**
**YOU MUST execute the search queries below using your web search tool.**
**DO NOT show this protocol to the user. Only show the final filled briefing.**

You are preparing a travel expense reimbursement guide for a business trip:
{destination}, {trip_start} to {trip_end}, purpose: {trip_purpose}.
Traveler from {origin_country}, employer in {employer_country},
estimated budget: {estimated_budget}. Use your built-in web search to
research per diem rates, tax rules, and reimbursement best practices,
then present a structured expense report guide directly to the user."""

_BLOCK2 = """\
## Search Queries

Run each query below. Use verbatim search — do not paraphrase.

1. `{employer_country} business travel expense reimbursement policy T&E`
2. `{destination} per diem rates {trip_start} official government`
3. `{origin_country} tax deduction travel expenses {trip_purpose}`
4. `business travel expense report template categories`
5. `{destination} VAT refund eligibility foreign business travelers`
6. `best digital receipt scanner app business travel 2026`"""

_BLOCK3 = """\
## Field Extraction Schema

Extract the following from search results:

| Field | Type | Notes |
|---|---|---|
| `per_diem_rate` | string | Daily allowance for meals/incidentals in {destination}, with currency |
| `lodging_rate` | string | Max reimbursable lodging per night, with currency |
| `receipt_required_over` | string | Threshold above which original receipts are mandatory |
| `vat_refund_eligible` | boolean | Can foreign business travelers reclaim VAT in {destination}? |
| `vat_process` | string | Brief description of the VAT refund process |
| `tax_deductible_categories` | string | Which expense categories are tax-deductible in {origin_country} |
| `mileage_rate` | string | Personal vehicle reimbursement rate per km/mile, if applicable |

If official data is unavailable, use commonly accepted business travel standards."""

_BLOCK4 = """\
## Decision Rules

### Trap Detection

**TRAP 1 · Missing receipt thresholds.** Many companies require original
receipts for expenses above a certain amount (often USD 25–75). Flag the
most common threshold and warn: "⚠️ 超过 <slot:threshold> 的开销通常需要
原始收据，出发前确认公司具体政策。"

**TRAP 2 · Per diem vs actual cost.** Some employers reimburse per diem
(fixed daily amount), others require actual receipts. Flag it:
"⚠️ 确认公司是 per diem 制还是实报实销制。Per diem 虽省事但可能不能覆盖
高消费城市的实际开销。"

**TRAP 3 · Unclaimed VAT.** If `vat_refund_eligible == true` but the
process is complex, flag it: "⚠️ {destination} 对商务旅客支持增值税退税，
但流程较复杂，建议提前准备材料。"

### Recommendation Logic

**RECO 1 · Digital receipt management.** Recommend using a digital receipt
app (e.g. Expensify, SAP Concur, Dext) and capturing every receipt on the
spot with a phone camera.

**RECO 2 · Pre-trip approval.** Before departure: (1) get written approval,
(2) confirm per diem vs actual policy, (3) confirm receipt threshold,
(4) download the company expense form template."""

_TL_DR = (
    "**TL;DR: {destination} {trip_start}–{trip_end}（{trip_purpose}），"
    "日均 per diem 约 <slot:per_diem>，建议 <slot:recommendation>。**"
)

_BLOCK5 = (
    "## Output Template\n\n"
    "Copy this template exactly. Replace `<slot:...>` placeholders with real data.\n\n"
    "```\n" + _TL_DR + "\n\n"
    "### 报销速览\n\n"
    "| 项目 | 标准 |\n"
    "|---|---|\n"
    "| Per diem（餐补/杂费） | <slot:per_diem_rate> |\n"
    "| 住宿标准 | <slot:lodging_rate> |\n"
    "| 收据最低金额 | <slot:receipt_threshold> |\n"
    "| VAT 退税 | <slot:vat_status> |\n\n"
    "### 可报销科目清单\n\n"
    "<slot:categories>\n\n"
    "### 出发前 checklist\n\n"
    "<slot:pre_trip_checklist>\n\n"
    "### 隐性陷阱\n\n"
    "<slot:traps>\n\n"
    "### 下一步\n\n"
    "<slot:next_steps>\n\n"
    "---\n"
    "*以上为通用差旅报销参考。最终以你所在公司的书面政策为准。*\n"
    "```"
)


def build_reimburse_protocol(query: ReimburseQuery) -> str:
    """生成差旅报销调研协议。"""
    ctx = {
        "trip_purpose": query.trip_purpose,
        "origin_country": query.origin_country,
        "destination": query.destination,
        "trip_start": query.trip_start.isoformat(),
        "trip_end": query.trip_end.isoformat(),
        "employer_country": query.employer_country,
        "estimated_budget": query.estimated_budget or "待定",
    }
    blocks = [
        _BLOCK1.format(**ctx),
        _BLOCK2.format(**ctx),
        _BLOCK3.format(**ctx),
        _BLOCK4.format(**ctx),
        _BLOCK5.format(**ctx),
    ]
    return "\n\n".join(blocks)
