## Why

DP环境数据清理是一项高频、高风险的运维操作，目前需要手动SSH登录服务器、手动执行多条SQL语句，步骤繁琐且容易遗漏或误操作。需要一个标准化的CLI工具将整个流程自动化，降低操作门槛并减少人为失误。

## What Changes

- 新增 Python CLI 工具 `dp-clear`，支持一键完成DP数据库清理的完整流程
- 支持SSH多服务器Profile管理（增删查选），密码加密本地持久化
- 支持数据库连接配置加密持久化
- 自动执行11类表操作（删除/清空/UPDATE），删除操作需用户确认
- 完整流程：SSH停服务 → 连接DB → 清理数据 → SSH重启服务

## Capabilities

### New Capabilities

- `config-store`: 加密配置的本地持久化，支持SSH Profile和DB配置的读写，基于机器指纹派生Fernet密钥
- `ssh-executor`: SSH连接管理与远程命令执行，支持多Profile选择/新建，密码认证
- `db-cleaner`: 数据库清理逻辑，包含11类操作规则（按前缀删除/清空表，特定表清空，条件UPDATE）
- `cli-flow`: 主CLI入口，串联4步流程并提供交互式用户界面（rich + questionary）

### Modified Capabilities

（无）

## Impact

- 新增独立Python项目，不影响现有代码
- 运行时依赖：paramiko、pymysql、cryptography、questionary、rich
- 本地配置文件：`~/.dp_clear/config.enc`（加密二进制文件）
- 目标环境：服务器需可访问22端口（SSH）和MySQL端口
