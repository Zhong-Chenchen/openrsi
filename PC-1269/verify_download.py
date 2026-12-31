#!/usr/bin/env python3
"""Exercise snapshot downloads in an isolated directory with mocked IERS bytes."""
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import download_data

CONTENT = b'example frozen official file\nsecond line\n'
SOURCE = {'name': 'fixture.dat', 'bytes': len(CONTENT),
          'sha256': hashlib.sha256(CONTENT).hexdigest(),
          'url': 'https://example.invalid/file'}


class DownloadCheck(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='pc1269-fetch-test-')
        self.directory = Path(self.temporary.name)
        self.addCleanup(self.temporary.cleanup)
        self.output = io.StringIO()

    def fetch(self, response):
        with patch.object(download_data.urllib.request, 'urlopen', return_value=io.BytesIO(response)):
            with redirect_stdout(self.output):
                download_data.obtain(SOURCE, self.directory)

    def assert_clean(self):
        self.assertEqual(sorted(p.name for p in self.directory.iterdir()), ['fixture.dat'])

    def test_exact_download(self):
        self.fetch(CONTENT)
        self.assertEqual((self.directory / 'fixture.dat').read_bytes(), CONTENT)
        self.assert_clean()

    def test_appended_download_uses_verified_prefix(self):
        self.fetch(CONTENT + b'later official records\n')
        self.assertEqual((self.directory / 'fixture.dat').read_bytes(), CONTENT)
        self.assertIn('verified', self.output.getvalue())
        self.assert_clean()

    def test_revised_or_short_source_does_not_install(self):
        for response in (b'changed' + CONTENT, CONTENT[:-1]):
            with self.subTest(response=response):
                with self.assertRaises(ValueError):
                    self.fetch(response)
                self.assertEqual(list(self.directory.iterdir()), [])

    def test_matching_existing_file_needs_no_network(self):
        (self.directory / 'fixture.dat').write_bytes(CONTENT)
        with patch.object(download_data.urllib.request, 'urlopen', side_effect=AssertionError('network used')):
            with redirect_stdout(self.output):
                download_data.obtain(SOURCE, self.directory)
        self.assert_clean()

    def test_different_existing_file_is_not_overwritten(self):
        path = self.directory / 'fixture.dat'
        path.write_bytes(b'changed by owner')
        with patch.object(download_data.urllib.request, 'urlopen', side_effect=AssertionError('network used')):
            with self.assertRaises(ValueError):
                download_data.obtain(SOURCE, self.directory)
        self.assertEqual(path.read_bytes(), b'changed by owner')
        self.assert_clean()

    def test_verify_only_missing_needs_no_network(self):
        with patch.object(download_data.urllib.request, 'urlopen', side_effect=AssertionError('network used')):
            with self.assertRaises(FileNotFoundError):
                download_data.obtain(SOURCE, self.directory, verify_only=True)
        self.assertEqual(list(self.directory.iterdir()), [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
