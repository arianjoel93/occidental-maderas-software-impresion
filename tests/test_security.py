import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from occidental.labels import Item, LabelStore
from occidental.security import backup_database, restore_database


@unittest.skipUnless(os.name == 'nt', 'Windows DPAPI is required for protected backup tests')
class ProtectedBackupTest(unittest.TestCase):
    def test_backup_and_restore_round_trip(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / 'etiquetas.sqlite3'
            backup_dir = root / 'backups'
            store = LabelStore(database)
            store.import_products([Item('A', 'Pino', 'Natural')])
            backup = backup_database(database, backup_dir)
            self.assertIsNotNone(backup)
            store.update_product('A', 'A', 'Cedro', 'Actualizado')
            self.assertEqual(store.products()[0].name, 'Cedro')
            restore_database(backup, database, backup_dir)
            self.assertEqual(LabelStore(database).products()[0].name, 'Pino')
