"""Hardware-free tests for the level-3a detector probe: synthetic model bytes, a fake detector, no model file.

The probe runs a real BackgroundDetection worker here, timed with a lock-protected fake clock and a
no-op sleep, so nothing waits and no value depends on this machine. A guard fails any attempt to
open a file for writing while the probe runs.
"""

import ast
import builtins
import hashlib
import io
import os
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import cv2

from src import detector_probe as probe
from src.detection.result import ModelLoadError
from src.detection.worker import BackgroundDetection
from tests.fakes import FakeDetector, FakeGitRunner, LockedClock, make_detection, synthetic_model_spec

SRC = Path(__file__).resolve().parents[1] / "src"
DATA = b"synthetic bytes for the probe test; not a model"
SPEC = synthetic_model_spec(DATA)
ARG = f"models/{SPEC.file_name}"


class ProbeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".git").mkdir()
        (self.root / "models").mkdir()
        (self.root / "models" / SPEC.file_name).write_bytes(DATA)
        self.factory_calls = []

    def run_probe(self, argv=(), *, detector=None, factory_error=None, git=None, data=None):
        if data is not None:
            (self.root / "models" / SPEC.file_name).write_bytes(data)

        def factory(spec, model_bytes):
            self.factory_calls.append(model_bytes)
            if factory_error is not None:
                raise factory_error
            return detector or FakeDetector([(make_detection(),)] * 1000)

        real_os_open, real_open = os.open, builtins.open

        def guarded_os_open(path, flags, *args, **kwargs):
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND):
                raise AssertionError(f"the probe tried to write {path}")
            return real_os_open(path, flags, *args, **kwargs)

        def guarded_open(file, mode="r", *args, **kwargs):
            if any(flag in mode for flag in "wax+"):
                raise AssertionError(f"the probe tried to write {file}")
            return real_open(file, mode, *args, **kwargs)

        def no_window_or_camera(*args, **kwargs):
            raise AssertionError("the probe tried to use a window or a camera")

        out, err = io.StringIO(), io.StringIO()
        before = threading.active_count()
        with mock.patch("os.open", guarded_os_open), mock.patch("builtins.open", guarded_open), \
                mock.patch.multiple(cv2, imshow=no_window_or_camera, namedWindow=no_window_or_camera,
                                    VideoCapture=no_window_or_camera), \
                redirect_stdout(out), redirect_stderr(err):
            code = probe.main(
                ["--model", ARG, "--iterations", "3", "--ticks", "4", "--width", "64", "--height", "48", *argv],
                repo_root=self.root, clock=LockedClock(), sleep=lambda seconds: None, git_runner=git or FakeGitRunner(),
                models={SPEC.file_name: SPEC}, detector_factory=factory,
            )
        self.assertEqual(threading.active_count(), before)  # the worker was joined
        return code, out.getvalue(), err.getvalue()

    def test_success_prints_descriptive_series_only(self):
        detector = FakeDetector([(make_detection(),)] * 1000)
        code, out, err = self.run_probe(detector=detector)
        self.assertEqual(code, probe.EXIT_OK, err)
        self.assertEqual(self.factory_calls, [DATA])  # parsed from exactly the verified bytes
        self.assertIn(f"Model: {ARG} verified: {len(DATA)} bytes, SHA-256 {hashlib.sha256(DATA).hexdigest()}", out)
        self.assertIn("zeros: detect() time incl. pre- and post-processing: n=3", out)
        self.assertIn("pattern: detect() time incl. pre- and post-processing: n=3", out)
        self.assertIn("no worker thread yet: n=4", out)
        self.assertIn("worker busy: n=4", out)
        self.assertIn("detections returned in total: 3 (synthetic input; no meaning)", out)
        self.assertIn("Runtime: fake_detector; num_threads None (read from OpenCV); engine None", out)
        self.assertIn("not queried from OpenCV", out)
        self.assertNotIn("as reported", out)
        self.assertIn("raw output dtype not reported (decoded as float32)", out)  # FakeDetector has no forward pass
        self.assertNotIn("floating point", out)
        self.assertIn("Peak resident set size", out)
        self.assertIn("not camera frames", out)
        self.assertNotIn(str(self.root), out + err)
        self.assertNotIn("/Users/", out + err)
        self.assertNotIn("cup", out)  # labels are never printed
        self.assertGreaterEqual(detector.calls, 6)
        self.assertTrue(all(ref() is None for ref in detector.frame_refs))  # no frame copy is kept

    def test_prints_the_raw_output_dtype_the_detector_saw(self):
        detector = FakeDetector([(make_detection(),)] * 1000)
        detector.last_output_dtype = "float16"
        code, out, err = self.run_probe(detector=detector)
        self.assertEqual(code, probe.EXIT_OK, err)
        self.assertIn("raw output dtype float16 (decoded as float32)", out)

    def test_bad_model_exits_6_without_loading(self):
        for name, kwargs in (("hash", {"data": bytes(len(DATA))}), ("size", {"data": DATA + b"x"}),
                             ("not ignored", {"git": FakeGitRunner(ignored=False)}),
                             ("unknown", {"git": FakeGitRunner(ignored=None)})):
            with self.subTest(case=name):
                self.factory_calls = []
                code, out, err = self.run_probe(**kwargs)
                self.assertEqual(code, probe.EXIT_DETECTOR_ERROR)
                self.assertIn("[detector error]", err)
                self.assertEqual(self.factory_calls, [])
                self.assertNotIn("detect() time", out)

    def test_load_and_worker_errors_exit_6(self):
        code, _, err = self.run_probe(factory_error=ModelLoadError("OpenCV could not parse the verified model bytes."))
        self.assertEqual(code, probe.EXIT_DETECTOR_ERROR)
        self.assertIn("could not parse", err)
        code, _, err = self.run_probe(detector=FakeDetector(error=ValueError("Fake Person Camera /Users/x")))
        self.assertEqual(code, probe.EXIT_DETECTOR_ERROR)
        self.assertIn("ValueError", err)
        self.assertNotIn("Fake Person Camera", err)

    def test_ctrl_c(self):
        code, out, _ = self.run_probe(factory_error=KeyboardInterrupt())
        self.assertEqual(code, probe.EXIT_INTERRUPTED)
        self.assertIn("Interrupted", out)

    def test_ctrl_c_right_after_the_runner_is_created_leaves_no_thread(self):
        made = []

        def interrupted_runner(detector, clock):
            runner = BackgroundDetection(detector, clock)
            made.append(runner)
            self.addCleanup(runner.close)
            raise KeyboardInterrupt  # a SIGINT handled after the constructor returned, before the probe stores it

        with mock.patch.object(probe, "BackgroundDetection", interrupted_runner):
            code, out, _ = self.run_probe()  # also asserts that no thread is left
        self.assertEqual(code, probe.EXIT_INTERRUPTED)
        self.assertIn("Interrupted", out)
        self.assertFalse(made[0].is_alive())

    def test_synthetic_frames_are_fixed_numeric_inputs(self):
        frames = probe.synthetic_frames(64, 48)
        self.assertEqual(set(frames), {"zeros", "pattern"})
        self.assertTrue(all(f.shape == (48, 64, 3) and f.dtype.name == "uint8" for f in frames.values()))
        self.assertEqual(int(frames["zeros"].sum()), 0)
        self.assertTrue((probe.synthetic_frames(64, 48)["pattern"] == frames["pattern"]).all())

    def test_probe_imports_no_camera_window_or_session_writer(self):
        tree = ast.parse((SRC / "detector_probe.py").read_text(encoding="utf-8"))
        modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        modules |= {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
        self.assertFalse(any(m.startswith(("src.vision", "src.ui.window", "src.ui.overlay", "src.session.event_log"))
                             for m in modules))
        names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
        self.assertFalse(names & {"imshow", "namedWindow", "VideoCapture", "waitKey", "waitKeyEx"})


if __name__ == "__main__":
    unittest.main()
