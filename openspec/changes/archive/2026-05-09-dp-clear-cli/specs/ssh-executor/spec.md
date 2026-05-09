## ADDED Requirements

### Requirement: SSH密码认证连接
系统SHALL使用paramiko通过密码认证方式建立SSH连接，连接超时时间为10秒。

#### Scenario: SSH连接成功
- **WHEN** 用户提供有效的IP、用户名和密码
- **THEN** 系统建立SSH连接并显示"连接成功"，返回连接对象供后续使用

#### Scenario: SSH连接失败
- **WHEN** IP不可达、认证失败或超时
- **THEN** 系统显示具体错误信息，询问用户是否重试或退出

### Requirement: 远程命令执行
系统SHALL通过已建立的SSH连接执行远程shell命令，并将stdout/stderr实时展示给用户。

#### Scenario: 命令执行成功
- **WHEN** 远程命令执行返回exit code 0
- **THEN** 系统显示命令输出并标记为成功

#### Scenario: 命令执行失败
- **WHEN** 远程命令返回非零exit code
- **THEN** 系统显示错误输出，提示用户确认是否继续后续步骤

### Requirement: 停止nova-dp服务
系统SHALL在Step1中通过SSH执行以下操作序列：进入 `/data/workspace/nova-dp` 目录，执行 `docker compose down`（优先）或 `docker-compose down`（fallback）。

#### Scenario: docker compose down成功
- **WHEN** SSH连接建立后执行停服操作
- **THEN** 依次执行cd和docker compose down，显示执行输出，标记Step1完成

#### Scenario: docker compose命令不存在时fallback
- **WHEN** `docker compose` 命令执行失败（exit code非零）
- **THEN** 自动尝试 `docker-compose down`，若也失败则报错提示用户手动处理

### Requirement: 启动nova-dp服务
系统SHALL在Step4中复用Step1的SSH连接（如已断开则重连相同Profile），执行 `docker compose up -d`（优先）或 `docker-compose up -d`（fallback）。

#### Scenario: 复用SSH连接启动服务
- **WHEN** Step1的SSH连接仍然有效
- **THEN** 直接使用该连接执行docker compose up -d，无需重新认证

#### Scenario: SSH连接已断开时重连
- **WHEN** 到达Step4时SSH连接已中断
- **THEN** 使用Step1相同的Profile自动重连，然后执行启动命令
