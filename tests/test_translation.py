import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "translate.py"


class TranslationTest(unittest.TestCase):
    def test_output_and_missing_entries(self):
        rows = [{"id": 1, "content": "Add", "layout": {"width": 20}},
                {"id": 2, "content": "New upstream label", "context": "dialog"},
                {"id": 3, "content": "Add Class"}]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, report = root / "en.json", root / "missing.json"
            source.write_text(json.dumps(rows), encoding="utf-8")
            args = [sys.executable, str(CLI), str(source), "-o", str(root), "-q"]
            subprocess.run(args, check=True)
            self.assertFalse(report.exists())
            subprocess.run(args + ["--untranslated-report", str(report)], check=True)
            result = json.loads((root / "translation.json").read_text(encoding="utf-8"))
            self.assertEqual(result, [{**rows[0], "content": "添加"}, rows[1],
                                      {**rows[2], "content": "添加组别"}])
            self.assertEqual(json.loads(report.read_text(encoding="utf-8")), [rows[1]])
            for path in (source, root / "translation.json"):
                before = path.read_bytes()
                run = subprocess.run(args + ["--untranslated-report", str(path)],
                                     capture_output=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertEqual(path.read_bytes(), before)

    def test_stats_succeed_on_legacy_console(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "en.json"
            source.write_text(json.dumps([{"id": "🌍", "content": "New"}]), encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(CLI), str(source), "-o", str(root)],
                env={**os.environ, "PYTHONIOENCODING": "gbk:strict"},
                capture_output=True, check=True,
            )
            self.assertIn("完成", run.stdout.decode("gbk"))
            output = json.loads((root / "translation.json").read_text(encoding="utf-8"))
            self.assertEqual(output[0]["id"], "🌍")
