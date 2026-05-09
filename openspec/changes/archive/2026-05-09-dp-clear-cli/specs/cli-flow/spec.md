## ADDED Requirements

### Requirement: 4步主流程编排
系统SHALL按顺序执行4个步骤，每步开始前显示步骤标题（如"STEP 1/4  SSH & 停服务"），每步完成后显示成功状态。

#### Scenario: 全流程正常完成
- **WHEN** 用户完成所有交互输入且所有操作成功
- **THEN** 依次完成4步并在最终显示"✔ 完成！"及操作摘要

#### Scenario: 用户中途退出
- **WHEN** 用户在任意步骤按Ctrl+C
- **THEN** 系统优雅退出，显示"操作已取消"，不留下半完成状态

### Requirement: Step1 SSH Profile选择与连接
系统SHALL在Step1引导用户选择或新建SSH Profile，并建立SSH连接后执行docker停服命令。

#### Scenario: 选择已有Profile连接
- **WHEN** 存在已保存的SSH Profile
- **THEN** 展示Profile列表（含"新建配置"选项），用户选择后直接连接

#### Scenario: 新建Profile后连接
- **WHEN** 用户选择"新建配置"
- **THEN** 依次提示输入名称、IP、用户名、密码，保存后建立连接

### Requirement: Step2 数据库连接
系统SHALL在Step2引导用户选择已保存DB配置或新建，成功建立MySQL连接后进入Step3。

#### Scenario: 使用已保存DB配置
- **WHEN** 存在已保存的DB配置
- **THEN** 显示"检测到已保存配置"，询问是否使用，用户确认后直接连接

#### Scenario: 新建DB配置
- **WHEN** 无已保存配置或用户选择不使用
- **THEN** 依次提示输入host、port、username、password、database，连接成功后询问是否保存

#### Scenario: 数据库连接失败
- **WHEN** 连接MySQL失败（认证错误、网络不通等）
- **THEN** 显示错误原因，询问用户是否修改配置重试

### Requirement: Step3 数据库清理进度展示
系统SHALL在Step3执行每个清理操作时实时展示进度，使用rich Progress或逐行输出结果。

#### Scenario: 清理进度实时展示
- **WHEN** 执行批量TRUNCATE操作
- **THEN** 每完成一类操作显示"→ 清空 xxx_* 表 (N个) ✔"

#### Scenario: 清理完成汇总
- **WHEN** 所有11类操作执行完毕
- **THEN** 展示操作摘要：成功N项，跳过N项，失败N项（失败项列出表名和错误）

### Requirement: Step4 启动服务
系统SHALL在Step4复用或重建SSH连接，执行docker启动命令，显示命令输出。

#### Scenario: Step4执行完成
- **WHEN** docker compose up -d执行成功
- **THEN** 显示命令输出，标记Step4完成，展示整体完成信息

### Requirement: 命令行入口
系统SHALL通过 `dp-clear` 命令启动，安装后可在任意目录执行。

#### Scenario: 命令安装后可执行
- **WHEN** 用户执行 `pip install -e .` 后运行 `dp-clear`
- **THEN** 工具正常启动，显示欢迎信息和Step1引导
