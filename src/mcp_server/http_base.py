from contextlib import asynccontextmanager
import httpx
from fastmcp import FastMCP

from mcp_server.server_config import JAVA_API_BASE_URL


# 关键点：lifespan 返回的字典会通过 ctx.request_context.lifespan_context 传递给每个工具函数，
# 避免了全局变量或手动关闭的麻烦。

@asynccontextmanager
async def mcp_lifespan(server: FastMCP):
    """
    FastMCP 生命周期管理：初始化 / 关闭 HTTP 客户端

    Args:
        server: FastMCP 实例（由框架自动传入）
    """
    #这个客户端内部维护一个可复用的 TCP 连接池。接口本身没有被"放进池子"，放进去的是"已经和 Java 服务器建立好的连接"。
    # 启动时创建 HTTP 客户端（连接池）
    http_client = httpx.AsyncClient(
        base_url=JAVA_API_BASE_URL,
        timeout=30.0,
        limits=httpx.Limits(max_keepalive_connections=20, max_connections=100)
    )
    # http_client.put()
    # 将 http_client 存入 lifespan_context，供工具函数通过 ctx 获取
    yield {"http_client": http_client}         #这行代码做了两件事：① 把它右边那个已经创建好的 http_client 对象装进一个字典；
                                               #② 用 yield 把字典“交出去”，然后让这个函数暂停在这里，不再往下执行。

    # 关闭时清理资源
    await http_client.aclose()


"""
放进去的人（yield 的字典）在 http_base.py:27
递给的人（lifespan= 参数）在 server_main.py:11
取出来的人（ctx...lifespan_context.get(...)）在 suppliers_tools.py:18
两头都是 FastMCP 的 API，中间只可能是 FastMCP 在保管。"""
"""
服务器启动
   ↓
【yield 之前的代码】  ← 出生：创建 http_client（比如"开一部电话机"）
   ↓
yield {"http_client": http_client}  ← 把电话机交给框架保管
   ↓
====== 服务器一直运行，处理无数请求 ======
   ↓
服务器关闭
   ↓
【yield 之后的代码】  ← 临终：aclose() 挂断电话，释放资源

为什么要这么写？ 因为 http_client 里带着连接池（可以复用 TCP 连接，比每次新建快很多）。它应该：

服务器启动时只创建一次
所有请求共用同一个
服务器关闭时统一关闭
如果把创建写进工具函数里，每个请求都建一个、用完还要记得关，
又慢又容易漏。lifespan 就是让框架帮你管好这一辈子。
"""