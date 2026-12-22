"""Startup verifies every pinned asset even with a supplied MODEL_DIR."""
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import server


class ModelIntegrityTest(unittest.TestCase):
    def setUp(self):
        self.previous_model = server.MODEL
        self.previous_error = server.MODEL_ERROR
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        files = {"config.json": b"config", "tokenizer.json": b"token", "model.onnx": b"weights"}
        self.assets = {name: (len(data), hashlib.sha256(data).hexdigest()) for name, data in files.items()}
        for name, data in files.items():
            (self.folder / name).write_bytes(data)

    def tearDown(self):
        server.MODEL = self.previous_model
        server.MODEL_ERROR = self.previous_error

    def test_valid_fixture_is_passed_to_loader(self):
        with patch.object(server, "ASSETS", self.assets), patch.dict(os.environ, {"MODEL_DIR": str(self.folder)}), \
                patch.object(server, "LocalModel") as local_model:
            self.assertTrue(server.configure())
            local_model.assert_called_once_with(self.folder)
            self.assertIs(server.MODEL, local_model.return_value)
            self.assertEqual(server.MODEL_ERROR, "")

    def test_missing_asset_fails_closed_and_drops_stale_model(self):
        (self.folder / "config.json").unlink()
        server.MODEL = object()
        with patch.object(server, "ASSETS", self.assets), patch.dict(os.environ, {"MODEL_DIR": str(self.folder)}), \
                patch.object(server, "LocalModel") as local_model:
            self.assertFalse(server.configure())
            self.assertIn("config.json", server.MODEL_ERROR)
            self.assertIsNone(server.MODEL)
            local_model.assert_not_called()
            self.assertEqual(server.review("A", "study answer"), {"status": "unavailable", "noteId": None})

    def test_same_size_corruption_prevents_loading(self):
        (self.folder / "model.onnx").write_bytes(b"invalid")
        with patch.object(server, "ASSETS", self.assets), patch.dict(os.environ, {"MODEL_DIR": str(self.folder)}), \
                patch.object(server, "LocalModel") as local_model:
            self.assertFalse(server.configure())
            self.assertIn("model.onnx", server.MODEL_ERROR)
            self.assertIsNone(server.MODEL)
            local_model.assert_not_called()


if __name__ == "__main__":
    unittest.main()
