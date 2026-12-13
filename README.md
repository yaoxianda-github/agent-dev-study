# agent-dev-study

Agent 全栈开发学习仓库。面向测试背景工程师，每天 30 分钟、每周 5 天，20 周从裸 LLM 调用走到可部署的 Agent 服务。

核心原则：**每天产出一个可运行、可验证的小东西**，验收标准是"能回答一个具体问题"，而不是"接口返回 200"。

## 内容

- [`Agent全栈学习计划-修订版-20周.md`](./Agent全栈学习计划-修订版-20周.md) — 完整学习计划：周次目标、每日任务、预估时长与验收标准

## 计划结构

| 阶段 | 周次 | 主题 |
|---|---|---|
| 0 | 第 0 周 | 可观测的最小闭环（裸调用 → trace → 断言） |
| 1 | 第 1–5 周 | Python 工程化：类型、工具 Schema、可测试性 |
| 2 | 第 6–9 周 | LangGraph 编排与状态管理 |
| 3 | 第 10–12 周 | 服务化：FastAPI + SSE、断线重连、前端与部署 |
| 4 | 第 13–16 周 | 评测、可观测与上下文工程 |
| 5 | 第 17–20 周 | 成本工程、CI、从零复现 |

## 快速开始

```bash
cd agent-lab
uv sync --extra dev            # 依赖已锁在 uv.lock
cp .env.example .env           # 填 LLM_API_KEY / LLM_BASE_URL / LLM_MODEL
uv run python scripts/preflight.py --live   # 验证 Key、网络、模型名三项都对
```

## 目录约定

计划中的代码会按下列结构生长：

```
agent-lab/
├── minimal_agent.py      # 第 0 周产物
├── tools/                # 工具 + Schema
├── agent/                # LangGraph 编排
├── evals/                # 数据集 + runner + 指标
├── tracing/              # Langfuse / OTel 配置
├── api/                  # FastAPI + SSE
├── web/                  # 前端
├── tests/
└── blockers.md
```

## 三个贯穿全场的文件

`traces/`（每次运行的 jsonl）、`evals/dataset.jsonl`（评测集）、`blockers.md`——第 20 周能否"从零复现"，取决于它们有没有一直维护。
