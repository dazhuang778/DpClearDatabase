import json
import os
import socket
import uuid
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import base64

_CONFIG_DIR = Path.home() / ".dp_clear"
_CONFIG_FILE = _CONFIG_DIR / "config.enc"
_SALT = b"dp_clear_salt_v1"


def _derive_key() -> bytes:
    machine_id = f"{uuid.getnode()}:{socket.gethostname()}".encode()
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=_SALT,
        iterations=480000,
    )
    return base64.urlsafe_b64encode(kdf.derive(machine_id))


def _get_fernet() -> Fernet:
    return Fernet(_derive_key())


def load_config() -> dict:
    if not _CONFIG_FILE.exists():
        return {"ssh_profiles": {}, "db_profiles": {}}
    try:
        raw = _CONFIG_FILE.read_bytes()
        decrypted = _get_fernet().decrypt(raw)
        return json.loads(decrypted.decode())
    except (InvalidToken, json.JSONDecodeError):
        return {"ssh_profiles": {}, "db_profiles": {}}


def save_config(data: dict) -> None:
    _CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    encrypted = _get_fernet().encrypt(json.dumps(data).encode())
    _CONFIG_FILE.write_bytes(encrypted)


# SSH Profile helpers

def get_ssh_profiles() -> dict:
    return load_config().get("ssh_profiles", {})


def save_ssh_profile(name: str, ip: str, username: str, password: str) -> None:
    config = load_config()
    config.setdefault("ssh_profiles", {})[name] = {
        "ip": ip,
        "username": username,
        "password": password,
    }
    save_config(config)


def delete_ssh_profile(name: str) -> None:
    config = load_config()
    config.setdefault("ssh_profiles", {}).pop(name, None)
    save_config(config)


# DB config helpers

def get_db_config() -> dict | None:
    cfg = load_config().get("db_profiles", {})
    return cfg.get("default")


def save_db_config(host: str, port: int, user: str, password: str, database: str) -> None:
    config = load_config()
    config.setdefault("db_profiles", {})["default"] = {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "database": database,
    }
    save_config(config)
