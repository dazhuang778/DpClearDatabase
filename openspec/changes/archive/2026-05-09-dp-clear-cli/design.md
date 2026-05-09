## Context

DP环境数据清理目前为纯手工操作，涉及SSH远程命令和多条SQL语句，供内部成员在本地执行。工具需在Windows/Mac/Linux均可运行，无服务端，所有状态存本地。

## Goals / Non-Goals

**Goals:**
- 交互式CLI，引导用户完成4步完整流程
- SSH Profile多配置管理（增/选/用），密码认证
- 数据库连接配置持久化，Fernet加密存储
- 11类数据库清理操作，删除类操作前展示表列表并确认
- 机器指纹派生加密密钥，配置不可跨机器迁移

**Non-Goals:**
- 不支持SSH密钥认证（仅密码）
- 不提供GUI界面
- 不支持多数据库实例同时清理
- 不做操作回滚（清理不可逆，依赖用户确认机制）

## Decisions

### 1. 加密密钥派生：机器指纹而非用户主密码

**选择**：用 `uuid.getnode()`（MAC地址）+ `socket.gethostname()` 拼接后，通过 PBKDF2-HMAC-SHA256 派生 Fernet 密钥。

**理由**：内网运维工具，用户无需记主密码，体验更流畅。换机器后配置自动失效（需重新输入），安全边界足够。

**备选方案**：用户设主密码 → 体验差，用户容易忘记。

### 2. 配置文件格式：加密JSON

**选择**：将配置序列化为JSON后整体用Fernet加密，存 `~/.dp_clear/config.enc`。

**结构**：
```json
{
  "ssh_profiles": {
    "dev-server": {"ip": "...", "username": "...", "password": "..."}
  },
  "db_profiles": {
    "default": {"host": "...", "port": 3306, "user": "...", "password": "...", "database": "dp"}
  }
}
```

**理由**：单文件，读写简单，Fernet保证整体加密，无需字段级加密。

### 3. 交互库：questionary + rich

**选择**：questionary处理选择/确认交互，rich处理进度展示和彩色输出。

**理由**：questionary API简洁，支持`select`/`confirm`/`password`；rich的`Progress`/`Console`提供良好的终端体验。备选`click`缺少选择列表交互，`InquirerPy`与questionary功能重叠。

### 4. 删除操作确认策略

**选择**：按前缀分组，列出所有匹配表名后一次性确认，默认`N`（拒绝）。

```
⚠  发现 pb_* 表 8 个:
   pb_user, pb_order, pb_product, ...
? 确认删除以上所有表？ (y/N)
```

**理由**：逐表确认操作繁琐；默认N防止误按回车导致误删。

### 5. SSH连接复用

**选择**：Step1建立的SSH连接对象传递到Step4复用，若中间连接断开则在Step4重新连接同一Profile。

**理由**：避免重复输入/重复认证，Step3（数据库清理）不依赖SSH，连接中断不影响主流程。

### 6. 项目打包方式

**选择**：`pyproject.toml` + `pip install -e .`，注册 `dp-clear` 命令。

**理由**：团队成员clone后一条命令安装，无需手动处理路径。

## Risks / Trade-offs

- **MAC地址不稳定**：虚拟机或Docker环境MAC地址可能变化 → 内网实体机使用场景不受影响，可接受
- **配置明文在内存中**：解密后配置以dict形式存在内存 → 工具运行时间短，进程退出后自动清除，可接受
- **TRUNCATE不可回滚**：误操作无法撤销 → 通过删除操作的二次确认（默认N）降低风险；清空操作认为风险可控
- **docker-compose命令版本差异**：老版本用`docker-compose`，新版本用`docker compose` → 先尝试`docker compose`，失败则fallback到`docker-compose`

## Migration Plan

1. 成员clone项目
2. `pip install -e .` 安装依赖
3. 运行 `dp-clear`，首次使用自动创建配置文件
4. 无需服务端部署，无数据库schema变更

## Open Questions

（无）
