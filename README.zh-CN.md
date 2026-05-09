# TripScout

> 7 个斥候，8 个工具，一站搞定——你的 AI 旅行指挥中心。

[English](README.md) · **零 API Key。适配任何具备内置搜索能力的 LLM host。**

将 TripScout 接入 Claude Desktop / Cursor / Codex / Trae / Copilot /
通义灵码 —— 你的 LLM 负责搜索，TripScout 提供调研蓝图。

---

## 斥候矩阵

| # | 斥候 | 工具 | 调研内容 |
|---|---|---|---|
| 1 | 酒店 | `research_hotel` | 六大平台比价、取消政策陷阱、评价聚合 |
| 2 | 机票 | `research_flight` | 六大平台搜票、行李/转机陷阱、CNY+USD 双币种 |
| 3 | 签证 | `research_visa` | 官方签证要求、电子签 vs 落地签 vs 使馆签 |
| 4 | 火车 | `research_rail` | 火车票比价、通票 vs 单程票 |
| 5 | 租车 | `research_car` | 租车比价、CDW/里程/年轻驾驶员陷阱 |
| 6 | 漫游 | `research_roaming` | eSIM / 本地卡 / 国际漫游 / 随身 WiFi 比价 |
| 7 | 报销 | `research_reimburse` | 差旅标准、VAT 退税、收据清单 |
| ★ | **全量** | `research_trip` | **一站式**：一次生成全部 7 个协议 |

---

## 快速开始

```bash
git clone https://github.com/Et1enneee/tripscout-skill
cd tripscout-skill
uv sync
uv run tripscout          # 全量工具
# 或单独使用任意斥候：
uv run tripscout-hotel
uv run tripscout-flight
uv run tripscout-visa
# ... tripscout-rail, tripscout-car, tripscout-roaming, tripscout-reimburse
```

不需要 token，不需要 `.env`，不需要 API key。

---

## 接入你的 AI 助手

TripScout 基于 **MCP 标准协议**。每个工具是独立的 MCP server——按需添加。

| 级别 | Host | MCP 支持 | Web Search |
|---|---|---|---|
| **T1** | Claude Desktop, Cursor (>=v0.45), Codex CLI, Trae, Zed | 原生 | 内置 |
| **T2** | Copilot Agent Mode, Cline, Continue.dev, Augment | 安装扩展 | 必须 |
| **T3** | 通义灵码, ChatGPT Desktop, Gemini Code Assist | 需桥接层 | 必须 |
| **T4** | 无 web search 的 IDE | — | 不推荐 |

### Claude Desktop 配置（全部 8 个工具）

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

按需添加 `tripscout-visa`、`tripscout-rail`、`tripscout-car`、
`tripscout-roaming`、`tripscout-reimburse`。或只用 `tripscout` 全量工具。

---

## 工作原理

```
用户: "帮我规划：北京→东京 7/1-7/5"
  │
  ▼
Host LLM 调用 research_trip(...)
  │
  ▼
TripScout 生成 7 份结构化调研协议
  ├── 机票协议（6 条搜索 query）
  ├── 酒店协议（6 条搜索 query）
  ├── 签证协议（6 条搜索 query）
  ├── 火车协议（6 条搜索 query）
  ├── 租车协议（6 条搜索 query）
  ├── 漫游协议（6 条搜索 query）
  └── 报销协议（6 条搜索 query）
  │
  ▼
Host LLM 执行全部 42 条搜索
  │  逐一提取字段、应用陷阱规则、填入模板
  ▼
完整行程简报 → 用户在一屏内读完所有信息
```

**服务端零 IO。零 API Key。Host LLM 就是搜索引擎。**

---

## 项目结构

```
tripscout-skill/
├── pyproject.toml
├── src/tripscout/
│   ├── schemas.py           # 8 个 Query 模型 (pydantic)
│   ├── protocol_hotel.py    # 5 Block，6 条 query，3 陷阱，2 推荐
│   ├── protocol_flight.py   # CNY+USD 双币种
│   ├── protocol_visa.py     # .gov 优先，e-visa > VOA > embassy
│   ├── protocol_rail.py     # Trainline/Omio/Rail Europe/官方
│   ├── protocol_car.py      # CDW/里程/年轻驾驶员陷阱
│   ├── protocol_roaming.py  # eSIM/本地卡/漫游/随身 WiFi
│   ├── protocol_reimburse.py # per diem/VAT/收据清单
│   ├── server_hotel.py      # MCP tool: research_hotel
│   ├── server_flight.py     # MCP tool: research_flight
│   ├── server_visa.py       # MCP tool: research_visa
│   ├── server_rail.py       # MCP tool: research_rail
│   ├── server_car.py        # MCP tool: research_car
│   ├── server_roaming.py    # MCP tool: research_roaming
│   ├── server_reimburse.py  # MCP tool: research_reimburse
│   └── server_trip.py       # MCP tool: research_trip（全量）
├── tests/
│   └── test_smoke.py         # 11 个测试覆盖全部 7 个协议
├── README.md / README.zh-CN.md
└── LICENSE
```

**仅两个依赖：`mcp`、`pydantic`。**

---

## 路线图

- [x] **v1.0** · 7 个斥候、8 个工具、全量 `research_trip`
- [ ] **v1.5** · 可选数据源适配层（供无 web search 的 host）
- [ ] **v2.0** · 协议多语言输出（英文 / 中文 / 日文）
- [ ] **v2.5** · 价格快照缓存（Upstash Redis）
- [ ] **v3.0** · TripScout Dine & Tour 斥候

---

## 参与贡献

MIT 协议。欢迎提 Issue 和 PR。
提交前请运行 `uv run ruff check . && uv run pytest`。

---

## 许可证

MIT
