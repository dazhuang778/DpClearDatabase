import sys

from rich.console import Console

from dp_clear import config, ssh_manager, db_manager, operations, ui

console = Console()


def step1_ssh_and_stop(cfg: dict) -> tuple:
    """Returns (ssh_client, profile_dict)."""
    ui.print_step(1, 4, "SSH & 停止服务")
    profiles = config.get_ssh_profiles()

    profile = ui.select_or_create_ssh_profile(profiles)

    if profile.get("is_new"):
        config.save_ssh_profile(
            profile["name"], profile["ip"], profile["username"], profile["password"]
        )
        console.print(f"  [green]✔ 已保存配置 '{profile['name']}'[/green]")
    elif profile.get("is_edited"):
        old_name = profile["old_name"]
        if old_name != profile["name"]:
            config.delete_ssh_profile(old_name)
        config.save_ssh_profile(
            profile["name"], profile["ip"], profile["username"], profile["password"]
        )
        console.print(f"  [green]✔ 配置已更新 '{profile['name']}'[/green]")

    console.print(f"  正在连接 {profile['username']}@{profile['ip']} ...")
    try:
        client = ssh_manager.connect(profile["ip"], profile["username"], profile["password"])
    except RuntimeError as e:
        console.print(f"  [red]✘ {e}[/red]")
        retry = __import__("questionary").confirm("是否重试？", default=True).ask()
        if retry:
            return step1_ssh_and_stop(cfg)
        raise SystemExit(1)

    console.print("  [green]✔ SSH连接成功[/green]")
    console.print("  正在停止 nova-dp 服务 ...")
    exit_code, stdout, stderr = ssh_manager.stop_service(client)
    output = (stdout + stderr).strip()
    if output:
        console.print(f"  [dim]{output}[/dim]")
    if exit_code != 0:
        console.print(f"  [yellow]⚠ docker-compose down 返回 exit code {exit_code}，请确认服务状态[/yellow]")
        proceed = __import__("questionary").confirm("是否继续？", default=True).ask()
        if not proceed:
            raise SystemExit(1)
    else:
        console.print("  [green]✔ 服务已停止[/green]")

    return client, profile


def step2_connect_db(cfg: dict) -> tuple:
    """Returns (conn, db_cfg_dict)."""
    ui.print_step(2, 4, "连接数据库")
    saved = config.get_db_config()

    db_cfg, should_save = ui.select_or_create_db_config(saved)

    console.print(f"  正在连接数据库 {db_cfg['user']}@{db_cfg['host']}:{db_cfg['port']} ...")
    try:
        conn = db_manager.connect_db(
            db_cfg["host"], db_cfg["port"], db_cfg["user"], db_cfg["password"], db_cfg["database"]
        )
    except RuntimeError as e:
        console.print(f"  [red]✘ {e}[/red]")
        retry = __import__("questionary").confirm("是否修改配置重试？", default=True).ask()
        if retry:
            return step2_connect_db(cfg)
        raise SystemExit(1)

    if should_save:
        config.save_db_config(
            db_cfg["host"], db_cfg["port"], db_cfg["user"], db_cfg["password"], db_cfg["database"]
        )
        console.print("  [green]✔ 数据库配置已保存[/green]")

    console.print("  [green]✔ 数据库连接成功[/green]")
    return conn, db_cfg


def step3_clean_db(conn, db_cfg: dict) -> None:
    ui.print_step(3, 4, "清理数据库")
    database = db_cfg["database"]

    results = operations.run_all_operations(
        conn,
        database,
        ui_callback=ui.report_progress,
        confirm_drop=ui.confirm_drop,
    )
    ui.print_summary(results)


def step4_start_service(ssh_client, profile: dict, cfg: dict) -> None:
    ui.print_step(4, 4, "启动服务")

    if not ssh_manager.is_connected(ssh_client):
        console.print("  SSH连接已断开，正在重新连接 ...")
        try:
            ssh_client = ssh_manager.connect(profile["ip"], profile["username"], profile["password"])
            console.print("  [green]✔ 重新连接成功[/green]")
        except RuntimeError as e:
            console.print(f"  [red]✘ 重新连接失败：{e}[/red]")
            raise SystemExit(1)

    console.print("  正在启动 nova-dp 服务 ...")
    exit_code, stdout, stderr = ssh_manager.start_service(ssh_client)
    output = (stdout + stderr).strip()
    if output:
        console.print(f"  [dim]{output}[/dim]")
    if exit_code != 0:
        console.print(f"  [yellow]⚠ docker-compose up -d 返回 exit code {exit_code}，请手动确认服务状态[/yellow]")
    else:
        console.print("  [green]✔ 服务已启动[/green]")

    ssh_client.close()


def main() -> None:
    console.print("\n[bold cyan]╔══════════════════════════════════╗[/bold cyan]")
    console.print("[bold cyan]║   DP 数据库一键清理工具 v1.0.0   ║[/bold cyan]")
    console.print("[bold cyan]╚══════════════════════════════════╝[/bold cyan]")

    cfg = {}
    ssh_client = None
    profile = None

    try:
        ssh_client, profile = step1_ssh_and_stop(cfg)
        conn, db_cfg = step2_connect_db(cfg)
        step3_clean_db(conn, db_cfg)
        conn.close()
        step4_start_service(ssh_client, profile, cfg)

        console.print("\n[bold green]✔ 全部完成！[/bold green]\n")

    except KeyboardInterrupt:
        console.print("\n\n[yellow]操作已取消[/yellow]\n")
        if ssh_client:
            try:
                ssh_client.close()
            except Exception:
                pass
        sys.exit(0)
    except SystemExit:
        raise
    except Exception as e:
        console.print(f"\n[red]发生未预期的错误：{e}[/red]\n")
        sys.exit(1)
