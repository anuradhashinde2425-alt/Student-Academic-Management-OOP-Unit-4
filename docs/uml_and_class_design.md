# UML & Class Design Documentation

## 1. UML Class Diagram
The class diagram below illustrates inheritance hierarchies (`Person`, `Reportable`, `Student`, `UndergraduateStudent`, `PostgraduateStudent`, `AcademicStorage`, `CSVFileStorage`, `TextFileStorage`), composition (`Student` owns `Examination` and `Attendance`; `Examination` owns `Subject`), and associations from `AcademicSystem`.

![UML Class Diagram](images/uml_class_diagram.png)

## 2. UML Object Relationship Diagram
The object relationship snapshot depicts live runtime instances loaded from `data/` CSV files, including polymorphic undergraduate and postgraduate student objects.

![UML Object Relationship Diagram](images/uml_object_relationship.png)

## 3. Realization of the Four Pillars of OOP
1. **Encapsulation**: Internal attributes (`_roll_number`, `_name`, `_department`, `_marks_obtained`, `_attended_classes`, `_total_classes`, `_students`) are protected behind `@property` getters and setters so out-of-range marks or inconsistent attendance counts are rejected immediately at object mutation time.
2. **Abstraction**: `Person(ABC)`, `Reportable(ABC)`, and `AcademicStorage(ABC)` use Python's `abc.ABC` and `@abstractmethod` to define clean contracts that prevent direct instantiation of incomplete base types.
3. **Inheritance**: `Student` inherits shared validation from `Person` and reporting contracts from `Reportable`. `UndergraduateStudent` and `PostgraduateStudent` inherit `Student`. `CSVFileStorage` and `TextFileStorage` inherit `AcademicStorage`.
4. **Polymorphism**:
   - `PostgraduateStudent.calculate_grade()` overrides `Student.calculate_grade()` with a 50% pass threshold and `>= 85%` distinction tier, while `AcademicSystem.generate_academic_report()` calls `student.calculate_grade()` uniformly across mixed student instances.
   - `render_polymorphic_reports()` invokes `.display_report()` identically across `Student`, `Examination`, and `Attendance` instances.
   - `AcademicSystem.save_records()` iterates polymorphically over `(CSVFileStorage, TextFileStorage)` via `.save(self._students)`.
