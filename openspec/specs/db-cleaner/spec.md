## ADDED Requirements

### Requirement: 按前缀查找表
系统SHALL通过查询 `information_schema.tables` 获取指定数据库中匹配前缀的所有表名。

#### Scenario: 查找到匹配的表
- **WHEN** 数据库中存在符合前缀的表
- **THEN** 返回完整表名列表，用于后续删除或清空操作

#### Scenario: 未找到匹配的表
- **WHEN** 数据库中不存在符合前缀的表
- **THEN** 跳过该操作，显示"未找到匹配的表，跳过"，继续下一步

### Requirement: 删除表（需确认）
系统SHALL对 `pb_*` 和 `dim_*` 前缀的表执行删除操作，删除前必须展示所有匹配表名并获得用户明确确认（默认为拒绝）。

#### Scenario: 用户确认删除pb_*表
- **WHEN** 发现pb_*表并展示表名列表，用户输入y确认
- **THEN** 依次执行 `DROP TABLE IF EXISTS <table>` 并显示进度

#### Scenario: 用户拒绝删除pb_*表
- **WHEN** 发现pb_*表并展示表名列表，用户按回车或输入n
- **THEN** 跳过pb_*表删除，继续下一步操作

#### Scenario: 用户确认删除dim_*表
- **WHEN** 发现dim_*表并展示表名列表，用户输入y确认
- **THEN** 依次执行 `DROP TABLE IF EXISTS <table>` 并显示进度

#### Scenario: 用户拒绝删除dim_*表
- **WHEN** 发现dim_*表并展示表名列表，用户按回车或输入n
- **THEN** 跳过dim_*表删除，继续下一步操作

### Requirement: 清空表数据（无需确认）
系统SHALL对以下表执行 `TRUNCATE TABLE` 操作，无需用户确认，直接执行并显示进度：
- `dwd_*` 前缀的所有表
- `dws_*` 前缀的所有表
- `temp_*` 前缀的所有表
- `log_*` 前缀的所有表（排除 `dp_log_config_entity`）
- `dp_data_record_entity`
- `dp_export_task_entity`
- `biz_collect_software_error_log_entity`
- `biz_hardware_exception_entity`

#### Scenario: 清空dwd_*表
- **WHEN** Step3执行到dwd_*清空步骤
- **THEN** 对所有dwd_*表执行TRUNCATE，显示"清空 dwd_* 表 (N个) ✔"

#### Scenario: 清空log_*表时排除dp_log_config_entity
- **WHEN** log_*匹配结果中包含dp_log_config_entity
- **THEN** 从列表中移除dp_log_config_entity，只TRUNCATE其余表；若dp_log_config_entity不存在于log_*结果中，正常执行

#### Scenario: 清空指定单表
- **WHEN** 执行dp_data_record_entity、dp_export_task_entity等指定表的清空
- **THEN** 直接TRUNCATE对应表，表不存在时跳过并提示

### Requirement: 条件更新dp_schedule_entity
系统SHALL执行以下SQL，无需用户确认：
```sql
UPDATE dp_schedule_entity
SET enable = 0, last_execute_time = 0, query_start_time = 0
WHERE code NOT IN (
  'EssModelDataProcessor',
  'EssModeEquipmentProcessor',
  'WesRbacDataProcessor',
  'WesIwmsDataProcessor'
)
```

#### Scenario: UPDATE执行成功
- **WHEN** 执行dp_schedule_entity更新SQL
- **THEN** 显示受影响的行数并标记成功

#### Scenario: dp_schedule_entity表不存在
- **WHEN** 目标表不存在导致SQL失败
- **THEN** 显示警告信息，跳过该步骤，不中断整体流程

### Requirement: 清理操作顺序
系统SHALL按以下固定顺序执行所有清理操作：
1. 删除 pb_* 表（需确认）
2. 删除 dim_* 表（需确认）
3. 清空 dwd_* 表
4. 清空 dws_* 表
5. 清空 temp_* 表
6. 清空 log_* 表（排除dp_log_config_entity）
7. 清空 dp_data_record_entity
8. 清空 dp_export_task_entity
9. 清空 biz_collect_software_error_log_entity
10. 清空 biz_hardware_exception_entity
11. 更新 dp_schedule_entity

#### Scenario: 某步骤出错时继续执行
- **WHEN** 某个清理步骤执行失败（如表不存在）
- **THEN** 记录错误信息，继续执行后续步骤，在最终摘要中汇报所有失败项
