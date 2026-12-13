"""第 0 周 Day 1：第一次裸调用。

目标：一次请求打出去，终端能看到四个数字 —— model / input_tokens / output_tokens / latency_ms。

运行：
    cd agent-lab
    uv run python minimal_agent.py

结构说明：一次 LLM 调用就是一次 HTTP POST，三件东西凑齐就能发
    1. URL      BASE_URL + /chat/completions
    2. 认证头    Authorization: Bearer <key>
    3. 请求体    JSON：model / messages / max_tokens / temperature
"""

from __future__ import annotations

import time
from pathlib import Path

import httpx
from dotenv import dotenv_values

LAB = Path(__file__).resolve().parent
ENV = dotenv_values(LAB / ".env")

BASE_URL = ENV["LLM_BASE_URL"].rstrip("/")
API_KEY = ENV["LLM_API_KEY"]
MODEL = ENV["LLM_MODEL"]


def call_llm(prompt: str, max_tokens: int = 100) -> dict:
    """发一次请求，返回解析后的 JSON（顺手塞进本次耗时）。"""
    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0,                    # 0 = 尽量确定；DeepSeek 需配合下一行才真正生效
        "thinking": {"type": "disabled"},
    }

    started = time.perf_counter()
    resp = httpx.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json=body,
        timeout=60,
    )
    latency_ms = (time.perf_counter() - started) * 1000

    # 关键：先判状态码。不判的话，401/429 的响应体里没有 usage，
    # 下一行去取 usage["prompt_tokens"] 会抛 KeyError，把真正的原因盖掉。
    resp.raise_for_status()

    data = resp.json()
    data["_latency_ms"] = latency_ms
    return data


def summarize(data: dict) -> dict:
    """从响应里挑出要看的四个数字，其余噪音丢掉。"""
    usage = data["usage"]
    return {
        "model": data["model"],
        "input_tokens": usage["prompt_tokens"],
        "output_tokens": usage["completion_tokens"],
        "latency_ms": round(data["_latency_ms"]),
    }


if __name__ == "__main__":
    print(f"运行中：{__file__}")   # 永远知道自己跑的是哪个文件，防止改了 A 跑了 B
    prompt = "用一句话说明什么是冒烟测试"
    data = call_llm(prompt)

    print("回答：", data["choices"][0]["message"]["content"])
    print("finish_reason：", data["choices"][0]["finish_reason"])
    print("四个数字：", summarize(data))
