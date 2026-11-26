"""Tool-layer smoke test (no sandbox / no Java backend required).

Checks:
  1. MCP servers are reachable and tools can be loaded.
  2. Chart tools are merged into `generate_visualization`.
  3. Every tool name declared in subagent YAML can be resolved.
  4. /memories store key mapping is consistent with memory_update key format.

Run:
    cd src
    python test/smoke_tools.py
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Allow running as `python src/test/smoke_tools.py`
SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepagents.backends import StoreBackend  # noqa: E402
from langgraph.store.memory import InMemoryStore  # noqa: E402

from agent.config import DOWNLOAD_DIR, SKILLS_STORE_NAMESPACE, STORE  # noqa: E402
from agent.main_agent import precompute_agent_context  # noqa: E402
from agent.subagents.loader import resolve_subagent_tools  # noqa: E402
from agent.tools.assign_skill import create_assign_skill_tool  # noqa: E402
from agent.tools.download_sandbox_file import create_download_tool  # noqa: E402
from agent.tools.hitl_tools import request_order_info  # noqa: E402
from agent.tools.web_search import web_search  # noqa: E402

failures: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("  [PASS] " if cond else "  [FAIL] ") + msg)
    if not cond:
        failures.append(msg)


class FakeSandbox:
    """Only used for tool-factory construction; no method is invoked."""


async def main() -> None:
    print("=" * 60)
    print("STEP 1: precompute_agent_context (MCP + chart + YAML)")
    print("=" * 60)
    pre = await precompute_agent_context()

    print(f"\n  erp tools      : {len(pre.analyst_mcp_tools)} analyst + "
          f"{len(pre.order_mcp_tools)} order")
    print(f"  chart mcp tools: {len(pre.chart_mcp_tools)}")
    print(f"  extra mcp tools: {[t.name for t in pre.extra_mcp_tools]}")
    print(f"  yaml configs   : {[c['name'] for c in pre.raw_subagent_configs]}")

    print("\n" + "=" * 60)
    print("STEP 2: basic tool checks")
    print("=" * 60)
    check(len(pre.analyst_mcp_tools) > 0, "analyst MCP tools loaded")
    check(len(pre.order_mcp_tools) > 0, "order MCP tools loaded")
    check(len(pre.chart_mcp_tools) > 0, "chart MCP tools loaded")
    check(pre.generate_visualization is not None, "generate_visualization built")
    check(
        getattr(pre.generate_visualization, "name", None) == "generate_visualization",
        "generate_visualization has the expected name",
    )
    check(len(pre.raw_subagent_configs) == 2, "2 subagent YAML configs loaded")

    print("\n" + "=" * 60)
    print("STEP 3: tool pool + YAML resolution")
    print("=" * 60)
    fake = FakeSandbox()
    assign_skill = create_assign_skill_tool(fake, STORE, SKILLS_STORE_NAMESPACE)
    download_tool = create_download_tool(fake, DOWNLOAD_DIR)

    available_tools = (
        list(pre.analyst_mcp_tools)
        + list(pre.order_mcp_tools)
        + list(pre.extra_mcp_tools)
        + [pre.generate_visualization, web_search, request_order_info,
           assign_skill, download_tool]
    )
    available_names = {getattr(t, "name", None) for t in available_tools}
    print(f"  tool pool size : {len(available_tools)}")

    resolved = resolve_subagent_tools(pre.raw_subagent_configs, available_tools)
    for sub in resolved:
        print(f"  - {sub['name']}: {len(sub['tools'])} tools")

    # Verify every YAML-declared name matches at least one real tool
    for cfg in pre.raw_subagent_configs:
        missing = [p for p in cfg.get("tools", [])
                   if not any(p in n for n in available_names if n)]
        check(not missing, f"{cfg['name']} YAML tool names resolved "
                           f"(missing: {missing})")

    print("\n" + "=" * 60)
    print("STEP 4: /memories key mapping vs memory_update")
    print("=" * 60)
    store = InMemoryStore()
    mem_backend = StoreBackend(store=store, namespace=lambda rt: ("memories",))
    mem_backend.write("/42/preferences.md", "hello")
    item = store.get(("memories",), "/42/preferences.md")
    check(item is not None,
          "memory_update key /{user_id}/preferences.md lands in namespace ('memories',)")

    print("\n" + "=" * 60)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problem(s))")
        for f in failures:
            print(f"  - {f}")
        raise SystemExit(1)
    print("RESULT: PASS - tool layer is ready")


if __name__ == "__main__":
    asyncio.run(main())
