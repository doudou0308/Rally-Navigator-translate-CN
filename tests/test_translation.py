from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import translate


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

    def test_input_as_translation_destination_does_not_modify_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "translation.json"
            original = b'[{"id":1,"content":"Add"}]'
            source.write_bytes(original)
            result = subprocess.run(
                [sys.executable, str(CLI), str(source), "-o", str(root), "-q"],
                capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(list(root.iterdir()), [source])

    def test_hard_link_to_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root / "en.json", root / "translation.json"
            source.write_bytes(b'[{"id":1,"content":"Add"}]')
            try:
                os.link(source, output)
            except OSError as error:
                self.skipTest(f"hard links unavailable: {error}")
            with self.assertRaises(ValueError):
                translate.translate_json(source, root)
            self.assertTrue(output.samefile(source))
            self.assertEqual(source.read_bytes(), b'[{"id":1,"content":"Add"}]')

    def test_failed_report_replacement_keeps_previous_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, report = root / "en.json", root / "missing.json"
            source.write_text('[]', encoding="utf-8")
            report.write_bytes(b'["previous"]')
            replace = os.replace

            def fail_on_report(src, dst):
                if Path(dst) == report.resolve():
                    raise OSError("simulated replacement failure")
                return replace(src, dst)

            args = [str(CLI), str(source), "-o", str(root / "out"),
                    "--untranslated-report", str(report), "-q"]
            with patch.object(sys, "argv", args), patch("os.replace", fail_on_report):
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(translate.main(), 1)
            self.assertEqual(report.read_bytes(), b'["previous"]')
            self.assertEqual(list(root.rglob(".translation-*.tmp")), [])

    def test_bom_input_counts_missing_entries_and_writes_plain_utf8(self):
        rows = [{"id": 1, "content": "Add"}, {"id": 2, "content": "PDF"},
                {"id": 3, "content": "Unknown\ufefflabel"}]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, report = root / "en.json", root / "missing.json"
            source.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8-sig")
            run = subprocess.run(
                [sys.executable, str(CLI), str(source), "-o", str(root),
                 "--untranslated-report", str(report)],
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                capture_output=True, check=True, encoding="utf-8",
            )
            self.assertIn("(33.3%)", run.stdout)
            self.assertIn("(66.7%)", run.stdout)
            self.assertIn("其中词典未收录: 1", run.stdout)
            output = root / "translation.json"
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")),
                             [{**rows[0], "content": "添加"}, rows[1], rows[2]])
            self.assertEqual(json.loads(report.read_text(encoding="utf-8")), [rows[2]])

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
