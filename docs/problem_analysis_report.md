# Problem Analysis Report

## Project Title
**Student Academic Management System – Object-Oriented Software Development**

## 1. Problem Statement
Procedural scripts tightly couple student data dictionaries with global helper functions, making business rules (such as distinct undergraduate vs. postgraduate grading rules, encapsulated validation, or interchangeable storage backends) difficult to extend safely. Refactoring the domain into collaborating objects ensures state invariants are enforced inside the entities themselves.

## 2. Domain Analysis
Four core operational areas were analyzed and modeled:

1. **Student Records**: Identity properties (`roll_number`, `name`, `department`, `semester`) and program specializations (`UndergraduateStudent`, `PostgraduateStudent`) sharing an abstract `Person` contract.
2. **Marks Management**: Individual `Subject` objects composed inside an `Examination` container, guaranteeing scores remain in `[0, max_marks]` and calculating weighted averages and grades polymorphically.
3. **Attendance Management**: Dedicated `Attendance` object tracking attended and total sessions, supporting both bulk updates and incremental single-session marking (`mark_session(present)`), with automated eligibility alerts (`Eligible >= 75%`, `Warning 65%-74.99%`, `Shortage < 65%`).
4. **Academic Reports**: Unified `Reportable` interface implemented across `Student`, `Examination`, and `Attendance`, enabling polymorphic report rendering (`display_report()`) and persistent text export.

## 3. Identified Classes & Responsibilities
| Class | Kind | Primary Responsibility |
| :--- | :--- | :--- |
| `Person` | Abstract Base Class | Encapsulates identity validation and requires `get_role()` and `get_summary()`. |
| `Reportable` | Abstract Interface | Defines polymorphic `display_report() -> str` contract. |
| `Subject` | Domain Entity | Represents a subject code, name, max marks, obtained score, and pass check. |
| `Attendance` | Domain Entity | Tracks session attendance counts, percentage, and eligibility tier. |
| `Examination` | Composite Entity | Owns `Subject` objects and computes totals, averages, and pass status. |
| `Student` | Concrete / Base Entity | Inherits `Person` & `Reportable`; composes `Examination` & `Attendance`. |
| `UndergraduateStudent` | Subclass | Standard 40% pass criteria and 7-tier letter grading. |
| `PostgraduateStudent` | Subclass | Overrides `calculate_grade()` with stricter 50% pass criteria & distinction tier. |
| `AcademicStorage` | Abstract Repository | Defines `save()` and `load()` persistence contract. |
| `CSVFileStorage` | Persistence Adapter | Reads and updates normalized `students.csv`, `marks.csv`, `attendance.csv`. |
| `TextFileStorage` | Persistence Adapter | Writes `data/records_summary.txt` ledger and `.txt` report files. |
| `AcademicSystem` | System Controller | Coordinates CRUD, search, marks, attendance, reporting, and persistence. |
