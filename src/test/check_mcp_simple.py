"""
最简单的 MCP 自检脚本（只测一个工具，方便看懂）。

它做三件事：
  1. 打印当前 Java 后端地址（确认指向本机还是虚拟机的 nginx）
  2. 列出 MCP 服务器上注册的所有工具（确认工具注册成功）
  3. 调用 supplier_query 查询一次（确认能连到 Java 并拿到数据）

运行方式（在 src 目录下执行）：
  python -m test.check_mcp_simple
"""

import asyncio

from fastmcp import Client

from mcp_server.server_config import JAVA_API_BASE_URL
from mcp_server.server_main import mcp


async def main():
    # ---------- 第 1 步：确认 Java 后端地址 ----------
    print("=" * 60)
    print("Java 后端地址:", JAVA_API_BASE_URL)
    if "localhost" in JAVA_API_BASE_URL or "127.0.0.1" in JAVA_API_BASE_URL:
        print("提示: 当前指向本机。如果 Java 在虚拟机上，需要修改")
        print("      src/mcp_server/server_config.py 第 4 行")
    print("=" * 60)

    # ---------- 第 2 步：连接 MCP 服务器并列出工具 ----------
    # Client(mcp) 是"内存模式"：不走网络，不需要另开 MCP 服务器
    async with Client(mcp) as client:
        tools = await client.list_tools()
        print("已注册工具:", [t.name for t in tools])
        print("=" * 60)

        # ---------- 第 3 步：调用 supplier_query ----------
        # 注意参数形状：{"params": {"name": ...}}
        # params 是函数形参名，name 是 SupplierQueryInput 的字段名
        result = await client.call_tool(
            "supplier_q uery",
            {"params": {"name": "博世"}},
        )

        print("调用结果:", result)

        # 新版 FastMCP 的返回对象带 .data（结构化数据），没有就跳过
        data = getattr(result, "data", None)
        if data is not None:
            print("结构化数据:", data)
        print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
