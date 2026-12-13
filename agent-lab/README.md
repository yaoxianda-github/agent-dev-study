# agent-lab

20 周计划的代码实验台。目录约定从第 0 周建立，后面 20 周不再改。

```
agent-lab/
├── minimal_agent.py      # 第 0 周产物：调用 → trace → 断言 的最小闭环
├── tools/                # 工具实现 + Pydantic Schema（第 1 周起）
├── agent/                # LangGraph 编排（第 6 周起）
├── evals/                # 数据集 + runner + 指标（第 14 周起）
├── tracing/              # Langfuse / OTel 配置（第 13 周起）
├── api/                  # FastAPI + SSE（第 10 周起）
├── web/                  # 前端（第 12 周起）
├── tests/                # 全程
├── notes/                # 每天的结论、对比、复盘题答案
├── scripts/              # preflight.py 等一次性工具
└── blockers.md           # 卡住 15 分钟就写三行
```

## 开始之前

```bash
cd agent-lab
uv sync --extra dev        # 装依赖（含 pytest）
cp .env.example .env       # 填 LLM_API_KEY / LLM_BASE_URL / LLM_MODEL
uv run python scripts/preflight.py --live   # 一条命令验证环境真能用
```

`preflight.py --live` 会真发一次 `max_tokens=1` 的请求，跑通说明 Key、网络、模型名三项都对——比第 0 周 Day 1 撞墙强。

**一个坑先说清楚**：DeepSeek 的 `deepseek-flash` / `deepseek-v4-pro` 默认开启思考模式，此时 `temperature` 被固定为 1、传入不报错也不生效。所以 `.env` 里有 `LLM_THINKING=disabled`，第 0–5 周保持关闭；想用 0 温度做确定性测试，这个字段必须有。其他厂商无此字段，留空即可。

## 日常命令

```bash
uv run pytest                       # 全量测试
uv run python scripts/preflight.py  # 只查本地配置，不花钱
uv run ruff check .                 # 需要时再装 ruff
```

## 依赖策略

全部依赖写进 `pyproject.toml` 并锁在 `uv.lock`，按周用 extra 渐进安装，不边学边 `pip install`：

| extra | 何时用 | 内容 |
|---|---|---|
| `dev` | 第 0 周起 | pytest、pytest-asyncio、pytest-json-report |
| `data` | 第 2 周 | aiosqlite（真工具） |
| `graph` | 第 6 周 | langgraph、sqlite checkpointer |
| `serve` | 第 10 周 | fastapi、uvicorn |
| `observe` | 第 13 周 | langfuse |

需要同时装多个：`uv sync --extra dev --extra graph`。

## 三个贯穿全场的文件

- `traces/*.jsonl`：每次运行的记录，不进 Git（`.gitignore` 已排除）
- `evals/dataset.jsonl`：评测集，第 14 周起是真相源
- `blockers.md`：卡点台账

第 20 周能否"从零复现"，取决于这三样有没有一直维护。
