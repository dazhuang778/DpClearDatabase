import pymysql
import pymysql.cursors


def connect_db(host: str, port: int, user: str, password: str, database: str) -> pymysql.connections.Connection:
    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=10,
        )
        return conn
    except pymysql.err.OperationalError as e:
        raise RuntimeError(f"数据库连接失败：{e}")
    except pymysql.err.InternalError as e:
        raise RuntimeError(f"数据库错误：{e}")


def find_tables_by_prefix(conn: pymysql.connections.Connection, database: str, prefix: str) -> list[str]:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT TABLE_NAME FROM information_schema.tables "
            "WHERE TABLE_SCHEMA = %s AND TABLE_NAME LIKE %s",
            (database, f"{prefix}%"),
        )
        rows = cur.fetchall()
    return [row["TABLE_NAME"] for row in rows]


def drop_tables(conn: pymysql.connections.Connection, table_list: list[str]) -> list[str]:
    errors = []
    with conn.cursor() as cur:
        for table in table_list:
            try:
                cur.execute(f"DROP TABLE IF EXISTS `{table}`")
            except Exception as e:
                errors.append(f"{table}: {e}")
    conn.commit()
    return errors


def truncate_tables(conn: pymysql.connections.Connection, table_list: list[str]) -> tuple[list[str], list[str]]:
    """
    Returns (errors, skipped).
    - errors:  tables that failed due to a real database error
    - skipped: tables that do not exist (silently skipped, no exception shown)
    """
    errors = []
    skipped = []
    with conn.cursor() as cur:
        for table in table_list:
            try:
                cur.execute(f"TRUNCATE TABLE `{table}`")
            except pymysql.err.OperationalError as e:
                if e.args[0] == 1146:  # ER_NO_SUCH_TABLE
                    skipped.append(table)
                else:
                    errors.append(f"{table}: {e}")
            except pymysql.err.ProgrammingError:
                skipped.append(table)
            except Exception as e:
                errors.append(f"{table}: {e}")
    conn.commit()
    return errors, skipped


def update_schedule_entity(conn: pymysql.connections.Connection) -> tuple[int, list[str]]:
    sql = """
UPDATE dp_schedule_entity
SET enable = 0, last_execute_time = 0, query_start_time = 0
WHERE code NOT IN (
    'EssModelDataProcessor',
    'EssModeEquipmentProcessor',
    'WesRbacDataProcessor',
    'WesIwmsDataProcessor'
)
"""
    errors = []
    affected = 0
    try:
        with conn.cursor() as cur:
            affected = cur.execute(sql)
        conn.commit()
    except pymysql.err.ProgrammingError as e:
        errors.append(f"dp_schedule_entity: {e}")
    except Exception as e:
        errors.append(f"dp_schedule_entity: {e}")
    return affected, errors
