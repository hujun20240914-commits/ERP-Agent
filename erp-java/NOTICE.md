# 来源与授权说明

本目录是 **MotorcyclePartsProcurementSystem**（摩托车零部件采购管理系统）的收录副本，作为 ERP-Agent 的配套后端使用。

- **原始仓库**：https://gitee.com/wubaibao/motorcycle-parts-procurement-system
- **原作者**：wubaibao（张雪）
- **收录方式**：经原作者授权收录；原始版权声明与作者信息予以保留。
- **本副本的改动**：
  - 数据库连接改为环境变量（`DB_HOST` / `DB_PORT` / `DB_NAME` / `DB_USERNAME` / `DB_PASSWORD`）；
  - 移除构建产物（`target/`）、运行日志、IDE 配置和原仓库的 `.git` 历史；
  - 未修改业务逻辑与接口实现。
- **数据说明**：业务数据为项目自带模拟数据，不包含真实客户、供应商或员工信息。

如需在其它场景复用本目录代码，请同时遵守原作者的授权条件。
