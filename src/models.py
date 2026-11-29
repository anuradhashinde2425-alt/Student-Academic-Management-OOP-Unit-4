"""Object-Oriented domain models demonstrating Encapsulation, Inheritance, Polymorphism, and Abstraction."""

from __future__ import annotations

from abc import ABC, abstractmethod
import math
import re

from src.exceptions import InvalidAttendanceError, InvalidMarksError, ValidationError

ROLL_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9_-]{1,19}$")
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,79}$")
DEPT_PATTERN = re.compile(r"^[A-Za-z][A-Za-z &.-]{1,59}$")


class Reportable(ABC):
    """Abstract interface implemented by any entity capable of rendering a report."""

    @abstractmethod
    def display_report(self) -> str:
        """Return a formatted textual report representation of this object."""


class Person(ABC):
    """Abstract base class defining shared identity attributes and encapsulation rules."""

    def __init__(self, roll_number: str, name: str, department: str) -> None:
        self._roll_number = self._validate_roll(roll_number)
        self.name = name
        self.department = department

    @staticmethod
    def _validate_roll(value: str) -> str:
        if not isinstance(value, str):
            raise ValidationError("Roll number must be a string.")
        cleaned = value.strip().upper()
        if not ROLL_PATTERN.match(cleaned):
            raise ValidationError("Roll number must be 2-20 characters (letters, digits, '-' or '_').")
        return cleaned

    @property
    def roll_number(self) -> str:
        return self._roll_number

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str):
            raise ValidationError("Name must be a string.")
        cleaned = " ".join(value.strip().split())
        if not NAME_PATTERN.match(cleaned):
            raise ValidationError("Name must be 2-80 valid alphabetic characters.")
        self._name = cleaned

    @property
    def department(self) -> str:
        return self._department

    @department.setter
    def department(self, value: str) -> None:
        if not isinstance(value, str):
            raise ValidationError("Department must be a string.")
        cleaned = " ".join(value.strip().split())
        if not DEPT_PATTERN.match(cleaned):
            raise ValidationError("Department must be 2-60 valid alphabetic characters.")
        self._department = cleaned

    @abstractmethod
    def get_role(self) -> str:
        """Return academic program or institutional role label."""

    @abstractmethod
    def get_summary(self) -> str:
        """Return concise single-line summary string."""


class Subject:
    """Represents a single academic subject and its encapsulated assessment mark."""

    def __init__(self, name: str, marks_obtained: float, code: str = "", max_marks: float = 100.0) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("Subject name must be a non-empty string.")
        self._name = " ".join(name.strip().split())
        self._code = code.strip().upper() if code.strip() else self._derive_code(self._name)
        self._max_marks = self._validate_max_marks(max_marks)
        self.marks_obtained = marks_obtained

    @staticmethod
    def _derive_code(name: str) -> str:
        letters = "".join(word[0] for word in name.split() if word).upper()
        return f"SUB-{letters[:4]}" if letters else "SUB-GEN"

    @staticmethod
    def _validate_max_marks(value: float) -> float:
        if isinstance(value, bool):
            raise InvalidMarksError("Maximum marks cannot be boolean.")
        try:
            numeric = float(value)
        except (TypeError, ValueError) as exc:
            raise InvalidMarksError("Maximum marks must be a positive number.") from exc
        if not math.isfinite(numeric) or numeric <= 0:
            raise InvalidMarksError("Maximum marks must be greater than 0.")
        return round(numeric, 2)

    @property
    def name(self) -> str:
        return self._name

    @property
    def code(self) -> str:
        return self._code

    @property
    def max_marks(self) -> float:
        return self._max_marks

    @property
    def marks_obtained(self) -> float:
        return self._marks_obtained

    @marks_obtained.setter
    def marks_obtained(self, value: float) -> None:
        if isinstance(value, bool):
            raise InvalidMarksError(f"Invalid mark for {self._name}: boolean not allowed.")
        try:
            numeric = float(value)
        except (TypeError, ValueError) as exc:
            raise InvalidMarksError(f"Invalid mark for {self._name}: '{value}' is not numeric.") from exc
        if not math.isfinite(numeric):
            raise InvalidMarksError(f"Invalid mark for {self._name}: value must be finite.")
        if numeric < 0.0 or numeric > self._max_marks:
            raise InvalidMarksError(
                f"Invalid mark for {self._name}: {numeric} outside [0, {self._max_marks}]."
            )
        self._marks_obtained = round(numeric, 2)

    def percentage(self) -> float:
        return round((self._marks_obtained / self._max_marks) * 100.0, 2)

    def is_passed(self, pass_percentage: float = 40.0) -> bool:
        return self.percentage() >= pass_percentage


class Attendance(Reportable):
    """Encapsulates student attendance counts, session marking, and eligibility reporting."""

    def __init__(self, roll_number: str, attended_classes: int = 0, total_classes: int = 0) -> None:
        self._roll_number = roll_number
        self._attended_classes = 0
        self._total_classes = 0
        self.set_counts(attended_classes, total_classes)

    def set_counts(self, attended_classes: int, total_classes: int) -> None:
        if isinstance(attended_classes, bool) or isinstance(total_classes, bool):
            raise InvalidAttendanceError("Attendance values cannot be booleans.")
        try:
            if isinstance(attended_classes, float) and not attended_classes.is_integer():
                raise InvalidAttendanceError("Attended classes must be a whole integer.")
            if isinstance(total_classes, float) and not total_classes.is_integer():
                raise InvalidAttendanceError("Total classes must be a whole integer.")
            attended = int(attended_classes)
            total = int(total_classes)
        except (TypeError, ValueError) as exc:
            raise InvalidAttendanceError("Attendance values must be integers.") from exc

        if attended < 0 or total < 0:
            raise InvalidAttendanceError("Attendance counts cannot be negative.")
        if attended > total:
            raise InvalidAttendanceError(
                f"Attended classes ({attended}) cannot exceed total classes ({total})."
            )
        self._attended_classes = attended
        self._total_classes = total

    @property
    def attended_classes(self) -> int:
        return self._attended_classes

    @property
    def total_classes(self) -> int:
        return self._total_classes

    def mark_session(self, present: bool) -> None:
        """Record a single class session as attended (True) or absent (False)."""
        if not isinstance(present, bool):
            raise InvalidAttendanceError("Session presence must be a boolean.")
        self._total_classes += 1
        if present:
            self._attended_classes += 1

    def calculate_percentage(self) -> float:
        if self._total_classes == 0:
            return 0.0
        return round((self._attended_classes / self._total_classes) * 100.0, 2)

    def get_status(self) -> str:
        pct = self.calculate_percentage()
        if pct >= 75.0:
            return "Eligible"
        if pct >= 65.0:
            return "Warning"
        return "Shortage"

    def display_report(self) -> str:
        pct = self.calculate_percentage()
        return (
            f"Attendance [{self._roll_number}]: "
            f"{self._attended_classes}/{self._total_classes} ({pct:.2f}% - {self.get_status()})"
        )


class Examination(Reportable):
    """Composes Subject objects to manage marks, averages, and examination results."""

    def __init__(self, roll_number: str, exam_name: str = "Semester Assessment") -> None:
        self._roll_number = roll_number
        self.exam_name = exam_name
        self._subjects: dict[str, Subject] = {}

    @property
    def subjects(self) -> dict[str, Subject]:
        return dict(self._subjects)

    def set_subject_mark(self, subject_name: str, score: float, code: str = "", max_marks: float = 100.0) -> Subject:
        subj = Subject(name=subject_name, marks_obtained=score, code=code, max_marks=max_marks)
        self._subjects[subj.name] = subj
        return subj

    def set_marks_bulk(self, marks: dict[str, float]) -> None:
        if not isinstance(marks, dict) or len(marks) == 0:
            raise InvalidMarksError("Marks must be a non-empty dictionary of subject -> score.")
        validated: dict[str, Subject] = {}
        for subj_name, score in marks.items():
            subj = Subject(name=subj_name, marks_obtained=score)
            validated[subj.name] = subj
        self._subjects = validated

    def marks_dict(self) -> dict[str, float]:
        return {name: subj.marks_obtained for name, subj in self._subjects.items()}

    def total_marks(self) -> float:
        return round(sum(subj.marks_obtained for subj in self._subjects.values()), 2)

    def calculate_average(self) -> float:
        if not self._subjects:
            raise InvalidMarksError("Cannot compute average with no recorded subjects.")
        percentages = [subj.percentage() for subj in self._subjects.values()]
        return round(sum(percentages) / len(percentages), 2)

    def all_subjects_passed(self, pass_threshold: float = 40.0) -> bool:
        if not self._subjects:
            return False
        return all(subj.is_passed(pass_threshold) for subj in self._subjects.values())

    def display_report(self) -> str:
        lines = [f"Examination Report ({self.exam_name}) - Roll: {self._roll_number}"]
        for idx, (_, subj) in enumerate(sorted(self._subjects.items()), start=1):
            lines.append(
                f"  {idx}. {subj.code:<10} {subj.name:<28} {subj.marks_obtained:>6.2f}/{subj.max_marks:.0f}"
            )
        lines.append(f"  Average: {self.calculate_average():.2f}%")
        return "\n".join(lines)


class Student(Person, Reportable):
    """Concrete Student domain class combining Person identity with Examination & Attendance composition."""

    PASS_THRESHOLD: float = 40.0
    PROGRAM_TYPE: str = "Undergraduate"

    def __init__(
        self,
        roll_number: str,
        name: str,
        department: str,
        marks: dict[str, float] | None = None,
        semester: int = 1,
        attended_classes: int = 0,
        total_classes: int = 0,
    ) -> None:
        super().__init__(roll_number=roll_number, name=name, department=department)
        self.semester = semester
        self._examination = Examination(self.roll_number)
        self._attendance = Attendance(self.roll_number, attended_classes, total_classes)
        if marks:
            self._examination.set_marks_bulk(marks)

    @property
    def semester(self) -> int:
        return self._semester

    @semester.setter
    def semester(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValidationError("Semester must be an integer between 1 and 8.")
        if value < 1 or value > 8:
            raise ValidationError("Semester must be between 1 and 8.")
        self._semester = value

    @property
    def marks(self) -> dict[str, float]:
        return self._examination.marks_dict()

    @marks.setter
    def marks(self, value: dict[str, float]) -> None:
        self._examination.set_marks_bulk(value)

    @property
    def examination(self) -> Examination:
        return self._examination

    @property
    def attendance(self) -> Attendance:
        return self._attendance

    def get_role(self) -> str:
        return f"{self.PROGRAM_TYPE} Student"

    def update_mark(self, subject_name: str, score: float, code: str = "") -> None:
        self._examination.set_subject_mark(subject_name, score, code=code)

    def record_attendance(self, attended_classes: int, total_classes: int) -> None:
        self._attendance.set_counts(attended_classes, total_classes)

    def calculate_average(self) -> float:
        return self._examination.calculate_average()

    def calculate_grade(self) -> str:
        avg = self.calculate_average()
        if avg >= 90.0:
            return "A+"
        if avg >= 80.0:
            return "A"
        if avg >= 70.0:
            return "B+"
        if avg >= 60.0:
            return "B"
        if avg >= 50.0:
            return "C"
        if avg >= self.PASS_THRESHOLD:
            return "D"
        return "F"

    def result_status(self) -> str:
        return "PASS" if self._examination.all_subjects_passed(self.PASS_THRESHOLD) else "FAIL"

    def get_summary(self) -> str:
        avg = self.calculate_average() if self.marks else 0.0
        grade = self.calculate_grade() if self.marks else "N/A"
        att_pct = self._attendance.calculate_percentage()
        return (
            f"{self.roll_number} | {self.name} | {self.department} | "
            f"{self.PROGRAM_TYPE} (Sem {self.semester}) | Avg: {avg:.2f}% ({grade}) | "
            f"Attendance: {att_pct:.2f}% ({self._attendance.get_status()})"
        )

    def display_report(self) -> str:
        lines = [
            "=" * 70,
            f"           STUDENT ACADEMIC REPORT ({self.get_role().upper()})",
            "=" * 70,
            f"Roll Number : {self.roll_number}",
            f"Name        : {self.name}",
            f"Department  : {self.department}",
            f"Program     : {self.PROGRAM_TYPE} (Semester {self.semester})",
            "-" * 70,
            f"{'#':<4} {'Code':<10} {'Subject':<28} {'Score':>8} {'Max':>6} {'Status':>10}",
            "-" * 72,
        ]
        subjects = self._examination.subjects
        for idx, (_, subj) in enumerate(sorted(subjects.items()), start=1):
            status = "PASS" if subj.is_passed(self.PASS_THRESHOLD) else "FAIL"
            lines.append(
                f"{idx:<4} {subj.code:<10} {subj.name:<28} {subj.marks_obtained:>8.2f} "
                f"{subj.max_marks:>6.0f} {status:>10}"
            )

        avg = self.calculate_average() if subjects else 0.0
        grade = self.calculate_grade() if subjects else "N/A"
        res = self.result_status() if subjects else "NO MARKS"
        lines.extend(
            [
                "-" * 70,
                f"Average Score : {avg:.2f}%",
                f"Letter Grade  : {grade}",
                f"Pass Threshold: {self.PASS_THRESHOLD:.0f}% ({res})",
                self._attendance.display_report(),
                "=" * 70,
            ]
        )
        return "\n".join(lines) + "\n"


class UndergraduateStudent(Student):
    """Undergraduate student specialization using standard 40% passing criteria."""

    PASS_THRESHOLD: float = 40.0
    PROGRAM_TYPE: str = "Undergraduate"


class PostgraduateStudent(Student):
    """Postgraduate student specialization demonstrating Inheritance & Polymorphism with 50% passing criteria."""

    PASS_THRESHOLD: float = 50.0
    PROGRAM_TYPE: str = "Postgraduate"

    def calculate_grade(self) -> str:
        avg = self.calculate_average()
        if avg >= 85.0:
            return "A+ (Distinction)"
        if avg >= 75.0:
            return "A"
        if avg >= 65.0:
            return "B+"
        if avg >= 55.0:
            return "B"
        if avg >= self.PASS_THRESHOLD:
            return "C"
        return "F"
