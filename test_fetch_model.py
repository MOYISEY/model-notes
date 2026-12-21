"""Regression checks for transfers. Never use network or model files."""
from hashlib import sha256
from http.client import IncompleteRead
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import fetch_model


class ModelDownloadTest(unittest.TestCase):
    name = "tokenizer.json"
    payload = b"working fixture"
    size = len(payload)
    digest = sha256(payload).hexdigest()

    def setUp(self):
        self.scratch = TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.folder = Path(self.scratch.name)
        self.destination = self.folder / self.name

    def download(self, open_url):
        return fetch_model.fetch(self.folder, self.name, self.size, self.digest, open_url)

    def responses(self, *items):
        queue = iter(items)
        calls = []
        def open_url(url, timeout):
            calls.append((url, timeout))
            result = next(queue)
            if isinstance(result, Exception):
                raise result
            return BytesIO(result)
        return open_url, calls

    def test_short_response_never_becomes_the_model(self):
        transfer, calls = self.responses(b"short", b"short", b"short")
        with self.assertRaisesRegex(RuntimeError, "no verified download after 3 attempts"):
            self.download(transfer)
        self.assertEqual(len(calls), 3)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_same_size_corruption_rejected_and_retried(self):
        transfer, calls = self.responses(b"x" * self.size, self.payload)
        self.assertEqual(self.download(transfer), "downloaded and verified")
        self.assertEqual(self.destination.read_bytes(), self.payload)
        self.assertEqual(list(self.folder.iterdir()), [self.destination])
        self.assertEqual(len(calls), 2)

    def test_retries_incomplete_http_read_and_replaces_corrupt_cache(self):
        self.destination.write_bytes(b"x" * self.size)
        transfer, calls = self.responses(IncompleteRead(b"short", self.size), self.payload)
        self.assertEqual(self.download(transfer), "downloaded and verified")
        self.assertEqual(self.destination.read_bytes(), self.payload)
        self.assertEqual(len(calls), 2)

    def test_valid_cached_file_does_not_use_network(self):
        self.destination.write_bytes(self.payload)
        transfer, calls = self.responses()
        self.assertEqual(self.download(transfer), "already verified")
        self.assertEqual(calls, [])

    def test_overlong_response_is_not_installed(self):
        body = self.payload + b"unexpected"
        transfer, calls = self.responses(body, body, body)
        with self.assertRaisesRegex(RuntimeError, "exceeded the expected"):
            self.download(transfer)
        self.assertFalse(self.destination.exists())
        self.assertEqual(list(self.folder.iterdir()), [])
        self.assertEqual(len(calls), 3)

    def test_exhausted_retry_leaves_previous_file_untouched(self):
        previous = b"previous bytes"
        self.destination.write_bytes(previous)
        transfer, calls = self.responses(OSError("offline"), b"short", TimeoutError("timeout"))
        with self.assertRaisesRegex(RuntimeError, "no verified download after 3 attempts"):
            self.download(transfer)
        self.assertEqual(self.destination.read_bytes(), previous)
        self.assertEqual(list(self.folder.iterdir()), [self.destination])
        self.assertEqual(len(calls), 3)
