"""
后端配置文件

包含 MongoDB 连接配置、项目路径等
"""

import os

from dotenv import load_dotenv

# 后端进程可能先于 agent 包加载配置，这里主动加载 .env
load_dotenv()

# ============================================================
# MongoDB 配置 - 用于存储 Agent 的对话状态（checkpoint）与展示消息
# ============================================================
# MongoDB 连接 URI，格式: mongodb://用户名:密码@主机地址:端口/?authSource=认证数据库
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017")
# MongoDB 数据库名称
MONGODB_DB_NAME = "langchain_db"
# MongoDB 集合名称，用于存储 checkpoint 数据
MONGODB_CHECKPOINT_COLLECTION = "checkpoints"

# ============================================================
# 服务配置
# ============================================================
# API 服务标题
API_TITLE = "ERP OpenClaw API"
# API 版本
API_VERSION = "1.0.0"
# API 描述
API_DESCRIPTION = "基于 DeepAgents 的 ERP 采购智能助手 API"
