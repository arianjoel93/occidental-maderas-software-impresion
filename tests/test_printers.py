import sys
import types
import unittest
from unittest.mock import patch

from occidental.printers import ethernet_target, is_ethernet_target, submit, test_ethernet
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


class EthernetPrinterTest(unittest.TestCase):
    def test_ethernet_target_validates_and_normalizes_configuration(self):
        target = ethernet_target(' 192.168.1.40 ', '9100')
        self.assertEqual(target, 'ETHERNET:192.168.1.40:9100')
        self.assertTrue(is_ethernet_target(target))
        with self.assertRaises(ValueError):
            ethernet_target('not-an-ip', 9100)
        with self.assertRaises(ValueError):
            ethernet_target('192.168.1.40', 70000)

    def test_ethernet_submit_sends_raw_payload(self):
        calls = []

        class Connection:
            def __enter__(self):
                calls.append('open')
                return self

            def __exit__(self, *_):
                calls.append('close')

            def sendall(self, payload):
                calls.append(payload)

        with patch('occidental.printers.socket.create_connection', return_value=Connection()) as connect:
            result = submit('ETHERNET:192.168.1.40:9100', b'PRINT 1\n')
        connect.assert_called_once_with(('192.168.1.40', 9100), timeout=10)
        self.assertEqual(result, '192.168.1.40:9100')
        self.assertEqual(calls, ['open', b'PRINT 1\n', 'close'])

    def test_ethernet_connection_check_uses_configured_port(self):
        with patch('occidental.printers.socket.create_connection') as connect:
            self.assertEqual(test_ethernet('192.168.1.40', 9101), 'ETHERNET:192.168.1.40:9101')
        connect.assert_called_once_with(('192.168.1.40', 9101), timeout=5)
