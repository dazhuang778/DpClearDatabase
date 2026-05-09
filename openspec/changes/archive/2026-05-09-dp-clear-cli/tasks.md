## 1. 项目初始化

- [x] 1.1 创建项目目录结构：`dp_clear/` 包含 `__main__.py`、`cli.py`、`ssh_manager.py`、`db_manager.py`、`config.py`、`operations.py`、`ui.py`
- [x] 1.2 创建 `pyproject.toml`，配置包名 `dp-clear`、入口点 `dp-clear = dp_clear.__main__:main`
- [x] 1.3 创建 `requirements.txt`，包含 paramiko、pymysql、cryptography、questionary、rich

## 2. 配置加密模块（config.py）

- [x] 2.1 实现机器指纹函数：组合MAC地址和hostname，通过PBKDF2-HMAC-SHA256派生Fernet密钥
- [x] 2.2 实现 `load_config()`：读取 `~/.dp_clear/config.enc`，Fernet解密后返回dict；文件不存在时返回空dict
- [x] 2.3 实现 `save_config(data)`：将dict序列化为JSON，Fernet加密后写入 `~/.dp_clear/config.enc`，自动创建目录
- [x] 2.4 实现SSH Profile的增删查接口：`get_ssh_profiles()`、`save_ssh_profile(name, ip, username, password)`
- [x] 2.5 实现DB配置的读写接口：`get_db_config()`、`save_db_config(host, port, user, password, database)`

## 3. SSH管理模块（ssh_manager.py）

- [x] 3.1 实现 `connect(ip, username, password, timeout=10)` 函数，返回paramiko SSHClient，连接失败时抛出带描述的异常
- [x] 3.2 实现 `run_command(client, command)` 函数，执行命令并返回 `(exit_code, stdout, stderr)`
- [x] 3.3 实现 `stop_service(client)` 函数：cd到 `/data/workspace/nova-dp`，优先执行 `docker compose down`，失败时fallback到 `docker-compose down`
- [x] 3.4 实现 `start_service(client)` 函数：cd到 `/data/workspace/nova-dp`，优先执行 `docker compose up -d`，失败时fallback到 `docker-compose up -d`
- [x] 3.5 实现连接存活检测 `is_connected(client)` 函数，用于Step4复用前检查

## 4. 数据库操作模块（db_manager.py + operations.py）

- [x] 4.1 实现 `connect_db(host, port, user, password, database)` 函数，返回pymysql连接对象，失败时抛出带描述的异常
- [x] 4.2 实现 `find_tables_by_prefix(conn, database, prefix)` 函数：查询information_schema.tables返回表名列表
- [x] 4.3 实现 `drop_tables(conn, table_list)` 函数：对列表中每张表执行 `DROP TABLE IF EXISTS`
- [x] 4.4 实现 `truncate_tables(conn, table_list)` 函数：对列表中每张表执行 `TRUNCATE TABLE`，表不存在时跳过并记录
- [x] 4.5 实现 `update_schedule_entity(conn)` 函数：执行dp_schedule_entity的条件UPDATE SQL
- [x] 4.6 在 `operations.py` 中实现 `run_all_operations(conn, database, ui_callback)` 函数，按规范顺序编排全部11类清理操作，返回操作结果摘要

## 5. 交互界面模块（ui.py）

- [x] 5.1 实现步骤标题打印函数 `print_step(n, total, title)`，使用rich输出带分隔线的步骤头
- [x] 5.2 实现SSH Profile选择函数 `select_or_create_ssh_profile(profiles)`：用questionary展示选择列表（含"新建配置"），返回选中Profile或新建的Profile
- [x] 5.3 实现DB配置选择函数 `select_or_create_db_config(saved_config)`：提示是否使用已保存配置，或引导新建
- [x] 5.4 实现删除确认函数 `confirm_drop(prefix, table_list)`：展示表名列表，用questionary confirm询问确认（默认N）
- [x] 5.5 实现操作进度输出函数 `report_progress(action, target, count, status)`，格式：`→ 清空 xxx_* 表 (N个) ✔`
- [x] 5.6 实现最终摘要输出函数 `print_summary(results)`：展示成功/跳过/失败项统计

## 6. 主流程（cli.py）

- [x] 6.1 实现 `step1_ssh_and_stop(config)` 函数：调用ui选择Profile → ssh_manager连接 → stop_service，返回ssh_client和使用的Profile
- [x] 6.2 实现 `step2_connect_db(config)` 函数：调用ui选择DB配置 → db_manager连接，返回db连接对象
- [x] 6.3 实现 `step3_clean_db(conn, database)` 函数：调用operations.run_all_operations执行清理，展示进度和摘要
- [x] 6.4 实现 `step4_start_service(ssh_client, profile, config)` 函数：检查连接存活（必要时重连） → start_service
- [x] 6.5 实现 `main()` 函数：串联4步，处理KeyboardInterrupt（Ctrl+C优雅退出），每步捕获异常并给出提示

## 7. 入口与验收

- [x] 7.1 实现 `dp_clear/__main__.py`，调用 `cli.main()`
- [x] 7.2 执行 `pip install -e .` 验证 `dp-clear` 命令可用
- [x] 7.3 手动测试：首次运行（无配置文件）完整走通4步流程
- [x] 7.4 手动测试：第二次运行验证SSH Profile和DB配置均已保存可复用
- [x] 7.5 手动测试：验证pb_*/dim_*拒绝确认时跳过删除，不影响后续步骤
- [x] 7.6 手动测试：验证log_*清空时dp_log_config_entity被正确排除
