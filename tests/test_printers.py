import sys
import types
import unittest
from unittest.mock import patch

from occidental.printers import submit
from occidental.raw_printing import print_raw


class RawPrinterTest(unittest.TestCase):
    def test_raw_job_is_closed_after_complete_write(self):
        calls = []
        module = types.SimpleNamespace(
            OpenPrinter=lambda name: calls.append(('open', name)) or 'HANDLE',
            StartDocPrinter=lambda handle, level, document: calls.append(('doc', document)) or 42,
            StartPagePrinter=lambda handle: calls.append(('page-start', handle)),
            WritePrinter=lambda handle, payload: calls.append(('write', payload)) or len(payload),
            EndPagePrinter=lambda handle: calls.append(('page-end', handle)),
            EndDocPrinter=lambda handle: calls.append(('doc-end', handle)),
            ClosePrinter=lambda handle: calls.append(('close', handle)),
        )
        with patch.dict(sys.modules, {'win32print': module}):
            self.assertEqual(print_raw('Zebra', b'^XA^XZ', 'Test'), 42)
        self.assertEqual(calls[-1], ('close', 'HANDLE'))
        self.assertIn(('write', b'^XA^XZ'), calls)


class WindowsQueuePrinterTest(unittest.TestCase):
    def test_submit_delegates_to_windows_raw_queue_without_network_socket(self):
        with patch('occidental.printers.print_raw', return_value=42) as raw:
            self.assertEqual(submit('Zebra USB', b'^XA^XZ'), 42)
        raw.assert_called_once_with('Zebra USB', b'^XA^XZ', 'Occidental de Maderas & Derivados · Etiquetas')
