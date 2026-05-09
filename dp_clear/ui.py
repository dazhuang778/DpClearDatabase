from rich.console import Console
import questionary

console = Console()

_NEW_PROFILE = "[新建配置]"
_USE_ACTION = "直接使用"
_EDIT_ACTION = "编辑此配置"


def print_step(n: int, total: int, title: str) -> None:
    console.print()
    console.rule(f"[bold cyan]STEP {n}/{total}  {title}[/bold cyan]")
    console.print()


def _input_profile_fields(current: dict | None = None) -> dict:
    """Prompt for SSH profile fields, pre-filling with current values when editing."""
    name = questionary.text(
        "配置名称（如 dev-server）：",
        default=current["name"] if current else "",
    ).ask()
    if name is None:
        raise KeyboardInterrupt
    ip = questionary.text(
        "服务器IP：",
        default=current["ip"] if current else "",
    ).ask()
    if ip is None:
        raise KeyboardInterrupt
    username = questionary.text(
        "SSH用户名：",
        default=current["username"] if current else "hairou",
    ).ask()
    if username is None:
        raise KeyboardInterrupt
    password = questionary.password(
        "SSH密码（编辑时直接回车可保留原密码）：" if current else "SSH密码："
    ).ask()
    if password is None:
        raise KeyboardInterrupt
    # Keep old password if user left blank during edit
    if not password and current:
        password = current["password"]
    return {"name": name, "ip": ip, "username": username, "password": password}


def select_or_create_ssh_profile(profiles: dict) -> dict:
    """
    Returns a profile dict: {name, ip, username, password}
    May include:
      is_new: True               — new profile, needs saving
      is_edited: True, old_name  — edited profile (handle rename in caller)
    """
    if profiles:
        choices = [_NEW_PROFILE] + list(profiles.keys())
        choice = questionary.select("选择服务器配置：", choices=choices).ask()
        if choice is None:
            raise KeyboardInterrupt

        if choice != _NEW_PROFILE:
            p = profiles[choice]
            action = questionary.select(
                f"已选择 [{choice}]  {p['username']}@{p['ip']}",
                choices=[_USE_ACTION, _EDIT_ACTION],
            ).ask()
            if action is None:
                raise KeyboardInterrupt

            if action == _USE_ACTION:
                return {"name": choice, **p}

            # Edit — pre-fill all fields with current values
            updated = _input_profile_fields(current={"name": choice, **p})
            return {**updated, "is_edited": True, "old_name": choice}

    # New profile
    fields = _input_profile_fields()
    return {**fields, "is_new": True}


def select_or_create_db_config(saved_config: dict | None) -> tuple[dict, bool]:
    """
    Returns (db_config_dict, should_save).
    db_config_dict keys: host, port, user, password, database
    """
    if saved_config:
        display = f"{saved_config['user']}@{saved_config['host']}:{saved_config['port']}/{saved_config['database']}"
        use_saved = questionary.confirm(f"检测到已保存的数据库配置 ({display})，是否使用？", default=True).ask()
        if use_saved is None:
            raise KeyboardInterrupt
        if use_saved:
            return saved_config, False

    host = questionary.text("数据库主机：").ask()
    if host is None:
        raise KeyboardInterrupt
    port_str = questionary.text("端口：", default="4406").ask()
    if port_str is None:
        raise KeyboardInterrupt
    user = questionary.text("用户名：").ask()
    if user is None:
        raise KeyboardInterrupt
    password = questionary.password("密码：").ask()
    if password is None:
        raise KeyboardInterrupt
    database = questionary.text("数据库名：", default="dp").ask()
    if database is None:
        raise KeyboardInterrupt

    cfg = {"host": host, "port": int(port_str), "user": user, "password": password, "database": database}

    should_save = questionary.confirm("保存此数据库配置？", default=True).ask()
    if should_save is None:
        raise KeyboardInterrupt
    return cfg, bool(should_save)


def confirm_drop(prefix: str, table_list: list[str]) -> bool:
    table_str = ", ".join(table_list)
    console.print(f"\n[yellow]⚠  发现 {prefix} 表 {len(table_list)} 个：[/yellow]")
    console.print(f"   [dim]{table_str}[/dim]")
    result = questionary.confirm(f"确认删除以上所有 {prefix} 表？", default=False).ask()
    if result is None:
        raise KeyboardInterrupt
    return result


def report_progress(action: str, target: str, count: int, status: str, errors: list[str]) -> None:
    if status == "not_found":
        console.print(f"  [yellow]→ {target} 表不存在，已跳过[/yellow]")
    elif status == "skipped":
        if count == 0:
            console.print(f"  [dim]→ {target} 未找到匹配的表，跳过[/dim]")
        else:
            console.print(f"  [dim]→ {target} 用户跳过[/dim]")
    elif status == "ok":
        if action == "drop":
            console.print(f"  [green]→ 删除 {target} 表 ({count}个) ✔[/green]")
        elif action == "truncate":
            console.print(f"  [green]→ 清空 {target} 表 ({count}个) ✔[/green]")
        elif action == "update":
            console.print(f"  [green]→ 更新 {target} ({count}行受影响) ✔[/green]")
    elif status == "error":
        console.print(f"  [red]→ {target} 执行出错 ✘[/red]")
        for err in errors:
            console.print(f"    [red dim]{err}[/red dim]")


def print_summary(results: dict) -> None:
    console.print()
    console.rule("[bold]清理完成摘要[/bold]")
    console.print(f"  成功：[green]{results['success']}[/green]  "
                  f"跳过：[yellow]{results['skipped']}[/yellow]  "
                  f"失败：[red]{results['failed']}[/red]  "
                  f"(共 {results['total']} 项)")
    if results["errors"]:
        console.print("\n  [red]失败详情：[/red]")
        for err in results["errors"]:
            console.print(f"    [red dim]{err}[/red dim]")
    console.print()
