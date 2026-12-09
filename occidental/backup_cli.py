"""Backup and restore commands for the local Windows database."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from occidental.security import backup_database, list_backups, restore_database


def database_path() -> Path:
    data_root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    return data_root / "Occidental Maderas" / "etiquetas.sqlite3"


def main() -> int:
    parser = argparse.ArgumentParser(description="Protege o restaura la base local de Occidental de Maderas & Derivados.")
    parser.add_argument("action", choices=("backup", "list", "restore"))
    parser.add_argument("backup", nargs="?", help="Nombre o ruta del respaldo para restore")
    args = parser.parse_args()
    target = database_path()
    backup_dir = target.parent / "backups"

    if args.action == "backup":
        result = backup_database(target, backup_dir)
        if result is None:
            parser.error("No existe la base local.")
        print(result)
        return 0
    if args.action == "list":
        for item in list_backups(backup_dir):
            print(item)
        return 0
    if not args.backup:
        parser.error("Indica el respaldo que quieres restaurar.")
    selected = Path(args.backup)
    if not selected.is_absolute():
        selected = backup_dir / selected
    restore_database(selected, target, backup_dir)
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
