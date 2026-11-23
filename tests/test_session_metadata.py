"""Tests for the allowlisted session metadata (git calls are faked; nothing is executed)."""

import re
import subprocess
import unittest
from pathlib import Path

from src.session import schema
from src.session.metadata import collect_metadata, git_check_ignored, git_info
from tests.fakes import FakeGitRunner

ROOT = Path(__file__).resolve().parents[1]


class GitInfoTests(unittest.TestCase):
    def test_clean_tree(self):
        info = git_info(ROOT, run=FakeGitRunner())
        self.assertEqual(info, {
            "git_commit": "0123456789abcdef0123456789abcdef01234567",
            "git_dirty_tracked": False,
            "git_untracked_present": False,
        })

    def test_tracked_and_untracked_changes_are_separated(self):
        cases = {" M src/a.py\n": (True, False), "?? notes.txt\n": (False, True), " M a\n?? b\n": (True, True)}
        for porcelain, expected in cases.items():
            with self.subTest(porcelain=porcelain):
                info = git_info(ROOT, run=FakeGitRunner(porcelain=porcelain))
                self.assertEqual((info["git_dirty_tracked"], info["git_untracked_present"]), expected)

    def test_non_zero_exit_gives_none(self):
        info = git_info(ROOT, run=FakeGitRunner(returncodes={"status": 128, "rev-parse": 128}))
        self.assertEqual(set(info.values()), {None})

    def test_untracked_files_are_listed_whatever_the_user_config(self):
        runner = FakeGitRunner()
        git_info(ROOT, run=runner)
        self.assertIn(["git", "--no-optional-locks", "status", "--porcelain", "--untracked-files=normal"], [c[0] for c in runner.calls])

    def test_failures_give_none(self):
        for error in (FileNotFoundError("git"), subprocess.TimeoutExpired(["git"], 2), PermissionError("x")):
            with self.subTest(error=type(error).__name__):
                info = git_info(ROOT, run=FakeGitRunner(error=error))
                self.assertEqual(set(info.values()), {None})
        self.assertIsNone(git_info(ROOT, run=FakeGitRunner(commit="not-a-hash"))["git_commit"])

    def test_calls_are_read_only_local_and_without_shell(self):
        runner = FakeGitRunner()
        git_info(ROOT, run=runner)
        git_check_ignored(ROOT, "data/sessions/x.jsonl", run=runner)
        self.assertEqual(len(runner.calls), 3)
        for args, kwargs in runner.calls:
            self.assertEqual(args[:2], ["git", "--no-optional-locks"])
            self.assertEqual(kwargs["cwd"], str(ROOT))
            self.assertIs(kwargs["shell"], False)
            self.assertEqual(kwargs["timeout"], 2)

    def test_check_ignored_mapping(self):
        for answer in (True, False, None):
            with self.subTest(answer=answer):
                self.assertIs(git_check_ignored(ROOT, "p", run=FakeGitRunner(ignored=answer)), answer)
        self.assertIsNone(git_check_ignored(ROOT, "p", run=FakeGitRunner(error=FileNotFoundError("git"))))


class CollectMetadataTests(unittest.TestCase):
    def test_allowlisted_keys_only(self):
        meta = collect_metadata(repo_root=ROOT, run=FakeGitRunner(), library_versions={"opencv": "5.1.0", "numpy": "2.5.5"})
        self.assertEqual(set(meta), {"software", "platform", "clock"})
        self.assertEqual(set(meta["software"]), {"git_commit", "git_dirty_tracked", "git_untracked_present", "python", "opencv", "numpy"})
        self.assertEqual(set(meta["platform"]), {"system", "macos_version", "machine"})
        self.assertEqual(set(meta["clock"]), {"name", "implementation", "resolution_s"})
        self.assertEqual(meta["software"]["opencv"], "5.1.0")

    def test_research_plan_version_matches_the_plan(self):
        text = (ROOT / "RESEARCH_PLAN.md").read_text(encoding="utf-8")
        match = re.search(r"^\*\*Plan version:\*\* (\S+)", text, re.MULTILINE)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), schema.RESEARCH_PLAN_VERSION)


if __name__ == "__main__":
    unittest.main()
