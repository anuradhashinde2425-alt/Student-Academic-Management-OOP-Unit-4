"""AcademicSystem facade coordinating Student, Subject, Attendance, Examination, and Storage objects."""

from __future__ import annotations

from pathlib import Path

from src.exceptions import DuplicateRecordError, RecordNotFoundError
from src.models import (
    PostgraduateStudent,
    Reportable,
    Student,
    UndergraduateStudent,
)
from src.storage import (
    CSVFileStorage,
    DEFAULT_DATA_DIR,
    DEFAULT_REPORTS_DIR,
    TextFileStorage,
)


def render_polymorphic_reports(items: list[Reportable]) -> list[str]:
    """Demonstrate runtime polymorphism across Student, Examination, and Attendance objects."""
    return [item.display_report() for item in items]


class AcademicSystem:
    """Object-oriented controller managing student records, marks, attendance, and reporting."""

    def __init__(
        self,
        data_dir: str | Path = DEFAULT_DATA_DIR,
        reports_dir: str | Path = DEFAULT_REPORTS_DIR,
    ) -> None:
        self.csv_storage = CSVFileStorage(data_dir=data_dir)
        self.text_storage = TextFileStorage(data_dir=data_dir, reports_dir=reports_dir)
        self._students: dict[str, Student] = {}

    @property
    def students(self) -> dict[str, Student]:
        return dict(self._students)

    def load_records(self) -> int:
        """Load student, marks, and attendance CSV files into memory."""
        self._students = self.csv_storage.load()
        return len(self._students)

    def save_records(self) -> None:
        """Persist current domain objects polymorphically to both CSV and Text storage."""
        for storage_backend in (self.csv_storage, self.text_storage):
            storage_backend.save(self._students)

    def add_student(
        self,
        roll_number: str,
        name: str,
        department: str,
        marks: dict[str, float] | None = None,
        program_type: str = "Undergraduate",
        semester: int = 1,
        attended_classes: int = 0,
        total_classes: int = 0,
    ) -> Student:
        """Instantiate an Undergraduate or Postgraduate Student and register it."""
        normalized_roll = roll_number.strip().upper()
        if normalized_roll in self._students:
            raise DuplicateRecordError(f"Student with roll number '{normalized_roll}' already exists.")

        cls = PostgraduateStudent if program_type.strip().lower().startswith("post") else UndergraduateStudent
        student = cls(
            roll_number=normalized_roll,
            name=name,
            department=department,
            marks=marks,
            semester=semester,
            attended_classes=attended_classes,
            total_classes=total_classes,
        )
        self._students[student.roll_number] = student
        self.save_records()
        return student

    def search_student(self, query: str, by: str = "roll") -> Student | list[Student]:
        """Find a student by exact roll number or list of students by partial name/department."""
        mode = by.strip().lower()
        if mode == "roll":
            normalized = query.strip().upper()
            if normalized not in self._students:
                raise RecordNotFoundError(f"Student '{normalized}' not found.")
            return self._students[normalized]

        cleaned = query.strip().lower()
        if mode == "name":
            return [
                self._students[r]
                for r in sorted(self._students)
                if cleaned in self._students[r].name.lower()
            ]
        if mode == "department":
            return [
                self._students[r]
                for r in sorted(self._students)
                if cleaned in self._students[r].department.lower()
            ]
        raise ValueError(f"Unsupported search mode '{by}'.")

    def update_student(
        self,
        roll_number: str,
        name: str | None = None,
        department: str | None = None,
        semester: int | None = None,
    ) -> Student:
        student = self.search_student(roll_number, by="roll")
        assert isinstance(student, Student)
        if name is not None:
            student.name = name
        if department is not None:
            student.department = department
        if semester is not None:
            student.semester = semester
        self.save_records()
        return student

    def delete_student(self, roll_number: str) -> Student:
        normalized = roll_number.strip().upper()
        if normalized not in self._students:
            raise RecordNotFoundError(f"Cannot delete: student '{normalized}' not found.")
        removed = self._students.pop(normalized)
        self.save_records()
        return removed

    def enter_marks(self, roll_number: str, marks: dict[str, float]) -> Student:
        student = self.search_student(roll_number, by="roll")
        assert isinstance(student, Student)
        student.marks = marks
        self.save_records()
        return student

    def record_attendance(
        self,
        roll_number: str,
        attended_classes: int | None = None,
        total_classes: int | None = None,
        present: bool | None = None,
    ) -> Student:
        student = self.search_student(roll_number, by="roll")
        assert isinstance(student, Student)
        if present is not None:
            student.attendance.mark_session(present)
        elif attended_classes is not None and total_classes is not None:
            student.record_attendance(attended_classes, total_classes)
        else:
            raise ValueError("Provide either (attended_classes, total_classes) or present=True/False.")
        self.save_records()
        return student

    def calculate_average(self, roll_number: str) -> float:
        student = self.search_student(roll_number, by="roll")
        assert isinstance(student, Student)
        return student.calculate_average()

    def display_report(self, roll_number: str, save_to_file: bool = True) -> str:
        student = self.search_student(roll_number, by="roll")
        assert isinstance(student, Student)
        report = student.display_report()
        if save_to_file:
            self.text_storage.save_report(f"student_report_{student.roll_number}.txt", report)
        return report

    def generate_attendance_report(self, save_to_file: bool = True) -> str:
        if not self._students:
            raise RecordNotFoundError("No student records available for attendance report.")
        lines = [
            "=" * 74,
            "                    ATTENDANCE ELIGIBILITY REPORT",
            "=" * 74,
            f"{'Roll No':<10} {'Name':<22} {'Program':<14} {'Att/Total':>10} {'Rate%':>8} {'Status':>10}",
            "-" * 74,
        ]
        for roll in sorted(self._students):
            st = self._students[roll]
            att = st.attendance
            lines.append(
                f"{st.roll_number:<10} {st.name[:21]:<22} {st.PROGRAM_TYPE:<14} "
                f"{att.attended_classes:>4}/{att.total_classes:<5} "
                f"{att.calculate_percentage():>7.2f}% {att.get_status():>10}"
            )
        lines.append("=" * 74)
        report = "\n".join(lines) + "\n"
        if save_to_file:
            self.text_storage.save_report("attendance_report.txt", report)
        return report

    def generate_academic_report(self, save_to_file: bool = True) -> str:
        if not self._students:
            raise RecordNotFoundError("No student records available for academic report.")
        scored = [st for st in self._students.values() if st.marks]
        if not scored:
            raise RecordNotFoundError("No marks entered for any student.")

        averages = [st.calculate_average() for st in scored]
        class_avg = round(sum(averages) / len(averages), 2)
        ranked = sorted(scored, key=lambda st: (-st.calculate_average(), st.roll_number))
        lines = [
            "=" * 78,
            "             OBJECT-ORIENTED CLASS ACADEMIC PERFORMANCE REPORT",
            "=" * 78,
            f"Total Students : {len(self._students)} | Evaluated: {len(scored)} | Class Average: {class_avg:.2f}%",
            f"Top Performer  : {ranked[0].name} ({ranked[0].roll_number}) - {ranked[0].calculate_average():.2f}%",
            "-" * 78,
            f"{'Rank':<5} {'Roll No':<10} {'Name':<20} {'Program':<14} {'Avg%':>7} {'Grade':<16}",
            "-" * 78,
        ]
        for idx, st in enumerate(ranked, start=1):
            lines.append(
                f"{idx:<5} {st.roll_number:<10} {st.name[:19]:<20} {st.PROGRAM_TYPE:<14} "
                f"{st.calculate_average():>7.2f} {st.calculate_grade():<16}"
            )
        lines.append("=" * 78)
        report = "\n".join(lines) + "\n"
        if save_to_file:
            self.text_storage.save_report("academic_report.txt", report)
        return report
