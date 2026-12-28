from __future__ import annotations

from pathlib import Path
import shutil
import sys
import tempfile
import unittest


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

from build_release import build_release
from validate_release_artifact import ReleaseValidationError


class ReleaseLineEndingTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / PLUGIN_ROOT.name
        shutil.copytree(
            PLUGIN_ROOT, self.root, ignore=shutil.ignore_patterns("dist", "__pycache__")
        )
        self.launcher = self.root / "hooks" / "run_runtime.sh"

    def test_checked_out_launcher_uses_lf(self) -> None:
        self.assertNotIn(b"\r", self.launcher.read_bytes())

    def test_lf_launcher_builds(self) -> None:
        self.launcher.write_bytes(self.launcher.read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(2, build_release(self.root)["reproducible_builds"])

    def test_crlf_launcher_is_rejected_without_publishing_an_archive(self) -> None:
        data = self.launcher.read_bytes().replace(b"\r\n", b"\n")
        self.launcher.write_bytes(data.replace(b"\n", b"\r\n"))
        with self.assertRaisesRegex(ReleaseValidationError, "LF line endings"):
            build_release(self.root)
        self.assertEqual([], list(self.root.glob("dist/*.zip")))


if __name__ == "__main__":
    unittest.main()
