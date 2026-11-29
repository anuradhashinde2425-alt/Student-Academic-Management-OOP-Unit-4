"""Functional tests for AcademicSystem CRUD, marks, attendance, and reports."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.academic_system import AcademicSystem
from src.models import PostgraduateStudent, UndergraduateStudent


class TestAcademicSystem(unittest.TestCase):
    def test_crud_marks_attendance_and_reports(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            sys_app = AcademicSystem(data_dir=root / "data", reports_dir=root / "reports")

            ug = sys_app.add_student(
                "stu301",
                "Nikhil Rao",
                "Computer Science",
                marks={"OOP": 80, "DBMS": 90},
                program_type="Undergraduate",
                semester=4,
                attended_classes=18,
                total_classes=20,
            )
            pg = sys_app.add_student(
                "STU302",
                "Aditi Shah",
                "Data Science",
                marks={"ML": 88, "Stats": 90},
                program_type="Postgraduate",
                semester=2,
                attended_classes=14,
                total_classes=20,
            )
            self.assertIsInstance(ug, UndergraduateStudent)
            self.assertIsInstance(pg, PostgraduateStudent)
            self.assertEqual(sys_app.calculate_average("STU301"), 85.0)
            self.assertEqual(pg.calculate_grade(), "A+ (Distinction)")

            found = sys_app.search_student("aditi", by="name")
            self.assertEqual(len(found), 1)  # type: ignore[arg-type]

            sys_app.update_student("STU301", department="Artificial Intelligence", semester=5)
            self.assertEqual(sys_app.search_student("STU301").department, "Artificial Intelligence")  # type: ignore[union-attr]

            sys_app.enter_marks("STU301", {"OOP": 92, "DBMS": 96})
            self.assertEqual(sys_app.calculate_average("STU301"), 94.0)

            sys_app.record_attendance("STU302", present=True)
            self.assertEqual(pg.attendance.attended_classes, 15)
            self.assertEqual(pg.attendance.total_classes, 21)

            card = sys_app.display_report("STU301", save_to_file=True)
            att_rep = sys_app.generate_attendance_report(save_to_file=True)
            acad_rep = sys_app.generate_academic_report(save_to_file=True)
            self.assertIn("Nikhil Rao", card)
            self.assertIn("ATTENDANCE ELIGIBILITY REPORT", att_rep)
            self.assertIn("OBJECT-ORIENTED CLASS ACADEMIC PERFORMANCE REPORT", acad_rep)
            self.assertTrue((root / "reports" / "student_report_STU301.txt").exists())
            self.assertTrue((root / "reports" / "attendance_report.txt").exists())
            self.assertTrue((root / "reports" / "academic_report.txt").exists())

            deleted = sys_app.delete_student("STU302")
            self.assertEqual(deleted.roll_number, "STU302")
            self.assertEqual(len(sys_app.students), 1)


if __name__ == "__main__":
    unittest.main()
