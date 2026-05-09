# TripScout

> 7 scouts, 8 tools, one trip — your AI travel command center.
>
> 7 个斥候，8 个工具，一站搞定——你的 AI 旅行指挥中心。

[中文版](README.zh-CN.md) · **Zero API keys. Works with any LLM host that has web search.**

Drop TripScout into Claude Desktop / Cursor / Codex / Trae / Copilot /
Tongyi Lingma — your LLM does the searching, TripScout provides the recipes.

---

## Scouts / 斥候矩阵

| # | Scout | Tool | What It Researches |
|---|---|---|---|
| 1 | Hotel | `research_hotel` | 6-platform price comparison, cancellation traps, reviews |
| 2 | Flight | `research_flight` | 6-platform flight search, baggage traps, dual CNY+USD |
| 3 | Visa | `research_visa` | Official visa requirements, e-visa vs VOA vs embassy |
| 4 | Rail | `research_rail` | Train ticket comparison, rail pass vs single ticket |
| 5 | Car | `research_car` | Rental car comparison, CDW & mileage traps |
| 6 | Roaming | `research_roaming` | eSIM / local SIM / roaming plan comparison |
| 7 | Reimburse | `research_reimburse` | Per diem rates, VAT refund, receipt checklist |
| ★ | **Trip** | `research_trip` | **All-in-one**: generates all 7 protocols at once |

---

## Quick Start

```bash
git clone https://github.com/Et1enneee/tripscout-skill
cd tripscout-skill
uv sync
uv run tripscout          # all-in-one
# or pick any individual scout:
uv run tripscout-hotel
uv run tripscout-flight
uv run tripscout-visa
# ... tripscout-rail, tripscout-car, tripscout-roaming, tripscout-reimburse
```

No token. No `.env`. No API key.

---

## Connect Your LLM Agent

TripScout speaks the **MCP standard protocol**. Each tool is a separate MCP server —
add the ones you need.

| Tier | Host | MCP Support | Web Search |
|---|---|---|---|
| **T1** | Claude Desktop, Cursor (>=v0.45), Codex CLI, Trae, Zed | Native | Built-in |
| **T2** | Copilot Agent Mode, Cline, Continue.dev, Augment | One extension | Required |
| **T3** | Tongyi Lingma, ChatGPT Desktop, Gemini Code Assist | Bridge needed | Required |
| **T4** | IDEs without web search | — | Not recommended |

### Claude Desktop config (all 8 tools)

```json
{
  "mcpServers": {
    "tripscout": {
      "command": "uv",
      "args": ["run", "tripscout"],
      "cwd": "/absolute/path/to/tripscout-skill"
    },
    "tripscout-hotel": {
      "command": "uv",
      "args": ["run", "tripscout-hotel"],
      "cwd": "/absolute/path/to/tripscout-skill"
    },
    "tripscout-flight": {
      "command": "uv",
      "args": ["run", "tripscout-flight"],
      "cwd": "/absolute/path/to/tripscout-skill"
    }
  }
}
```

Add `tripscout-visa`, `tripscout-rail`, `tripscout-car`, `tripscout-roaming`,
`tripscout-reimburse` as needed. Or just use `tripscout` for the all-in-one.

---

## How It Works

```
User: "Plan my trip: Beijing -> Tokyo Jul 1-5"
  |
  v
Host LLM calls research_trip(...)
  |
  v
TripScout generates 7 structured research protocols
  |-- Flight protocol (6 search queries)
  |-- Hotel protocol (6 search queries)
  |-- Visa protocol (6 search queries)
  |-- Rail protocol (6 search queries)
  |-- Car rental protocol (6 search queries)
  |-- Roaming/eSIM protocol (6 search queries)
  +-- Reimbursement protocol (6 search queries)
  |
  v
Host LLM executes ALL 42 search queries
  |  extracts fields per each schema
  |  applies trap rules per each protocol
  |  fills each template
  v
Complete trip briefing -> User reads everything in one chat
```

**Zero server-side IO. Zero API keys. The host LLM is the search engine.**

---

## Architecture

```
tripscout-skill/
|-- pyproject.toml
|-- src/tripscout/
|   |-- schemas.py           # 8 Query models (pydantic)
|   |-- protocol_hotel.py    # 5 blocks, 6 search queries, 3 traps, 2 recos
|   |-- protocol_flight.py   # dual currency CNY+USD
|   |-- protocol_visa.py     # .gov-first, e-visa > VOA > embassy
|   |-- protocol_rail.py     # Trainline/Omio/Rail Europe/official operator
|   |-- protocol_car.py      # CDW/mileage/young driver traps
|   |-- protocol_roaming.py  # eSIM/local SIM/roaming/pocket WiFi
|   |-- protocol_reimburse.py # per diem/VAT/receipt checklist
|   |-- server_hotel.py      # MCP tool: research_hotel
|   |-- server_flight.py     # MCP tool: research_flight
|   |-- server_visa.py       # MCP tool: research_visa
|   |-- server_rail.py       # MCP tool: research_rail
|   |-- server_car.py        # MCP tool: research_car
|   |-- server_roaming.py    # MCP tool: research_roaming
|   |-- server_reimburse.py  # MCP tool: research_reimburse
|   +-- server_trip.py       # MCP tool: research_trip (all-in-one)
|-- tests/
|   +-- test_smoke.py         # 11 tests covering all 7 protocols
|-- README.md / README.zh-CN.md
+-- LICENSE
```

**Two dependencies: `mcp`, `pydantic`.**

---

## Roadmap

- [x] **v1.0** · 7 scouts, 8 tools, all-in-one `research_trip`
- [ ] **v1.5** · Optional data-source adapter layer (for hosts without web search)
- [ ] **v2.0** · Multi-language protocol output (English / Chinese / Japanese)
- [ ] **v2.5** · Cached price snapshots (Upstash Redis)
- [ ] **v3.0** · TripScout Dine & Tour scouts

---

## Contributing

MIT licensed. Issues and PRs welcome.
Run `uv run ruff check . && uv run pytest` before submitting.

---

## License

MIT
