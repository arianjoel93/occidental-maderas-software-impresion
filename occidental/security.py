"""Windows data protection and verified SQLite backups."""

from __future__ import annotations

from datetime import datetime, timezone
import logging
import os
from pathlib import Path
import sqlite3
import tempfile
import time


logger = logging.getLogger(__name__)
package_logger = logging.getLogger("occidental")
if not any(isinstance(handler, logging.NullHandler) for handler in package_logger.handlers):
    package_logger.addHandler(logging.NullHandler())
BACKUP_MAGIC = b"OM-DPAPI-1\0"
BACKUP_SUFFIX = ".sqlite3.dpapi"
BACKUP_INTERVAL_SECONDS = 24 * 60 * 60


class BackupError(RuntimeError):
    """Raised when a protected backup cannot be created or restored."""


def _database_uri(path: Path) -> str:
    return f"{path.resolve().as_uri()}?mode=ro"


def _check_integrity(path: Path) -> None:
    database = None
    try:
        database = sqlite3.connect(_database_uri(path), uri=True)
        result = database.execute("PRAGMA integrity_check").fetchone()
    except sqlite3.Error as error:
        raise BackupError(f"No se pudo comprobar la base de datos: {error}") from error
    finally:
        if database is not None:
            database.close()
    if result != ("ok",):
        raise BackupError(f"La base de datos no pasó integrity_check: {result!r}")


def _protect_bytes(data: bytes) -> bytes:
    if os.name != "nt":
        raise BackupError("Los respaldos protegidos requieren Windows DPAPI.")
    try:
        import win32crypt

        encrypted = win32crypt.CryptProtectData(
            data,
            "Occidental de Maderas & Derivados SQLite backup",
            None,
            None,
            None,
            0,
        )
    except Exception as error:
        raise BackupError(f"No se pudo proteger el respaldo con Windows DPAPI: {error}") from error
    return BACKUP_MAGIC + encrypted


def _unprotect_bytes(data: bytes) -> bytes:
    if not data.startswith(BACKUP_MAGIC):
        raise BackupError("El respaldo no tiene el formato protegido esperado.")
    if os.name != "nt":
        raise BackupError("Los respaldos protegidos requieren Windows DPAPI.")
    try:
        import win32crypt

        _, clear = win32crypt.CryptUnprotectData(data[len(BACKUP_MAGIC):], None, None, None, 0)
        return clear
    except Exception as error:
        raise BackupError(f"No se pudo descifrar el respaldo con Windows DPAPI: {error}") from error


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
        delete=False,
    )
    temporary = Path(handle.name)
    try:
        with handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _apply_windows_acl(path: Path) -> None:
    """Restrict the database directory/file to the user, SYSTEM and administrators."""

    if os.name != "nt" or not path.exists():
        return
    data_root = (Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
                 / "Occidental Maderas").resolve()
    try:
        path.resolve().relative_to(data_root)
    except ValueError:
        # Test fixtures and explicitly chosen export folders should not have their
        # inherited ACLs changed by a unit test or a backup helper.
        return
    try:
        import ntsecuritycon
        import win32api
        import win32security

        user_sid, _, _ = win32security.LookupAccountName(None, win32api.GetUserName())
        system_sid = win32security.ConvertStringSidToSid("S-1-5-18")
        administrators_sid = win32security.ConvertStringSidToSid("S-1-5-32-544")
        dacl = win32security.ACL()
        for sid in (user_sid, system_sid, administrators_sid):
            dacl.AddAccessAllowedAce(win32security.ACL_REVISION, ntsecuritycon.FILE_ALL_ACCESS, sid)
        win32security.SetNamedSecurityInfo(
            str(path),
            win32security.SE_FILE_OBJECT,
            win32security.DACL_SECURITY_INFORMATION
            | win32security.PROTECTED_DACL_SECURITY_INFORMATION,
            None,
            None,
            dacl,
            None,
        )
    except Exception:
        logger.exception("Could not apply the Windows ACL to %s", path)


def protect_database_path(path: Path) -> None:
    """Create the storage directory and apply the strongest available local protection."""

    path = Path(path)
    if path.exists() and path.is_file():
        if os.name != "nt":
            path.chmod(0o600)
        _apply_windows_acl(path)
        return
    path.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        path.chmod(0o700)
    _apply_windows_acl(path)


def list_backups(backup_dir: Path) -> list[Path]:
    return sorted(
        backup_dir.glob(f"*{BACKUP_SUFFIX}"),
        key=lambda item: item.stat().st_mtime,
        reverse=True,
    )


def backup_database(database_path: Path, backup_dir: Path | None = None, *, keep: int = 7,
                    now: datetime | None = None) -> Path | None:
    """Create an integrity-checked, DPAPI-protected snapshot of a SQLite database."""

    database_path = Path(database_path)
    if not database_path.exists():
        return None
    backup_dir = backup_dir or database_path.parent / "backups"
    protect_database_path(backup_dir)
    _check_integrity(database_path)
    stamp = (now or datetime.now(timezone.utc)).astimezone().strftime("%Y%m%d-%H%M%S")
    destination = backup_dir / f"etiquetas-{stamp}{BACKUP_SUFFIX}"

    with tempfile.TemporaryDirectory(dir=backup_dir) as temporary_dir:
        snapshot = Path(temporary_dir) / "snapshot.sqlite3"
        try:
            source = sqlite3.connect(database_path)
            target = sqlite3.connect(snapshot)
            try:
                source.backup(target)
            finally:
                target.close()
                source.close()
            _check_integrity(snapshot)
            _atomic_write(destination, _protect_bytes(snapshot.read_bytes()))
        except (OSError, sqlite3.Error) as error:
            raise BackupError(f"No se pudo crear el respaldo: {error}") from error

    _apply_windows_acl(destination)
    for old_backup in list_backups(backup_dir)[keep:]:
        old_backup.unlink(missing_ok=True)
    logger.info("Protected SQLite backup created: %s", destination.name)
    return destination


def maybe_backup_database(database_path: Path, backup_dir: Path | None = None) -> Path | None:
    backup_dir = backup_dir or database_path.parent / "backups"
    backups = list_backups(backup_dir) if backup_dir.exists() else []
    if backups and time.time() - backups[0].stat().st_mtime < BACKUP_INTERVAL_SECONDS:
        return backups[0]
    return backup_database(database_path, backup_dir)


def restore_database(backup_path: Path, database_path: Path, backup_dir: Path | None = None) -> Path:
    """Restore one protected backup after validating it and preserving the current database."""

    backup_path = Path(backup_path)
    database_path = Path(database_path)
    if not backup_path.exists():
        raise BackupError("El respaldo seleccionado no existe.")
    clear = _unprotect_bytes(backup_path.read_bytes())
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=database_path.parent, suffix=".restore", delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(clear)
    try:
        _check_integrity(temporary)
        if database_path.exists():
            backup_database(database_path, backup_dir)
        os.replace(temporary, database_path)
        _apply_windows_acl(database_path)
    finally:
        temporary.unlink(missing_ok=True)
    logger.warning("SQLite database restored from protected backup: %s", backup_path.name)
    return database_path
