"""Static (AST) checks of the Phase 3 layering, single definitions, safe loading, and no network or dumps."""

import ast
import re
import unittest
from pathlib import Path

import cv2

SRC = Path(__file__).resolve().parents[1] / "src"
DETECTION = SRC / "detection"
NUMPY_MODULES = {"yolox_decode.py", "opencv_dnn.py"}
SHARED_NAMES = {"COCO80_CLASS_NAMES", "TARGET_STATUSES", "TARGET_RULES", "EXCLUDED_CLASSES"}
NETWORK_AND_DESERIALIZER_ROOTS = {"socket", "http", "urllib", "requests", "ssl", "ftplib", "smtplib", "pickle",
                                  "marshal", "shelve", "joblib", "torch", "xmlrpc", "asyncio", "socketserver",
                                  "imaplib", "poplib", "nntplib", "telnetlib", "webbrowser", "wsgiref",
                                  "multiprocessing"}
DUMP_ATTRIBUTES = {"dumpToFile", "dumpToPbtxt", "writeTextGraph", "tofile", "save", "savez", "savez_compressed",
                   "savetxt", "dump", "memmap"}
WRITER_NAME = re.compile(r"(?i)^(imwrite|imencode|videowriter|writeopticalflow|filestorage)")
"""cv2 names that write or encode images, video or arrays (upper-case IMWRITE_/VIDEOWRITER_ constants excepted)."""
DNN_LOADER_PREFIXES = ("readNet", "readFrom", "readTensor", "readTorch")
APPS = ("src.camera_test", "src.target_selection", "src.detector_probe")


def _tree(path: Path) -> ast.AST:
    return ast.parse(path.read_text(encoding="utf-8"))


def _imports(path: Path, source: str | None = None) -> list[str]:
    """Imported module names of a file under src/; relative imports are resolved against the file's package."""
    tree = _tree(path) if source is None else ast.parse(source)
    package = path.relative_to(SRC.parent).with_suffix("").parts[:-1]
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                tail = node.module.split(".") if node.module else []
                module = ".".join([*package[: len(package) - node.level + 1], *tail])
            names.append(module)
            if module in ("src", "src.detection", "src.session"):
                names += [f"{module}.{alias.name}" for alias in node.names]
    return names


def _module_path(name: str) -> Path | None:
    relative = Path(*name.split("."))
    for candidate in (SRC.parent / relative.with_suffix(".py"), SRC.parent / relative / "__init__.py"):
        if candidate.is_file():
            return candidate
    return None


def _src_files():
    return sorted(SRC.rglob("*.py"))


def _names(tree: ast.AST) -> set[str]:
    """Attribute names, bare names and from-imported names used in a module."""
    names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {alias.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) for alias in node.names}
    return names


class LayeringTests(unittest.TestCase):
    def test_relative_imports_are_resolved(self):
        source = "from ..detection import target\nfrom . import schema\nfrom .. import ui\n"
        self.assertEqual(_imports(SRC / "session" / "summary.py", source),
                         ["src.detection", "src.detection.target", "src.session", "src.session.schema", "src", "src.ui"])
        self.assertEqual(_imports(SRC / "session" / "__init__.py", "from .event_log import SessionLog\n"),
                         ["src.session.event_log"])

    def test_src_uses_absolute_imports_only(self):
        for path in _src_files():
            relative = [node.lineno for node in ast.walk(_tree(path)) if isinstance(node, ast.ImportFrom) and node.level]
            with self.subTest(file=str(path.relative_to(SRC))):
                self.assertEqual(relative, [])

    def test_detection_schema_imports_nothing_from_src(self):
        for name in _imports(SRC / "session" / "detection_schema.py"):
            self.assertFalse(name.split(".")[0] in {"src", "cv2", "numpy"}, name)

    def test_session_never_imports_detection_or_other_packages(self):
        for path in (SRC / "session").glob("*.py"):
            for name in _imports(path):
                with self.subTest(file=path.name, module=name):
                    self.assertNotIn(name.split(".")[0], {"cv2", "numpy"})
                    self.assertFalse(name.startswith(("src.detection", "src.ui", "src.vision", "src.selection", *APPS)))

    def test_detection_imports(self):
        for path in DETECTION.glob("*.py"):
            for name in _imports(path):
                root = name.split(".")[0]
                with self.subTest(file=path.name, module=name):
                    if root == "cv2":
                        self.assertEqual(path.name, "opencv_dnn.py")
                    if root == "numpy":
                        self.assertIn(path.name, NUMPY_MODULES)
                    if root == "src":
                        self.assertTrue(name.startswith("src.detection") or name == "src.session.detection_schema", name)

    def test_importing_the_package_never_loads_cv2_or_numpy(self):
        pending, seen = ["src.detection"], set()
        while pending:
            name = pending.pop()
            path = _module_path(name)
            if path is None or name in seen:
                continue
            seen.add(name)
            for imported in _imports(path):
                with self.subTest(module=name, imports=imported):
                    self.assertNotIn(imported.split(".")[0], {"cv2", "numpy"})
                if imported.startswith("src."):
                    parts = imported.split(".")
                    pending += [".".join(parts[:i]) for i in range(1, len(parts) + 1)]
        self.assertIn("src.detection.worker", seen)
        self.assertNotIn("src.detection.opencv_dnn", seen)

    def test_other_packages_never_import_detection(self):
        for package in ("ui", "selection", "vision", "session"):
            for path in (SRC / package).glob("*.py"):
                for name in _imports(path):
                    with self.subTest(file=f"{package}/{path.name}", module=name):
                        self.assertFalse(name.startswith("src.detection"))

    def test_shared_constants_are_assigned_only_in_detection_schema(self):
        for path in _src_files():
            if path == SRC / "session" / "detection_schema.py":
                continue
            for node in ast.walk(_tree(path)):
                targets = []
                if isinstance(node, ast.Assign):
                    targets = node.targets
                elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
                    targets = [node.target]
                for target in targets:
                    for leaf in ast.walk(target):
                        with self.subTest(file=str(path.relative_to(SRC))):
                            self.assertFalse(isinstance(leaf, ast.Name) and leaf.id in SHARED_NAMES, getattr(leaf, "id", ""))


class SafeLoadingAndNoNetworkTests(unittest.TestCase):
    def test_no_network_or_deserializer_imports(self):
        for path in _src_files():
            for name in _imports(path):
                with self.subTest(file=str(path.relative_to(SRC)), module=name):
                    self.assertNotIn(name.split(".")[0], NETWORK_AND_DESERIALIZER_ROOTS)

    def test_no_model_dump_or_array_file_calls(self):
        for path in _src_files():
            tree = _tree(path)
            with self.subTest(file=str(path.relative_to(SRC))):
                self.assertEqual(_names(tree) & DUMP_ATTRIBUTES, set())
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute):
                    is_numpy = isinstance(node.value, ast.Name) and node.value.id in {"np", "numpy"}
                    with self.subTest(file=str(path.relative_to(SRC)), attribute=node.attr):
                        self.assertFalse(node.attr == "load" and is_numpy)
                if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "numpy":
                    with self.subTest(file=str(path.relative_to(SRC)), module=node.module):
                        self.assertEqual({alias.name for alias in node.names} & (DUMP_ATTRIBUTES | {"load"}), set())

    def test_no_image_video_or_file_storage_writer_names(self):
        for path in _src_files():
            with self.subTest(file=str(path.relative_to(SRC))):
                used = {name for name in _names(_tree(path)) if WRITER_NAME.match(name) and not name.isupper()}
                self.assertEqual(used, set())

    def test_writer_pattern_covers_the_installed_cv2(self):
        writers = {name for name in dir(cv2) if re.search(r"(?i)write|encode|storage", name) and not name.isupper()
                   and not name.startswith("QRCodeEncoder")}  # QR codes are generated in memory, never written
        self.assertIn("imwriteWithMetadata", writers)
        self.assertEqual({name for name in writers if not WRITER_NAME.match(name)}, {"haveImageWriter"})  # a query only

    def test_exactly_one_read_net_call_and_it_parses_bytes(self):
        dnn_names = {name for name in dir(cv2.dnn) if not name.startswith("_")}
        dnn_names |= {name for name in dir(cv2) if name.startswith("dnn_")}
        self.assertTrue({"DetectionModel", "Model", "Net_readFromModelOptimizer", "readNet"} <= dnn_names)
        calls = []
        for path in _src_files():
            for node in ast.walk(_tree(path)):
                if isinstance(node, ast.Call):
                    func = node.func
                    name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
                    if name in dnn_names or name.startswith(DNN_LOADER_PREFIXES):
                        calls.append((path.name, name, node))
        self.assertEqual([(file, name) for file, name, _ in calls], [("opencv_dnn.py", "readNetFromONNX")])
        (argument,) = calls[0][2].args
        self.assertIn("frombuffer", ast.unparse(argument))

    def test_cv2_is_imported_plainly_and_cv2_dnn_is_used_only_for_read_net_from_onnx(self):
        for path in _src_files():
            tree = _tree(path)
            from_cv2 = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "cv2"]
            aliases = [a for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names if a.name.split(".")[0] == "cv2"]
            with self.subTest(file=str(path.relative_to(SRC))):
                self.assertEqual(from_cv2, [])
                self.assertTrue(all(a.name == "cv2" and a.asname is None for a in aliases))
        tree = _tree(DETECTION / "opencv_dnn.py")
        dnn = [node for node in ast.walk(tree) if isinstance(node, ast.Attribute) and node.attr == "dnn"
               and isinstance(node.value, ast.Name) and node.value.id == "cv2"]
        used = [node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute) and node.value in dnn]
        self.assertEqual(used, ["readNetFromONNX"])
        self.assertEqual(len(dnn), 1)  # cv2.dnn is never bound to another name

    def test_only_opencv_dnn_touches_cv2_dnn(self):
        for path in _src_files():
            for node in ast.walk(_tree(path)):
                if isinstance(node, ast.Attribute) and node.attr == "dnn" and isinstance(node.value, ast.Name):
                    with self.subTest(file=str(path.relative_to(SRC))):
                        self.assertEqual(path, DETECTION / "opencv_dnn.py")

    def test_detector_module_has_no_file_reading(self):
        source = (DETECTION / "opencv_dnn.py").read_text(encoding="utf-8")
        for forbidden in ("open(", "Path(", "read_bytes", "os."):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
