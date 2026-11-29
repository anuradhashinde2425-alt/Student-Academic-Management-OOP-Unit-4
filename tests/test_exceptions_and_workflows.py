"""Exception handling and CLI workflow tests for the OOP Academic System."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.academic_system import AcademicSystem
from src.cli import run_cli
from src.exceptions import (
    DuplicateRecordError,
    FilePersistenceError,
    InvalidAttendanceError,
    InvalidMarksError,
    RecordNotFoundError,
    ValidationError,
)


class ScriptedInput:
    def __init__(self, values: list[str]) -> None:
        self._iter = iter(values)

    def __call__(self, prompt: str = "") -> str:
        print(prompt, end="")
        try:
            val = next(self._iter)
        except StopIteration as exc:
            raise EOFError from exc
        print(val)
        return val


class TestExceptionsAndWorkflows(unittest.TestCase):
    def test_domain_exceptions(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            app = AcademicSystem(data_dir=Path(tmpdir) / "data", reports_dir=Path(tmpdir) / "reports")
            with self.assertRaises(ValidationError):
                app.add_student("X", "Valid Name", "CS")

            app.add_student("STU500", "Valid Name", "CS", marks={"OOP": 80}, attended_classes=10, total_classes=10)
            with self.assertRaises(DuplicateRecordError):
                app.add_student("STU500", "Other Name", "CS")
            with self.assertRaises(InvalidMarksError):
                app.enter_marks("STU500", {"OOP": 105})
            with self.assertRaises(InvalidAttendanceError):
                app.record_attendance("STU500", attended_classes=15, total_classes=10)
            with self.assertRaises(RecordNotFoundError):
                app.search_student("STU999")
            with self.assertRaises(RecordNotFoundError):
                app.delete_student("STU999")

    def test_corrupt_csv_raises_file_persistence_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir) / "data"
            data_dir.mkdir()
            (data_dir / "students.csv").write_text("bad_col\n123\n", encoding="utf-8")
            app = AcademicSystem(data_dir=data_dir, reports_dir=Path(tmpdir) / "reports")
            with self.assertRaises(FilePersistenceError):
                app.load_records()

    def test_cli_user_workflow_and_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            data_dir = root / "data"
            reports_dir = root / "reports"

            inputs = [
                "99",  # invalid menu choice
                "1",
                "STU601",
                "Kiran Deshmukh",
                "Computer Science",
                "Postgraduate",
                "2",
                "",
                "86",
                "88",
                "84",
                "90",
                "87",
                "56",
                "60",
                "7",   # display student report card
                "STU601",
                "10",  # polymorphism view
                "STU601",
                "8",   # attendance report
                "9",   # academic report
                "0",
            ]
            buf = io.StringIO()
            with redirect_stdout(buf):
                run_cli(data_dir=data_dir, reports_dir=reports_dir, input_fn=ScriptedInput(inputs))
            output = buf.getvalue()
            self.assertIn("[ERROR] Invalid option '99'", output)
            self.assertIn("Postgraduate Student", output)
            self.assertIn("Polymorphic Reportable Outputs", output)
            self.assertTrue((reports_dir / "student_report_STU601.txt").exists())


if __name__ == "__main__":
    unittest.main()
