"""Persistence tests verifying CSV and Text file creation, loading, and updates."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.academic_system import AcademicSystem
from src.models import PostgraduateStudent, UndergraduateStudent


class TestStorageCSVAndTxt(unittest.TestCase):
    def test_csv_and_text_persistence_across_restarts(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            data_dir = root / "data"
            reports_dir = root / "reports"

            app1 = AcademicSystem(data_dir=data_dir, reports_dir=reports_dir)
            app1.add_student(
                "STU401",
                "Rohan Jain",
                "Computer Science",
                marks={"OOP": 84, "OS": 76},
                program_type="Undergraduate",
                semester=3,
                attended_classes=27,
                total_classes=30,
            )
            app1.add_student(
                "STU402",
                "Priya Menon",
                "Data Science",
                marks={"ML": 88, "DL": 90},
                program_type="Postgraduate",
                semester=2,
                attended_classes=29,
                total_classes=30,
            )

            self.assertTrue((data_dir / "students.csv").exists())
            self.assertTrue((data_dir / "marks.csv").exists())
            self.assertTrue((data_dir / "attendance.csv").exists())
            self.assertTrue((data_dir / "records_summary.txt").exists())

            ledger = (data_dir / "records_summary.txt").read_text(encoding="utf-8")
            self.assertIn("Rohan Jain", ledger)
            self.assertIn("Priya Menon", ledger)

            # Restart a fresh AcademicSystem instance and verify loaded subclasses, marks, and attendance.
            app2 = AcademicSystem(data_dir=data_dir, reports_dir=reports_dir)
            count = app2.load_records()
            self.assertEqual(count, 2)
            st1 = app2.search_student("STU401")
            st2 = app2.search_student("STU402")
            self.assertIsInstance(st1, UndergraduateStudent)
            self.assertIsInstance(st2, PostgraduateStudent)
            self.assertEqual(st1.calculate_average(), 80.0)
            self.assertEqual(st2.calculate_grade(), "A+ (Distinction)")
            self.assertEqual(st1.attendance.calculate_percentage(), 90.0)


if __name__ == "__main__":
    unittest.main()
