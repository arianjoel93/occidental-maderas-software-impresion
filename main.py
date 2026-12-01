import flet as ft
import os
from pathlib import Path

from occidental.flet_app import main
from occidental.logging_utils import configure_logging


if __name__ == '__main__':
    data_root = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    configure_logging(data_root / 'Occidental Maderas' / 'logs')
    if hasattr(ft, 'run'):
        ft.run(main, view=ft.AppView.FLET_APP)
    else:
        ft.app(target=main, view=ft.AppView.FLET_APP)
