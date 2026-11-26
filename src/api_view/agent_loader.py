"""
Agent 加载器（per-user graph 缓存）。

- 启动时：连接 Mongo、初始化沙箱管理器、预计算 MCP/图表/子 Agent 配置、后台预热沙箱。
- 请求时：按 user_id 取该用户的沙箱 proxy，构建并缓存对应的 agent graph。
  同一个用户的多条会话共享一个 graph（checkpointer 按 thread_id 隔离）。
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import uuid

# 将项目根目录添加到 Python 路径
PROJECT_DIR = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from pymongo import MongoClient

from api_view.web_config import (
    MONGODB_URI,
    MONGODB_DB_NAME,
    MONGODB_CHECKPOINT_COLLECTION,
)

DEFAULT_USER_ID = "default_user"
DISPLAY_MESSAGE_COLLECTION = "session_display_messages"


class AgentLoader:
    """按用户缓存 agent graph 的单例。"""

    _instance: Optional["AgentLoader"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        # __new__ 单例会让 __init__ 被重复调用，这里做幂等保护
        if getattr(self, "_ready", False):
            return
        self._ready = True
        self._mongodb_client: Optional[MongoClient] = None
        self._precomputed = None
        self._graphs: Dict[str, Any] = {}
        self._graph_lock = asyncio.Lock()
        self._initialized = False

    # ============================================================
    # 生命周期
    # ============================================================

    async def initialize(self) -> None:
        """启动时初始化：Mongo → 沙箱管理器 → 预计算 → 后台预热。"""
        if self._initialized:
            return

        print("[AgentLoader] 开始初始化...")

        from agent.backends import sandbox_manager
        from agent.main_agent import precompute_agent_context

        self._mongodb_client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        try:
            await sandbox_manager.initialize(self._mongodb_client)
            self._precomputed = await precompute_agent_context()
            # 预热失败不阻塞启动（pre_warm 内部已兜底）
            asyncio.create_task(sandbox_manager.pre_warm())
        except Exception:
            self._mongodb_client.close()
            self._mongodb_client = None
            raise

        self._initialized = True
        print("[AgentLoader] 初始化完成")

    def close(self) -> None:
        """只关闭 Mongo 连接；不要调用 sandbox_manager.shutdown()（会删除用户沙箱）。"""
        if self._mongodb_client is not None:
            self._mongodb_client.close()
            self._mongodb_client = None
        self._initialized = False

    @property
    def agent(self):
        raise RuntimeError("请使用 agent_loader.get_agent(user_id) 获取用户对应的 graph")

    # ============================================================
    # Graph 获取
    # ============================================================

    async def get_agent(self, user_id: Optional[str] = None):
        """获取（或首次构建）某个用户的 agent graph。"""
        user_id = user_id or DEFAULT_USER_ID

        graph = self._graphs.get(user_id)
        if graph is not None:
            return graph

        if not self._initialized or self._precomputed is None:
            raise RuntimeError("AgentLoader 未初始化，请先调用 initialize()")

        async with self._graph_lock:
            graph = self._graphs.get(user_id)
            if graph is not None:
                return graph

            from agent.backends.sandbox_manager import ensure_sandbox_for_user
            from agent.main_agent import create_main_agent

            proxy = await ensure_sandbox_for_user(user_id)
            graph = await create_main_agent(
                {"configurable": {"user_id": user_id}},
                sandbox_backend=proxy,
                precomputed=self._precomputed,
            )
            self._graphs[user_id] = graph
            print(f"[AgentLoader] 已为用户 {user_id} 构建 graph")
            return graph

    def create_config(
        self,
        thread_id: Optional[str] = None,
        user_id: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """创建 Agent 调用配置（thread_id + user_id）。"""
        return {
            "configurable": {
                "thread_id": thread_id or str(uuid.uuid4()),
                "user_id": user_id or DEFAULT_USER_ID,
                **kwargs,
            }
        }

    # ============================================================
    # 会话状态
    # ============================================================

    async def get_state_history(
        self,
        thread_id: str,
        limit: int = 50,
        user_id: Optional[str] = None,
    ) -> List[Any]:
        agent = await self.get_agent(user_id)
        config = self.create_config(thread_id, user_id)
        states = []
        async for state in agent.aget_state_history(config):
            states.append(state)
            if len(states) >= limit:
                break
        return states

    async def get_current_messages(
        self,
        thread_id: str,
        user_id: Optional[str] = None,
    ) -> List[Any]:
        agent = await self.get_agent(user_id)
        config = self.create_config(thread_id, user_id)
        try:
            state = await agent.aget_state(config)
            if state and state.values:
                return state.values.get("messages", [])
        except Exception as e:
            print(f"[AgentLoader] 获取消息失败: {e}")
        return []

    def get_all_thread_ids(self) -> List[str]:
        """从 Mongo 汇总所有会话 thread_id（checkpoint + 展示消息）。"""
        if self._mongodb_client is None:
            return []

        db = self._mongodb_client[MONGODB_DB_NAME]
        thread_ids = set(db[MONGODB_CHECKPOINT_COLLECTION].distinct("thread_id"))
        thread_ids.update(db[DISPLAY_MESSAGE_COLLECTION].distinct("thread_id"))
        return sorted(t for t in thread_ids if t and t not in ("*", ""))

    def get_session_updated_at(self, thread_id: str) -> datetime:
        if self._mongodb_client is None:
            return datetime.now()

        db = self._mongodb_client[MONGODB_DB_NAME]
        collection = db[MONGODB_CHECKPOINT_COLLECTION]
        try:
            latest_doc = collection.find_one({"thread_id": thread_id}, sort=[("_id", -1)])
            if latest_doc and hasattr(latest_doc.get("_id"), "generation_time"):
                return latest_doc["_id"].generation_time
            return datetime.now()
        except Exception as e:
            print(f"[AgentLoader] 获取会话时间失败: {e}")
            return datetime.now()

    async def delete_session(self, thread_id: str) -> bool:
        if self._mongodb_client is None:
            return False

        db = self._mongodb_client[MONGODB_DB_NAME]
        try:
            result = db[MONGODB_CHECKPOINT_COLLECTION].delete_many({"thread_id": thread_id})
            display = db[DISPLAY_MESSAGE_COLLECTION].delete_many({"thread_id": thread_id})
            print(
                f"[AgentLoader] 已删除会话 {thread_id}，"
                f"checkpoint {result.deleted_count} 条，展示消息 {display.deleted_count} 条"
            )
            return True
        except Exception as e:
            print(f"[AgentLoader] 删除会话失败: {e}")
            return False

    # ============================================================
    # 展示消息（含子代理消息，逐条存储）
    # ============================================================

    _MAX_FIELD_LENGTH = 500_000

    @classmethod
    def _truncate_message_fields(cls, msg: Dict[str, Any]) -> Dict[str, Any]:
        for field in ("text", "content", "args"):
            if field in msg and isinstance(msg[field], str) and len(msg[field]) > cls._MAX_FIELD_LENGTH:
                msg[field] = msg[field][: cls._MAX_FIELD_LENGTH] + "\n\n...(内容过长已截断)"
        return msg

    async def save_display_messages(self, thread_id: str, messages: List[Dict[str, Any]]) -> bool:
        if self._mongodb_client is None:
            return False

        try:
            collection = self._mongodb_client[MONGODB_DB_NAME][DISPLAY_MESSAGE_COLLECTION]
            try:
                collection.create_index([("thread_id", 1), ("index", 1)])
            except Exception:
                pass

            collection.delete_many({"thread_id": thread_id})

            if messages:
                now = datetime.now()
                docs = [
                    {
                        "thread_id": thread_id,
                        "index": i,
                        "message": self._truncate_message_fields(msg),
                        "updated_at": now,
                    }
                    for i, msg in enumerate(messages)
                ]
                collection.insert_many(docs)
                print(f"[AgentLoader] 已保存 {len(docs)} 条展示消息，thread_id={thread_id}")
            return True
        except Exception as e:
            print(f"[AgentLoader] 保存展示消息失败: {e}")
            import traceback

            traceback.print_exc()
            return False

    async def get_display_messages(self, thread_id: str) -> Optional[List[Dict[str, Any]]]:
        if self._mongodb_client is None:
            return None

        try:
            collection = self._mongodb_client[MONGODB_DB_NAME][DISPLAY_MESSAGE_COLLECTION]
            docs = list(collection.find({"thread_id": thread_id}).sort("index", 1))
            if not docs:
                return None
            messages = [doc["message"] for doc in docs]
            print(f"[AgentLoader] 已读取 {len(messages)} 条展示消息，thread_id={thread_id}")
            return messages
        except Exception as e:
            print(f"[AgentLoader] 读取展示消息失败: {e}")
            return None


# 全局单例
agent_loader = AgentLoader()
