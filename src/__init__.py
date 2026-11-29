"""Public exports for the Object-Oriented Student Academic Management System."""

from src.academic_system import AcademicSystem, render_polymorphic_reports
from src.exceptions import (
    AcademicSystemError,
    DuplicateRecordError,
    FilePersistenceError,
    InvalidAttendanceError,
    InvalidMarksError,
    RecordNotFoundError,
    ValidationError,
)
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

__all__ = [
    "AcademicStorage",
    "AcademicSystem",
    "AcademicSystemError",
    "Attendance",
    "CSVFileStorage",
    "DuplicateRecordError",
    "Examination",
    "FilePersistenceError",
    "InvalidAttendanceError",
    "InvalidMarksError",
    "Person",
    "PostgraduateStudent",
    "RecordNotFoundError",
    "Reportable",
    "Student",
    "Subject",
    "TextFileStorage",
    "UndergraduateStudent",
    "ValidationError",
    "render_polymorphic_reports",
]
