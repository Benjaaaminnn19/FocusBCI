"""Hardware-free tests for read_verified_model: synthetic bytes in temporary folders, a synthetic ModelSpec.

No real model file and no real git are used; the git check is an injected fake.
"""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src.detection import model_file
from src.detection.model_file import ModelFileError, ModelHashMismatchError, read_verified_model
from src.detection.result import DetectorError
from tests.fakes import synthetic_model_spec

SECRET = "Fake Person Camera"
DATA = b"synthetic model bytes, not a model\n" * 64
NAME = "synthetic_model.onnx"
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC


class Checker:
    def __init__(self, answer=True):
        self.answer = answer
        self.asked = []

    def __call__(self, rel_path):
        self.asked.append(rel_path)
        return self.answer


class ModelFileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / SECRET
        self.models = self.root / "models"
        self.models.mkdir(parents=True)
        self.spec = synthetic_model_spec(DATA, file_name=NAME)
        self.specs = {NAME: self.spec}
        self.messages = []

    def write(self, relative: str, data: bytes = DATA) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def read(self, arg=f"models/{NAME}", checker=None, specs=None):
        return read_verified_model(arg, repo_root=self.root, spec_by_name=self.specs if specs is None else specs,
                                   check_ignored=checker or Checker())

    def refused(self, error=ModelFileError, **kwargs) -> str:
        with self.assertRaises(error) as caught:
            self.read(**kwargs)
        message = str(caught.exception)
        self.messages.append(message)
        return message

    def tearDown(self):
        for message in self.messages:
            for forbidden in ("/Users/", SECRET, str(self.root), tempfile.gettempdir()):
                self.assertNotIn(forbidden, message)

    def test_success_returns_exactly_the_hashed_bytes(self):
        self.write(f"models/{NAME}")
        checker = Checker()
        verified = self.read(checker=checker)
        self.assertIs(type(verified.data), bytes)
        self.assertEqual(verified.data, DATA)
        self.assertIs(verified.spec, self.spec)
        self.assertEqual(verified.display_path, f"models/{NAME}")
        self.assertEqual(checker.asked, [f"models/{NAME}"])
        self.assertNotIn("synthetic model bytes", repr(verified))
        self.assertEqual(self.read(arg=f"./models/{NAME}").data, DATA)

    def test_missing_file_and_directory(self):
        self.assertIn("does not exist", self.refused())
        (self.models / NAME).mkdir()
        self.assertIn("not a regular file", self.refused())

    def test_symlinked_file_is_refused(self):
        target = self.write("models/real.bin")
        (self.models / NAME).symlink_to(target)
        self.assertIn("symbolic link", self.refused())

    def test_symlinked_models_folder_is_refused(self):
        self.models.rmdir()
        self.write(f"elsewhere/{NAME}")
        self.models.symlink_to(self.root / "elsewhere", target_is_directory=True)
        self.assertIn("symbolic link", self.refused())

    def test_models_must_be_a_folder(self):
        self.models.rmdir()
        self.models.write_bytes(b"")
        self.refused()

    def test_paths_outside_models_are_refused(self):
        self.write(f"models/{NAME}")
        self.write(f"models/sub/{NAME}")
        self.write(NAME)
        with tempfile.TemporaryDirectory() as other:
            outside = Path(other) / "models" / NAME
            outside.parent.mkdir()
            outside.write_bytes(DATA)
            for arg in (f"models/../models/{NAME}", f"../{SECRET}/models/{NAME}", f"models\\..\\{NAME}",
                        f"models/sub/{NAME}", NAME, str(outside), "", "models/x\x00.onnx"):
                with self.subTest(arg=arg):
                    self.refused(arg=arg)

    def test_git_check_must_return_true(self):
        self.write(f"models/{NAME}")
        self.assertIn("is not git-ignored", self.refused(checker=Checker(False)))
        for answer in (None, 1, "yes", object()):
            with self.subTest(answer=answer):
                self.assertIn("Could not verify", self.refused(checker=Checker(answer)))

    def test_unregistered_name_is_refused(self):
        self.write("models/other_model.onnx")
        message = self.refused(arg="models/other_model.onnx")
        self.assertIn("not registered", message)
        self.assertNotIn("other_model", message)
        mismatched = {NAME: synthetic_model_spec(DATA, file_name="different.onnx")}
        self.write(f"models/{NAME}")
        self.refused(specs=mismatched)

    def test_size_mismatch_is_reported_without_reading(self):
        self.write(f"models/{NAME}", DATA + b"x")
        with mock.patch.object(model_file.os, "read", side_effect=AssertionError("read called")) as reader:
            message = self.refused()
        reader.assert_not_called()
        self.assertIn(f"{len(DATA) + 1} bytes, expected {len(DATA)}", message)
        self.assertIn("NOT read", message)

    def test_hash_mismatch_names_both_hashes_and_loads_nothing(self):
        tampered = bytes([DATA[0] ^ 1]) + DATA[1:]
        self.write(f"models/{NAME}", tampered)
        with self.assertRaises(ModelHashMismatchError) as caught:
            self.read()
        error = caught.exception
        self.messages.append(str(error))
        self.assertEqual(error.expected, self.spec.sha256)
        self.assertNotEqual(error.actual, error.expected)
        for text in (error.expected, error.actual, "NOT loaded", "download again only from the official source"):
            self.assertIn(text, str(error))

    def test_file_shrinking_while_read_is_refused(self):
        self.write(f"models/{NAME}")
        real_read = os.read
        with mock.patch.object(model_file.os, "read", side_effect=lambda fd, n: real_read(fd, min(n, 10)) if n > 100 else b""):
            self.assertIn("changed size", self.refused())

    def test_opened_read_only_without_following_links(self):
        self.write(f"models/{NAME}")
        real_open, opened = os.open, []

        def recording_open(path, flags, *args, **kwargs):
            opened.append((str(path), flags))
            return real_open(path, flags, *args, **kwargs)

        with mock.patch.object(model_file.os, "open", recording_open):
            self.read()
        self.assertEqual(len(opened), 1)
        path, flags = opened[0]
        self.assertTrue(path.endswith(f"models{os.sep}{NAME}"))
        self.assertEqual(flags & _WRITE_FLAGS, 0)
        self.assertTrue(flags & os.O_NOFOLLOW)

    def test_errors_are_detector_errors(self):
        self.assertTrue(issubclass(ModelHashMismatchError, ModelFileError))
        self.assertTrue(issubclass(ModelFileError, DetectorError))


if __name__ == "__main__":
    unittest.main()
