"""CSV and Text file persistence layer using Abstract Base Classes."""

from __future__ import annotations

from abc import ABC, abstractmethod
import csv
from pathlib import Path

from src.exceptions import FilePersistenceError, ValidationError
from src.models import PostgraduateStudent, Student, UndergraduateStudent

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "reports"


class AcademicStorage(ABC):
    """Abstract repository contract defining persistence operations."""

    @abstractmethod
    def save(self, students: dict[str, Student]) -> None:
        """Persist all student, marks, and attendance records."""

    @abstractmethod
    def load(self) -> dict[str, Student]:
        """Load and reconstruct student domain objects from storage."""


class CSVFileStorage(AcademicStorage):
    """Persists student master data, subject marks, and attendance across three CSV files."""

    def __init__(self, data_dir: str | Path = DEFAULT_DATA_DIR) -> None:
        self.data_dir = Path(data_dir)
        self.students_csv = self.data_dir / "students.csv"
        self.marks_csv = self.data_dir / "marks.csv"
        self.attendance_csv = self.data_dir / "attendance.csv"

    def save(self, students: dict[str, Student]) -> None:
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            sorted_students = [students[roll] for roll in sorted(students.keys())]

            with self.students_csv.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=["roll_number", "name", "department", "program_type", "semester"],
                )
                writer.writeheader()
                for st in sorted_students:
                    writer.writerow(
                        {
                            "roll_number": st.roll_number,
                            "name": st.name,
                            "department": st.department,
                            "program_type": st.PROGRAM_TYPE,
                            "semester": st.semester,
                        }
                    )

            with self.marks_csv.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=["roll_number", "subject_code", "subject_name", "marks_obtained", "max_marks"],
                )
                writer.writeheader()
                for st in sorted_students:
                    for _, subj in sorted(st.examination.subjects.items()):
                        writer.writerow(
                            {
                                "roll_number": st.roll_number,
                                "subject_code": subj.code,
                                "subject_name": subj.name,
                                "marks_obtained": subj.marks_obtained,
                                "max_marks": subj.max_marks,
                            }
                        )

            with self.attendance_csv.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=["roll_number", "attended_classes", "total_classes", "attendance_percentage", "status"],
                )
                writer.writeheader()
                for st in sorted_students:
                    writer.writerow(
                        {
                            "roll_number": st.roll_number,
                            "attended_classes": st.attendance.attended_classes,
                            "total_classes": st.attendance.total_classes,
                            "attendance_percentage": st.attendance.calculate_percentage(),
                            "status": st.attendance.get_status(),
                        }
                    )
        except OSError as exc:
            raise FilePersistenceError(f"Failed saving CSV files to '{self.data_dir}': {exc}") from exc

    def load(self) -> dict[str, Student]:
        if not self.students_csv.exists():
            return {}

        students: dict[str, Student] = {}
        try:
            with self.students_csv.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    roll = row["roll_number"].strip().upper()
                    program_type = row.get("program_type", "Undergraduate").strip()
                    semester = int(row["semester"])
                    cls = PostgraduateStudent if program_type == "Postgraduate" else UndergraduateStudent
                    students[roll] = cls(
                        roll_number=roll,
                        name=row["name"],
                        department=row["department"],
                        semester=semester,
                    )

            if self.marks_csv.exists():
                with self.marks_csv.open("r", encoding="utf-8", newline="") as f:
                    for row in csv.DictReader(f):
                        roll = row["roll_number"].strip().upper()
                        if roll in students:
                            students[roll].examination.set_subject_mark(
                                subject_name=row["subject_name"],
                                score=float(row["marks_obtained"]),
                                code=row.get("subject_code", ""),
                                max_marks=float(row.get("max_marks", 100.0)),
                            )

            if self.attendance_csv.exists():
                with self.attendance_csv.open("r", encoding="utf-8", newline="") as f:
                    for row in csv.DictReader(f):
                        roll = row["roll_number"].strip().upper()
                        if roll in students:
                            students[roll].record_attendance(
                                int(row["attended_classes"]),
                                int(row["total_classes"]),
                            )
        except (OSError, KeyError, ValueError, ValidationError) as exc:
            raise FilePersistenceError(f"Failed loading CSV records from '{self.data_dir}': {exc}") from exc

        return students


class TextFileStorage(AcademicStorage):
    """Maintains a human-readable structured text ledger and writes text report files."""

    def __init__(self, data_dir: str | Path = DEFAULT_DATA_DIR, reports_dir: str | Path = DEFAULT_REPORTS_DIR) -> None:
        self.data_dir = Path(data_dir)
        self.reports_dir = Path(reports_dir)
        self.ledger_file = self.data_dir / "records_summary.txt"

    def save(self, students: dict[str, Student]) -> None:
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            lines = [
                "STUDENT ACADEMIC RECORDS TEXT LEDGER",
                "=" * 78,
                f"Total Records: {len(students)}",
                "-" * 78,
            ]
            for roll in sorted(students.keys()):
                st = students[roll]
                lines.append(st.get_summary())
                marks_str = ", ".join(
                    f"{subj}={score:.1f}" for subj, score in sorted(st.marks.items())
                )
                lines.append(f"    Marks: {marks_str if marks_str else 'None'}")
            lines.append("=" * 78)
            self.ledger_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        except OSError as exc:
            raise FilePersistenceError(f"Failed writing text ledger '{self.ledger_file}': {exc}") from exc

    def load(self) -> dict[str, Student]:
        """Return empty map when used standalone or validate text ledger readability."""
        if not self.ledger_file.exists():
            return {}
        try:
            _ = self.ledger_file.read_text(encoding="utf-8")
        except OSError as exc:
            raise FilePersistenceError(f"Failed reading text ledger '{self.ledger_file}': {exc}") from exc
        return {}

    def save_report(self, filename: str, content: str) -> Path:
        try:
            self.reports_dir.mkdir(parents=True, exist_ok=True)
            target = self.reports_dir / Path(filename).name
            target.write_text(content, encoding="utf-8")
            return target
        except OSError as exc:
            raise FilePersistenceError(f"Failed saving report '{filename}': {exc}") from exc
