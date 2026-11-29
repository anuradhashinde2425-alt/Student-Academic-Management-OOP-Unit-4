"""Unit tests verifying Encapsulation, Inheritance, Polymorphism, and Abstraction."""

from __future__ import annotations

import unittest

from src.academic_system import render_polymorphic_reports
from src.exceptions import InvalidAttendanceError, InvalidMarksError
from src.models import (
    Attendance,
    Examination,
    Person,
    PostgraduateStudent,
    Reportable,
    Student,
    Subject,
    UndergraduateStudent,
)
from src.storage import AcademicStorage, CSVFileStorage, TextFileStorage


class TestOOPPillars(unittest.TestCase):
    def test_abstraction_cannot_instantiate_abc_directly(self) -> None:
        with self.assertRaises(TypeError):
            Person("STU1", "Test Name", "CS")  # type: ignore[abstract]
        with self.assertRaises(TypeError):
            Reportable()  # type: ignore[abstract]
        with self.assertRaises(TypeError):
            AcademicStorage()  # type: ignore[abstract]

    def test_encapsulation_property_validation(self) -> None:
        subj = Subject("Python", 85)
        self.assertEqual(subj.marks_obtained, 85.0)
        with self.assertRaises(InvalidMarksError):
            subj.marks_obtained = 120.0
        with self.assertRaises(InvalidMarksError):
            subj.marks_obtained = -5.0

        att = Attendance("STU10", 15, 20)
        with self.assertRaises(InvalidAttendanceError):
            att.set_counts(25, 20)

    def test_inheritance_and_polymorphic_grading(self) -> None:
        ug = UndergraduateStudent(
            "STU01",
            "Asha Rao",
            "Computer Science",
            marks={"Math": 45, "Python": 47},
        )
        pg = PostgraduateStudent(
            "STU02",
            "Karan Verma",
            "Data Science",
            marks={"Math": 45, "Python": 47},
        )
        self.assertIsInstance(ug, Student)
        self.assertIsInstance(ug, Person)
        self.assertIsInstance(pg, Student)

        self.assertEqual(ug.get_role(), "Undergraduate Student")
        self.assertEqual(pg.get_role(), "Postgraduate Student")
        # Polymorphic grade & pass threshold difference (46% passes UG as D, fails PG as F)
        self.assertEqual(ug.calculate_grade(), "D")
        self.assertEqual(ug.result_status(), "PASS")
        self.assertEqual(pg.calculate_grade(), "F")
        self.assertEqual(pg.result_status(), "FAIL")

    def test_polymorphic_reportable_dispatch(self) -> None:
        st = UndergraduateStudent(
            "STU03",
            "Maya Iyer",
            "IT",
            marks={"OOP": 88, "DBMS": 92},
            attended_classes=18,
            total_classes=20,
        )
        outputs = render_polymorphic_reports([st, st.examination, st.attendance])
        self.assertEqual(len(outputs), 3)
        self.assertIn("STUDENT ACADEMIC REPORT", outputs[0])
        self.assertIn("Examination Report", outputs[1])
        self.assertIn("Attendance [STU03]", outputs[2])

    def test_storage_subclasses_implement_abstract_contract(self) -> None:
        self.assertTrue(issubclass(CSVFileStorage, AcademicStorage))
        self.assertTrue(issubclass(TextFileStorage, AcademicStorage))


if __name__ == "__main__":
    unittest.main()
