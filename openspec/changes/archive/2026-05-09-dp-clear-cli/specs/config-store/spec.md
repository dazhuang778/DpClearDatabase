## ADDED Requirements

### Requirement: 加密配置持久化存储
系统SHALL将所有敏感配置（SSH Profile、数据库配置）以Fernet对称加密格式存储在用户主目录 `~/.dp_clear/config.enc`。加密密钥SHALL由当前机器的MAC地址和hostname通过PBKDF2-HMAC-SHA256派生，salt固定为`dp_clear_salt`。

#### Scenario: 首次运行时配置文件不存在
- **WHEN** 用户首次运行工具，`~/.dp_clear/config.enc` 不存在
- **THEN** 系统自动创建 `~/.dp_clear/` 目录和空配置，不报错

#### Scenario: 配置文件可正常读写
- **WHEN** 用户保存配置后重新运行工具
- **THEN** 系统成功解密并读取上次保存的SSH Profile和DB配置

#### Scenario: 配置文件在其他机器上不可用
- **WHEN** 将 `config.enc` 复制到另一台机器运行
- **THEN** 解密失败，系统提示配置无效，要求重新输入

### Requirement: SSH Profile管理
系统SHALL支持以命名方式管理多个SSH服务器配置，每个Profile包含：名称（用户自定义）、IP地址、SSH用户名、SSH密码。

#### Scenario: 新建SSH Profile
- **WHEN** 用户选择"新建配置"并输入名称、IP、用户名、密码
- **THEN** 系统将该Profile加密保存，下次运行时可选择

#### Scenario: 选择已有SSH Profile
- **WHEN** 已存在至少一个SSH Profile时运行工具
- **THEN** 系统展示所有Profile名称列表供用户选择，首选项包含"新建配置"

#### Scenario: Profile名称重复处理
- **WHEN** 用户新建Profile时输入了已存在的名称
- **THEN** 系统提示名称已存在，要求重新输入名称

### Requirement: 数据库配置管理
系统SHALL支持保存数据库连接配置，包含：host、port（默认3306）、username、password、database（默认dp）。

#### Scenario: 首次输入DB配置并保存
- **WHEN** 用户输入DB配置后选择保存
- **THEN** 配置加密持久化，下次运行时提示是否使用已保存配置

#### Scenario: 使用已保存DB配置
- **WHEN** 已有DB配置且用户选择使用
- **THEN** 系统直接使用保存的配置连接数据库，跳过配置输入

#### Scenario: 用户选择不保存DB配置
- **WHEN** 用户输入DB配置后选择不保存
- **THEN** 配置仅用于本次运行，不写入 `config.enc`
