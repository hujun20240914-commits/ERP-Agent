import os

from dotenv import load_dotenv

# MCP Server 常以独立进程启动，这里主动加载 .env，保证和主服务读到同一套配置
load_dotenv()

# Java 后端 API 地址（可从环境变量读取）
JAVA_API_BASE_URL = os.getenv("JAVA_API_BASE_URL", "http://localhost:8080/api")

# MCP 服务监听配置
MCP_HOST = os.getenv("MCP_HOST", "127.0.0.1")
MCP_PORT = int(os.getenv("MCP_PORT", "8000"))
MCP_PATH = "/mcp"