from typing import Callable

import pymysql.connections

from dp_clear import db_manager


def run_all_operations(
    conn: pymysql.connections.Connection,
    database: str,
    ui_callback: Callable[[str, str, int, str, list[str]], None],
    confirm_drop: Callable[[str, list[str]], bool],
) -> dict:
    """
    Execute all 11 cleanup operations in order.

    ui_callback(action, target, count, status, errors)
      action: "drop" | "truncate" | "update"
      target: display label (e.g. "pb_*")
      count:  number of tables affected
      status: "ok" | "skipped" | "error"
      errors: list of error strings

    confirm_drop(prefix, table_list) -> bool
      Called before DROP operations; returns True if user confirmed.

    Returns summary dict: {total, success, skipped, failed, errors[]}
    """
    summary = {"total": 0, "success": 0, "skipped": 0, "failed": 0, "errors": []}

    def _drop(prefix: str, label: str) -> None:
        summary["total"] += 1
        tables = db_manager.find_tables_by_prefix(conn, database, prefix)
        if not tables:
            ui_callback("drop", label, 0, "skipped", [])
            summary["skipped"] += 1
            return
        if not confirm_drop(label, tables):
            ui_callback("drop", label, len(tables), "skipped", [])
            summary["skipped"] += 1
            return
        errors = db_manager.drop_tables(conn, tables)
        if errors:
            ui_callback("drop", label, len(tables), "error", errors)
            summary["failed"] += 1
            summary["errors"].extend(errors)
        else:
            ui_callback("drop", label, len(tables), "ok", [])
            summary["success"] += 1

    def _truncate(label: str, tables: list[str]) -> None:
        summary["total"] += 1
        if not tables:
            ui_callback("truncate", label, 0, "skipped", [])
            summary["skipped"] += 1
            return
        errors, skipped = db_manager.truncate_tables(conn, tables)
        if errors:
            ui_callback("truncate", label, len(tables), "error", errors)
            summary["failed"] += 1
            summary["errors"].extend(errors)
        elif skipped and not errors:
            # 表不存在：友好提示，不算失败
            ui_callback("truncate", label, len(skipped), "not_found", skipped)
            summary["skipped"] += 1
        else:
            ui_callback("truncate", label, len(tables), "ok", [])
            summary["success"] += 1

    def _truncate_by_prefix(prefix: str, label: str, exclude: list[str] | None = None) -> None:
        tables = db_manager.find_tables_by_prefix(conn, database, prefix)
        if exclude:
            tables = [t for t in tables if t not in exclude]
        _truncate(label, tables)

    def _truncate_named(table: str) -> None:
        _truncate(table, [table])

    # 1. DROP pb_*
    _drop("pb_", "pb_*")

    # 2. DROP dim_*
    _drop("dim_", "dim_*")

    # 3. TRUNCATE dwd_*
    _truncate_by_prefix("dwd_", "dwd_*")

    # 4. TRUNCATE dws_*
    _truncate_by_prefix("dws_", "dws_*")

    # 5. TRUNCATE temp_*
    _truncate_by_prefix("temp_", "temp_*")

    # 6. TRUNCATE log_* (exclude dp_log_config_entity)
    _truncate_by_prefix("log_", "log_*", exclude=["dp_log_config_entity"])

    # 7. TRUNCATE dp_data_record_entity
    _truncate_named("dp_data_record_entity")

    # 8. TRUNCATE dp_export_task_entity
    _truncate_named("dp_export_task_entity")

    # 9. TRUNCATE biz_collect_software_error_log_entity
    _truncate_named("biz_collect_software_error_log_entity")

    # 10. TRUNCATE biz_hardware_exception_entity
    _truncate_named("biz_hardware_exception_entity")

    # 11. UPDATE dp_schedule_entity
    summary["total"] += 1
    affected, errors = db_manager.update_schedule_entity(conn)
    if errors:
        ui_callback("update", "dp_schedule_entity", 0, "error", errors)
        summary["failed"] += 1
        summary["errors"].extend(errors)
    else:
        ui_callback("update", "dp_schedule_entity", affected, "ok", [])
        summary["success"] += 1

    return summary
