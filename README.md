# ERP Agent · 采购智能助手

基于 **DeepAgents** 的多 Agent 采购助手：主 Agent 负责协调，两个子 Agent 分别处理**采购分析**与**订单操作**；每个用户拥有独立的 **OpenSandbox** 沙箱；支持流式对话、人工审批（HITL）、MongoDB 会话持久化与技能热同步。仓库同时收录配套的 Spring Boot 版摩托车零部件采购系统（`erp-java/`），clone 后即可本地联调。

> 技术栈：DeepAgents 0.7 · LangGraph 1.x · FastAPI · Vue 3 · MongoDB · MCP (FastMCP) · OpenSandbox · Spring Boot 3

---

## 项目亮点

- **多 Agent 编排**：主 Agent 统一调度，`procurement-analyst` 负责比价/行情/报告，`procurement-order` 负责下单/改单/查单；工具按前缀分组注入，避免全量工具撑爆上下文。
- **上下文工程**：27 个图表/表格 MCP 工具合并为 1 个入口，工具 schema 从 60,308 字符（≈15k tokens）降到 3,722 字符（≈930 tokens）；配合自动摘要与 `compact_conversation`。
- **用户级沙箱**：每用户独立 OpenSandbox，启动预热 + MongoDB 注册表 + 断线重连 + 健康检查；沙箱失效时通过 `SandboxBackendProxy` 热替换，图不重建、对话不中断、其他用户无感。
- **Human-in-the-Loop**：下单、改单、技能分配均需人工审批；中断状态持久化到 MongoDB，支持 `/resume` 恢复执行；数据缺失时触发补充表单。
- **技能自进化**：Agent 可下载技能包或按需求现场生成技能，沙箱内自测后分配给自身或子 Agent，并持久化到 Store；写入前经人工审批。
- **工程可靠性**：SSE 流式输出与系统提示隔离；沙箱熔断、模型/工具调用上限；文末附 4 个真实故障复盘。

---

## 功能概览

| 能力 | 说明 |
|---|---|
| 多 Agent 编排 | 主 Agent 委派 `procurement-analyst`（比价/行情/报告）与 `procurement-order`（下单/改单/查单） |
| 工具接入 | 自建 MCP Server 封装 Java ERP 接口（8 个工具）；26 个图表 + 1 个表格工具合并为 1 个 `generate_visualization`；`web_search` 兜底 |
| 用户级沙箱 | 每个用户一个 OpenSandbox：预热、Mongo 注册表、断线重连、健康检查、代理热替换 |
| 记忆与技能 | `/memories`、`/persisted-skills` 路由到 StoreBackend；`/skills` 落在沙箱；本地技能增量同步、用户技能每轮恢复 |
| **技能自进化** | Agent 可按 URL 下载技能、按需求**现场生成技能**，沙箱内自测后分配给**自身或子 Agent**，并持久化到 Store；`assign_skill` 带人工审批 |
| 流式对话 | SSE 推送 token / 工具开始与结果 / 子 Agent 流；系统提示与内部调用不外泄 |
| HITL | 下单/改单触发审批；技能分配（assign_skill）需确认；数据缺失触发补充；`/resume` 恢复执行 |
| 会话历史 | MongoDBSaver 持久化 checkpoint；展示消息（含子 Agent 消息）单独落库供前端回放 |

---

## 架构

```mermaid
flowchart LR
    UI["Vue 3 前端 :3000"] -->|SSE /api/chat/stream| API["FastAPI :8090"]
    API --> Loader["AgentLoader<br/>per-user graph 缓存"]
    Loader --> Agent["主 Agent<br/>create_deep_agent"]
    Agent --> SubA["procurement-analyst"]
    Agent --> SubO["procurement-order"]
    Agent --> MW["中间件栈<br/>上下文/技能/记忆/熔断/限流"]
    Agent --> BE["CompositeBackend"]

    BE -->|default| Proxy["SandboxBackendProxy<br/>(热替换)"]
    Proxy --> SB["OpenSandbox Server :8080"]
    SB --> Docker["Docker 容器<br/>/skills /analysis /data"]
    BE -->|/memories /persisted-skills| Store["StoreBackend"]
    Store --> Mem[("Store（开发期 InMemory）")]

    Agent --> CK[("MongoDB<br/>checkpoints")]
    API --> DM[("MongoDB<br/>session_display_messages")]

    Agent -->|streamable http| MCP["MCP Server :8000"]
    MCP --> ERP["Java ERP 后端 :8080/api"]
    Agent -->|图表| ChartMCP["分析 MCP<br/>generate_* 图表"]
```

---

## 目录结构

```
ERP-Agent/
├── src/
│   ├── agent/
│   │   ├── main_agent.py          # 主 Agent 组装（每用户建图）
│   │   ├── config.py              # 模型 / 沙箱 / 路径 / Mongo 配置
│   │   ├── schema.py              # ProcurementContext 等
│   │   ├── backends/              # OpenSandbox 适配层
│   │   │   ├── custom_opensandbox.py   # deepagents 协议实现
│   │   │   ├── sandbox_proxy.py        # 稳定句柄 + 热替换
│   │   │   ├── sandbox_manager.py      # per-user 生命周期 + Mongo 注册表 + 预热
│   │   │   └── sandbox_setup.py        # 建箱、venv、预装依赖、技能播种
│   │   ├── middlewares/           # 8 个中间件
│   │   ├── tools/                 # MCP 客户端、图表合并、技能分配、HITL、下载
│   │   ├── subagents/             # YAML 配置 + 加载/解析器
│   │   └── memory/                # AGENTS.md + 系统提示
│   ├── mcp_server/                # FastMCP 服务（封装 Java ERP）
│   ├── api_view/                  # FastAPI + SSE + 历史接口
│   ├── skills/                    # 内置技能（按 scope 分目录）
│   └── test/                      # 冒烟测试
├── frontend/                      # Vue 3 + Vite
├── erp-java/                      # 配套 Spring Boot ERP（含模拟数据；原项目经授权收录）
├── start_web.py                   # 一键启动（MCP → 后端 → 前端）
├── requirements.txt
└── .env.example
```

---

## 快速开始

### 0. 环境要求

| 依赖 | 要求 | 说明 |
|---|---|---|
| Python | 3.11 | `requirements.txt` 按 3.11 生成 |
| Node.js | 18+ | 运行 Vue 前端（Vite 5） |
| MongoDB | 5+ | 会话 checkpoint 与展示消息 |
| Docker | 已运行 | OpenSandbox Server 依赖 Docker |
| JDK | 17 | 运行 `erp-java/` |
| Maven | 3.6+ | 构建 `erp-java/` |
| MySQL | 8.0+ | `erp-java/` 数据库 |
| DeepSeek API Key | 必填 | 主模型 |
| 智谱 API Key | 可选 | 备用模型；不配置则跳过 |
| Java ERP 后端 | 已包含 | `erp-java/`；不启动时业务工具调用会返回错误 |

> **重要**：OpenSandbox 是聊天所必需的（每个用户一个沙箱用于执行技能与代码）。没有它，服务和页面仍能启动，但发送第一条消息会失败。

### 1. 安装

```bash
git clone https://github.com/hujun20240914-commits/ERP-Agent.git
cd ERP-Agent

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

python -m pip install -U pip
pip install -r requirements.txt
pip install -e .
```

### 2. 配置 `.env`

```bash
cp .env.example .env
```

最小配置（只需要 DeepSeek）：

```dotenv
LLM_MODEL_ID=deepseek-chat
DEEPSEEK_API_KEY=sk-你的key
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

其余变量均有本地默认值，按需覆盖：

| 环境变量 | 默认值 | 用途 |
|---|---|---|
| `MONGODB_URI` | `mongodb://127.0.0.1:27017` | 会话 checkpoint / 展示消息 |
| `SANDBOX_DOMAIN` | `http://localhost:8080` | OpenSandbox Server 地址 |
| `JAVA_API_BASE_URL` | `http://localhost:8080/api` | Java ERP 接口地址 |
| `ERP_MCP_URL` | `http://127.0.0.1:8000/mcp` | 项目自带 MCP Server |
| `ANALYSIS_MCP_URL` | 空 | 可选图表 MCP；为空时图表工具不可用 |

`STORE` 仍为开发期的 `InMemoryStore`，生产环境可替换为持久化 Store 实现。

### 3. 启动 MongoDB

```bash
docker run -d --name erp-mongo -p 27017:27017 mongo:7
```

已有 MongoDB 可跳过这一步，确保 `MONGODB_URI` 指向它即可。

### 4. 启动 Java ERP（配套后端）

ERP 源码在 `erp-java/`，要求 JDK 17、Maven 3.6+、MySQL 8。先创建数据库并设置密码：

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS motorparts_db CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"
# Linux / macOS: export DB_PASSWORD=你的密码
# Windows PowerShell: $env:DB_PASSWORD="你的密码"

cd erp-java
mvn spring-boot:run
```

- 系统首页：<http://localhost:8080/>
- Swagger：<http://localhost:8080/swagger-ui.html>
- 首次启动会自动建表并插入模拟数据（供应商 / 零部件 / 订单等）

> `erp-java/` 为原项目经授权收录，来源与改动见 [erp-java/NOTICE.md](erp-java/NOTICE.md)。

### 5. 启动 OpenSandbox Server

需要 Docker 已运行，推荐在 **Linux / WSL2** 中部署：

```bash
pip install opensandbox-server
opensandbox-server init-config /etc/opensandbox/config.toml --example docker-zh
# 按需修改 [server] host / port，默认 8080
OPENSANDBOX_INSECURE_SERVER=YES opensandbox-server --config /etc/opensandbox/config.toml
```

然后在 `.env` 中设置：

```dotenv
SANDBOX_DOMAIN=http://localhost:8080
```

首次创建沙箱会拉取镜像 `code-interpreter:v1.0.2` 并安装依赖，可能耗时数分钟。

> 注意：OpenSandbox 与 Java ERP 默认都使用 8080。如果两者跑在同一台机器上，请给其中一个换端口，并通过环境变量指向。

### 6. 一键启动

```bash
python start_web.py
```

启动顺序：MCP Server（8000）→ FastAPI（8090）→ Vue（3000）。
看到 `All services started successfully!` 表示全部就绪；后端日志中应出现 `预热沙箱就绪: <sandbox-id>`。

### 7. 验证

```bash
curl http://localhost:8090/health
# {"status":"healthy",...}
```

浏览器打开 <http://localhost:3000>，发送“你好”：

- 已启动 Java ERP：可体验供应商、库存、订单等业务工具。
- 未启动 Java ERP：对话、沙箱、技能与 HITL 仍可用，业务工具会返回错误提示，这是预期行为。
- 第一条消息可能等待数十秒，属于沙箱冷启动/预热未完成。

### 手动分别启动（可选）

必须按 MCP → 后端 → 前端的顺序：

```bash
# 1) MCP Server
# Linux / macOS
PYTHONPATH=src python -m mcp_server.server_main
# Windows PowerShell
$env:PYTHONPATH="src"; python -m mcp_server.server_main

# 2) FastAPI
PYTHONPATH=src uvicorn api_view.web_main:app --host 0.0.0.0 --port 8090

# 3) Vue 前端
cd frontend && npm install && npm run dev

# 4) Java ERP（可选）
cd erp-java && mvn spring-boot:run
```

### 常见问题

| 现象 | 原因 / 处理 |
|---|---|
| `No module named 'api_view'` | 未设置 `PYTHONPATH=src`；建议直接用 `start_web.py` |
| `Did not find openai_api_key` / 401 | `.env` 未创建、未填 `DEEPSEEK_API_KEY`，或未在项目根目录启动 |
| `MCP 工具加载失败` | MCP Server 未启动或端口不是 8000；检查 `ERP_MCP_URL`，先启动 MCP 再启动后端 |
| 发消息时报沙箱连接错误 | OpenSandbox 未启动、`SANDBOX_DOMAIN` 不正确，或 Docker 不可用 |
| `Container is running but has no assigned IP` | 沙箱 TTL 到期/容器异常；系统会自动重建，稍后重试 |
| Java ERP 启动失败（Access denied / Connection refused） | MySQL 未启动、`motorparts_db` 未创建，或 `DB_PASSWORD` 不正确 |
| 端口被占用（3000/8000/8090/8080） | 停止占用进程，或修改对应端口配置 |
| Linux 安装 `pywin32` 报错 | 使用仓库最新 `requirements.txt`（已加 Windows 条件标记） |
| 前端 `npm install` 很慢 | 可切换镜像：`npm config set registry https://registry.npmmirror.com` |

---

## 关键设计

### 1. 每用户沙箱的生命周期

`ensure_sandbox_for_user(user_id)` 按优先级取沙箱：

1. 内存缓存命中 → `echo ok` 健康检查
2. 启动预热池里有 → 直接认领（异步补充下一个）
3. MongoDB 有 `sandbox_id` → `connect` 重连
4. 都没有 → `setup_sandbox` 新建（建 venv、装 pandas/numpy、播种技能）

对外只暴露 `SandboxBackendProxy`。沙箱失效时 manager 新建并替换内部 backend，图中已持有的 proxy 引用不变——"总机号码不变，接线员换人"。

### 2. CompositeBackend 路由

| 路径 | 后端 | 持久化 |
|---|---|---|
| `/memories/{user_id}/` | StoreBackend（namespace `("memories",)`） | 跨会话（InMemory 时为进程级） |
| `/persisted-skills/` | StoreBackend（namespace `("skills",)`） | 跨会话 |
| `/skills/`、`/analysis/`、`/data/`、`/AGENTS.md` | 沙箱（default） | 沙箱生命周期 |

`memory_update` 中间件与路由使用同一组 namespace/key，保证"写进去 = 读得到"。

### 3. 图表工具：26 → 1

27 个图表/表格 MCP 工具若全量暴露，工具 schema 约 **60,308 字符**（≈15k tokens）。合并为 `generate_visualization(chart_type, config)` 后仅 **3,722 字符**（≈930 tokens）。完整参数按需读取沙箱内 `/skills/procurement/chart_params.md`。

### 4. 中间件栈（主 Agent 顺序）

| 顺序 | 中间件 | 作用 |
|---|---|---|
| 1 | SandboxHealth | 每轮 ping；失败则重建并热替换，补传 AGENTS.md |
| 2 | ContextInjection | 注入 user_id / username / 偏好路径 |
| 3 | SkillsSync | 本地技能 → 沙箱（每目录一次 glob 比对，支持重建后回填） |
| 4 | UserSkillsRestore | StoreBackend → 沙箱（用户/Agent 自进化技能） |
| 5 | Summarization | 自动摘要 + `compact_conversation` 工具 |
| 6 | MemoryUpdate | 从对话提取供应商/需求，写回 `/memories` |
| 7 | CircuitBreaker | 连续沙箱基础设施错误 → 熔断，避免无效重试 |
| 8/9 | Model/Tool CallLimit | 调用上限 |

### 5. HITL 流程

```
用户：帮我下单 物料1×10 @100
  → order 子 Agent 调 order_create
  → interrupt（action_requests + review_configs）
  → 前端弹出审批
  → POST /api/chat/{thread}/resume {"decisions":[{"type":"approve"}]}
  → 工具真正执行，返回订单号
```

`request_order_info` 走另一类中断（数据补充），由 `interrupt()` 触发。

### 6. 子 Agent：同步 vs 异步

当前使用**同步子 Agent**：实现简单、共享同一沙箱与记忆，适合"单轮内完成"的分析任务；代价是长任务会阻塞对话。异步子 Agent（远程 Agent Protocol Server）已在代码中留有配置位，但需要独立部署，暂未启用。

### 7. 技能自进化（运行时扩展能力）

主 Agent 内置 `skill-management` 技能，可以在**不改代码、不重启**的情况下获得新能力：

1. **下载**：用户给技能 ZIP URL → 沙箱内 `download_skill.py` 下载、解压、校验 frontmatter
2. **创建**：用户只描述需求 → Agent 现场生成 `SKILL.md`（及附属脚本）写入 `/skills/main/{name}/`
3. **自测**：沙箱内 `py_compile` / `--help` 验证，失败自行修复重试
4. **分配**：`assign_skill(skill_name, agent_name)` → 复制到 `/skills/{scope}/` 并写入 Store（namespace `("skills",)`）
5. **恢复**：后续每轮 `UserSkillsRestore` 把 Store 技能铺回沙箱，目标 Agent 通过渐进式披露自动发现

目标可以是子 Agent（`procurement-analyst` / `procurement-order`），也可以是主 Agent 自身（`main`）。
`assign_skill` 已接入 HITL：分配前需要人工审批，避免自生成代码未经确认就落盘。

---

## 故障复盘（设计文档）

这些是开发中真实发生并修复的问题，也是本项目最有价值的部分：

### ① 分析报告偶发"生成失败"

- **现象**：一次行情分析出现 85 次工具调用，最终回复"报告未生成"
- **定位**：日志显示 35 次 `execute` 报 `Container is running but has no assigned IP`
- **根因**：沙箱 TTL 当时为 10 分钟（现已调整为 20 分钟），长时间分析中途容器到期
- **修复**：预装 pandas/numpy（原先依赖缺失导致额外重试）、熔断器识别基础设施错误、建议延长 TTL；单次分析从 7 分钟 / 85 次调用降到 **73 秒 / 15 次**

### ② deepagents 0.7 协议变化

- backend 工厂被移除（必须传实例）、`StoreBackend` 签名变化、文件操作改用高层 `ls/grep/glob`
- 自研 `SandboxBackendProxy` 原先只代理旧方法，导致 `NotImplementedError`；已补齐 `ls/grep/glob/delete` 同步与异步版本

### ③ 内部 LLM 输出泄漏进 SSE

- `MemoryUpdate` 的提取调用继承了回调上下文，JSON 被当作 token 推给前端
- 修复：内部调用显式 `callbacks=[]`；同时对 `SystemMessage` 做流过滤

### ④ 依赖冲突

- `langchain-mcp-adapters` 需要 `mcp 1.x`，`fastmcp 4.x` 的 server 需要 `mcp 2.x`
- 方案：统一 `mcp 1.30 + fastmcp 2.14.7`，并清理残留的混合安装

---

## 测试

```bash
cd src
python test/smoke_tools.py        # MCP 工具加载 / YAML 解析 / Store key 映射
python test/check_mcp_simple.py   # MCP 服务连通性
python test/test_all_tools.py     # ERP 工具端到端
```

---

## 已知限制 / Roadmap

- **记忆存储**：`STORE` 目前是 `InMemoryStore`，进程重启后 `/memories` 与自进化技能会丢失；生产应切换 `MongoDBStore`
- **鉴权**：user_id 来自 `X-User-Id` 请求头，未做登录鉴权；CORS 当前为 `*`
- **沙箱 TTL**：默认 20 分钟，超长任务需继续调大（`sandbox_setup.py`）
- **部署**：暂无 Docker Compose；依赖内网沙箱与 Java 后端
- **测试**：目前为冒烟级，尚未覆盖 HITL 恢复、沙箱重建等关键路径
- **异步子 Agent**：代码留位，未部署
- **`ToolErrorMiddleware`**：已实现但暂未挂载——它会捕获 `Exception`，直接挂载会把 LangGraph 的 `GraphInterrupt` 一并吞掉，需先排除中断异常才能启用

---

## License

本项目采用 [MIT License](LICENSE)。第三方依赖遵循各自许可证。
