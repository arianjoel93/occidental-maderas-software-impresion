import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from occidental.updater import (
    ReleaseInfo,
    UpdateError,
    check_for_update,
    download_verified_installer,
    expected_checksum,
    installer_command,
    is_newer_version,
    parse_release,
)


class Response:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self):
        return self.body


class UpdaterTest(unittest.TestCase):
    def test_version_comparison(self):
        self.assertTrue(is_newer_version('1.1.0', '1.0.9'))
        self.assertFalse(is_newer_version('1.0.9', '1.0.9'))
        self.assertTrue(is_newer_version('v2.0.0', '1.9.9'))

    def test_release_requires_installer_and_checksums(self):
        payload = {'tag_name': 'v1.1.0', 'assets': [], 'html_url': 'https://github.com/example/release'}
        with self.assertRaises(UpdateError):
            parse_release(payload, current='1.0.9')

    def test_release_download_is_hash_and_signature_checked(self):
        installer_bytes = b'fake signed installer'
        checksum = hashlib.sha256(installer_bytes).hexdigest()
        release = ReleaseInfo(
            version='1.1.0',
            installer_name='Control_Impresion_Accidental_Maderas_Setup.exe',
            installer_url='https://downloads.example/installer.exe',
            checksums_url='https://downloads.example/SHA256SUMS.txt',
            release_url='https://github.com/example/release',
        )

        def opener(request, timeout):
            if request.full_url.endswith('SHA256SUMS.txt'):
                return Response(f'{checksum} *{release.installer_name}\n'.encode())
            return Response(installer_bytes)

        with TemporaryDirectory() as directory:
            path = download_verified_installer(
                release,
                Path(directory),
                opener=opener,
                signature_checker=lambda candidate: candidate.exists(),
            )
            self.assertEqual(path.read_bytes(), installer_bytes)

    def test_release_download_rejects_wrong_hash(self):
        release = ReleaseInfo('1.1.0', 'setup.exe', 'https://example/setup.exe', 'https://example/SHA256SUMS.txt', '')

        def opener(request, timeout):
            return Response(b'wrong' if request.full_url.endswith('.exe') else b'00' * 32 + b' *setup.exe\n')

        with TemporaryDirectory() as directory, self.assertRaisesRegex(UpdateError, 'SHA-256'):
            download_verified_installer(release, Path(directory), opener=opener, signature_checker=lambda _: True)

    def test_installer_command_is_silent(self):
        command = installer_command(Path('setup.exe'))
        self.assertEqual(command[1:], ['/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART'])

    def test_check_for_update_uses_release_payload(self):
        payload = {
            'tag_name': 'v1.1.0',
            'html_url': 'https://github.com/example/release',
            'assets': [
                {'name': 'Control_Setup.exe', 'browser_download_url': 'https://example/setup.exe'},
                {'name': 'SHA256SUMS.txt', 'browser_download_url': 'https://example/SHA256SUMS.txt'},
            ],
        }

        def opener(request, timeout):
            return Response(__import__('json').dumps(payload).encode())

        result = check_for_update(api_url='https://api.example/latest', current='1.0.9', opener=opener)
        self.assertEqual(result.version, '1.1.0')


