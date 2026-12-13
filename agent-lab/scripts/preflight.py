#!/usr/bin/env python3
"""环境自检：一条命令回答"这台机器现在能不能开工"。

用法：
    uv run python scripts/preflight.py          # 只查本地条件，不联网、不花钱
    uv run python scripts/preflight.py --live   # 额外发一次最小请求，验证 Key 和网络（约 1 个 token）
"""

import os
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
results: list[tuple[bool, str, str]] = []


def record(ok: bool, name: str, detail: str = "") -> None:
    results.append((ok, name, detail))


def check_python() -> None:
    v = sys.version_info
    record(v >= (3, 11), "Python 版本", f"{v.major}.{v.minor}.{v.micro}")
    if v >= (3, 13):
        record(False, "Python 偏新", "langgraph 生态对 3.13 支持不稳，建议 3.11 / 3.12")


def check_packages() -> None:
    for mod, label in (("pydantic", "pydantic"), ("httpx", "httpx"), ("dotenv", "python-dotenv")):
        try:
            m = __import__(mod)
            ver = getattr(m, "VERSION", None) or getattr(m, "__version__", None)
            if not ver:
                from importlib.metadata import version as dist_version

                ver = dist_version({"dotenv": "python-dotenv"}.get(mod, mod))
            if mod == "pydantic" and not ver.startswith("2"):
                record(False, label, f"{ver} —— 必须是 v2，v1 教程会写出要返工的代码")
            else:
                record(True, label, ver)
        except ImportError:
            record(False, label, "未安装，先跑 uv sync")


def check_env_file() -> dict[str, str]:
    env_path = LAB / ".env"
    if not env_path.exists():
        record(False, ".env", "不存在，执行 cp .env.example .env 后填入 Key")
        return {}
    record(True, ".env", "已存在")
    try:
        from dotenv import dotenv_values

        return {k: (v or "") for k, v in dotenv_values(env_path).items()}
    except ImportError:
        return {}


def check_keys(env: dict[str, str]) -> None:
    if not env:
        return
    missing = [k for k in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL") if not env.get(k)]
    record(not missing, "LLM 配置", "缺 " + ", ".join(missing) if missing else "三项齐全")
    if env.get("LLM_API_KEY") and len(env["LLM_API_KEY"]) < 20:
        record(False, "LLM_API_KEY", "长度可疑，像是占位符没换")


def live_call(env: dict[str, str]) -> None:
    if not env.get("LLM_API_KEY"):
        record(False, "联网自检", "跳过：没有 Key")
        return
    import httpx

    url = env.get("LLM_BASE_URL", "").rstrip("/") + "/chat/completions"
    payload = {
        "model": env.get("LLM_MODEL"),
        "messages": [{"role": "user", "content": "ping"}],
        "max_tokens": 1,
        "temperature": 0,
    }
    # DeepSeek 等厂商默认开思考，会把 temperature 固定为 1 且不报错，必须显式关掉
    thinking = (env.get("LLM_THINKING") or "").strip().lower()
    if thinking in ("disabled", "enabled"):
        payload["thinking"] = {"type": thinking}

    started = time.perf_counter()
    try:
        r = httpx.post(
            url,
            json=payload,
            headers={"Authorization": f"Bearer {env['LLM_API_KEY']}"},
            timeout=30,
        )
        latency = (time.perf_counter() - started) * 1000
        if r.status_code != 200:
            record(False, "联网自检", f"HTTP {r.status_code}: {r.text[:200]}")
            return
        usage = r.json().get("usage", {})
        record(
            True,
            "联网自检",
            f"{latency:.0f}ms, in={usage.get('prompt_tokens')}, out={usage.get('completion_tokens')}",
        )
        reasoning = usage.get("completion_tokens_details", {}).get("reasoning_tokens") or 0
        if thinking == "disabled":
            record(reasoning == 0, "思考模式", "已关闭" if reasoning == 0 else f"仍有 {reasoning} 个思考 token")
        elif thinking == "enabled":
            record(True, "思考模式", f"已开启，注意 temperature=0 不生效（本次 {reasoning} 个思考 token）")
        else:
            record(
                reasoning == 0,
                "思考模式",
                f"未配置 LLM_THINKING，厂商默认可能开着（本次 {reasoning} 个思考 token）"
                + ("，temperature=0 会被忽略" if reasoning else ""),
            )
    except Exception as exc:  # noqa: BLE001 - 自检要吞掉一切，只报结论
        record(False, "联网自检", f"{type(exc).__name__}: {exc}")


def main() -> int:
    live = "--live" in sys.argv
    check_python()
    check_packages()
    env = check_env_file()
    check_keys(env)
    if live:
        live_call(env)

    width = max(len(n) for _, n, _ in results) + 2
    for ok, name, detail in results:
        print(f"{'OK  ' if ok else 'FAIL'} {name.ljust(width)} {detail}")

    failed = [r for r in results if not r[0]]
    print()
    if failed:
        print(f"{len(failed)} 项待处理。下一步：")
        if any(n in {"uv"} or "pydantic" in n or "httpx" in n for _, n, _ in failed):
            print("  uv sync --extra dev")
        if any(n == ".env" for _, n, _ in failed):
            print("  cp .env.example .env   # 然后填 LLM_API_KEY")
        return 1
    print("环境就绪。第 0 周 Day 1 可以开始了：写 minimal_agent.py 的第一版裸调用。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
