import paramiko

_WORK_DIR = "/data/workspace/nova-dp"


def connect(ip: str, username: str, password: str, timeout: int = 10) -> paramiko.SSHClient:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(ip, username=username, password=password, timeout=timeout)
    except paramiko.AuthenticationException:
        raise RuntimeError(f"SSH认证失败：用户名或密码错误 ({username}@{ip})")
    except paramiko.SSHException as e:
        raise RuntimeError(f"SSH连接错误：{e}")
    except OSError as e:
        raise RuntimeError(f"无法连接到 {ip}：{e}")
    return client


def run_command(client: paramiko.SSHClient, command: str) -> tuple[int, str, str]:
    _, stdout, stderr = client.exec_command(command)
    exit_code = stdout.channel.recv_exit_status()
    return exit_code, stdout.read().decode(), stderr.read().decode()


def is_connected(client: paramiko.SSHClient) -> bool:
    try:
        transport = client.get_transport()
        return transport is not None and transport.is_active()
    except Exception:
        return False


def _run_docker_command(client: paramiko.SSHClient, sub_command: str) -> tuple[int, str, str]:
    """Try 'docker compose <sub>' first, fallback to 'docker-compose <sub>'."""
    cmd = f"cd {_WORK_DIR} && docker compose {sub_command}"
    exit_code, stdout, stderr = run_command(client, cmd)
    if exit_code != 0:
        cmd_legacy = f"cd {_WORK_DIR} && docker-compose {sub_command}"
        exit_code, stdout, stderr = run_command(client, cmd_legacy)
    return exit_code, stdout, stderr


def stop_service(client: paramiko.SSHClient) -> tuple[int, str, str]:
    return _run_docker_command(client, "down")


def start_service(client: paramiko.SSHClient) -> tuple[int, str, str]:
    return _run_docker_command(client, "up -d")
