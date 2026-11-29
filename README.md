# Student Academic Management System – Object-Oriented Software Development

An object-oriented Python application applying Encapsulation, Inheritance, Polymorphism, and Abstraction (`abc.ABC`) to manage student records, examination subjects, attendance sessions, academic reporting, and CSV/Text file persistence.

## Object-Oriented Architecture
- **Abstraction**: `Person(ABC)`, `Reportable(ABC)`, and `AcademicStorage(ABC)` define strict domain and repository contracts.
- **Encapsulation**: `@property` getters and setters on `Person`, `Subject`, `Attendance`, and `Student` validate roll numbers, marks (`0..max_marks`), and attendance counts at assignment time.
- **Inheritance**: `Student` extends `Person` and implements `Reportable`; `UndergraduateStudent` (40% pass threshold) and `PostgraduateStudent` (50% pass threshold) specialize `Student`; `CSVFileStorage` and `TextFileStorage` implement `AcademicStorage`.
- **Polymorphism**: `PostgraduateStudent.calculate_grade()` overrides grading tiers dynamically; `render_polymorphic_reports()` invokes `.display_report()` across `Student`, `Examination`, and `Attendance`; `AcademicSystem.save_records()` writes polymorphically to both CSV and text storage backends.

## Project Structure
```text
python unit 4/
├── main.py
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── exceptions.py
│   ├── models.py
│   ├── storage.py
│   ├── academic_system.py
│   └── cli.py
├── data/
│   ├── students.csv
│   ├── marks.csv
│   ├── attendance.csv
│   └── records_summary.txt
├── reports/
│   ├── student_report_STU201.txt
│   ├── attendance_report.txt
│   └── academic_report.txt
├── docs/
│   ├── images/
│   │   ├── uml_class_diagram.png
│   │   ├── uml_object_relationship.png
│   │   ├── flowchart_add_student.png
│   │   ├── flowchart_search_student.png
│   │   ├── flowchart_calculate_grades.png
│   │   └── flowchart_attendance_tracking.png
│   ├── problem_analysis_report.md
│   ├── uml_and_class_design.md
│   ├── flowcharts.md
│   ├── pseudocode.md
│   ├── exception_handling_report.md
│   ├── testing_report.md
│   └── technical_documentation.md
├── screenshots/
└── tests/
    ├── test_oop_pillars.py
    ├── test_academic_system.py
    ├── test_storage_csv_txt.py
    └── test_exceptions_and_workflows.py
```

## Setup & Execution
```bash
# 1. Navigate to the project directory
cd "python unit 4"

# 2. (Optional) Install test & diagram dependencies
pip install -r requirements.txt

# 3. Run the interactive OOP CLI application
python main.py

# 4. Run automated tests
python -m pytest -v
# or using unittest:
python -m unittest discover -s tests -v
```

## Documentation Index
- [Problem Analysis Report](docs/problem_analysis_report.md)
- [UML & Class Design](docs/uml_and_class_design.md)
- [Flowchart Collection](docs/flowcharts.md)
- [Pseudocode](docs/pseudocode.md)
- [Exception Handling Report](docs/exception_handling_report.md)
- [Testing Report](docs/testing_report.md)
- [Technical Documentation](docs/technical_documentation.md)
