"""Domain and persistence exception hierarchy for the OOP Academic System."""

from __future__ import annotations


class AcademicSystemError(Exception):
    """Base exception for all OOP Student Academic Management System errors."""


class ValidationError(AcademicSystemError, ValueError):
    """Raised when user or file input violates domain validation constraints."""


class InvalidMarksError(ValidationError):
    """Raised when subject marks fall outside valid bounds or are non-numeric."""


class InvalidAttendanceError(ValidationError):
    """Raised when attendance values are negative or attended exceeds total classes."""


class DuplicateRecordError(AcademicSystemError, ValueError):
    """Raised when attempting to register a roll number that already exists."""


class RecordNotFoundError(AcademicSystemError, KeyError):
    """Raised when a student or subject record cannot be found."""


class FilePersistenceError(AcademicSystemError, OSError):
    """Raised when reading or writing CSV/text persistence files fails."""
