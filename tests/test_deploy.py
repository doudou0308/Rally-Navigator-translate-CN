import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.name == "nt", "Windows deployment script")
class DeploymentTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.script = self.root / "deploy.ps1"
        shutil.copyfile(Path(__file__).resolve().parents[1] / "deploy.ps1", self.script)
        self.app = self.root / "install [test]"
        self.folder = self.app / "resources/locales/lt"
        self.folder.mkdir(parents=True)
        self.target = self.folder / "translation.json"
        self.backup = self.folder / "translation.json.lt.bak"
        self.source = self.root / "resources/locales/zh-Hans-CN/translation.json"
        self.source.parent.mkdir(parents=True)
        self.source.write_bytes(b'["v1"]')

    def deploy(self, shell="powershell.exe"):
        return subprocess.run(
            [shell, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
             "-File", str(self.script), "-RallyPath", str(self.app), "-Force"],
            capture_output=True, timeout=30,
        )

    def test_second_deploy_preserves_first_backup(self):
        self.target.write_bytes(b'["original"]')
        for label in (b'["v1"]', b'["v2"]'):
            self.source.write_bytes(label)
            result = self.deploy()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.target.read_bytes(), label)
            self.assertEqual(self.backup.read_bytes(), b'["original"]')
        self.assertEqual(set(self.folder.iterdir()), {self.target, self.backup})

    def test_failed_backup_preserves_original(self):
        self.target.write_bytes(b'["original"]')
        self.backup.mkdir()
        self.assertNotEqual(self.deploy().returncode, 0)
        self.assertEqual(self.target.read_bytes(), b'["original"]')
        self.assertEqual(set(self.folder.iterdir()), {self.target, self.backup})

    def test_missing_locale_directory_fails(self):
        self.folder.rmdir()
        self.assertNotEqual(self.deploy().returncode, 0)
        self.assertFalse(self.target.exists())

    def test_install_when_no_existing_file(self):
        result = self.deploy()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.target.read_bytes(), self.source.read_bytes())
        self.assertFalse(self.backup.exists())
