from fastmcp import FastMCP, Context

from mcp_server.mcp_tools_bean import SupplierQueryInput

# 分组名称
GROUP_NAME = "supplier"
def register_supplier_tools(mcp: FastMCP):         #注册器，告诉 FastMCP 注册供应商工具
    """注册供应商分组的所有工具"""

    @mcp.tool(name=f"{GROUP_NAME}_query")         #真正的函数体（query_suppliers）平时根本不会执行，只有 AI 调用时才会执行一次。
    async def query_suppliers(params: SupplierQueryInput, ctx: Context) -> list:
        """
        按名称模糊搜索供应商。

        Args:
            params: 查询参数对象，name 为供应商名称（模糊查询，必填）
        """
        http_client = ctx.request_context.lifespan_context.get("http_client")

        request_params = params.model_dump()     #把 Pydantic 对象“拆开”，变成一个普通的 Python 字典，HTTP 客户端需要使用这个字典构造查询参数。
        try:
            response = await http_client.get("/suppliers/search", params=request_params)
            response.raise_for_status()
            result = response.json()
            if result.get("code") != 200:
                return [f"API error: code={result.get('code')}"]
            return result.get("data", [])
        except Exception as e:
            return [f'没有查询到任何信息，而且报错: {e}']