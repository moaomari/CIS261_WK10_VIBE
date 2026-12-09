#Mohammed Omari
#CIS261
#WK10 VIBE Coding

import csv
import math
import os
import sys
from pathlib import Path


DATA_FILE = Path("student_grades.txt")


def letter_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


class Student:
    def __init__(self, name, student_id, test_scores):
        if len(test_scores) != 3:
            raise ValueError("A student must have exactly three test scores.")
        if any(not math.isfinite(score) or not 0 <= score <= 100 for score in test_scores):
            raise ValueError("Test scores must be between 0 and 100.")

        self.name = name
        self.id = student_id
        self.test_scores = list(test_scores)
        self.average = sum(self.test_scores) / 3
        self.grade = letter_grade(self.average)


def prompt_for_score(test_number):
    while True:
        raw_score = input(f"Enter Test {test_number} score (0-100): ").strip()
        try:
            score = float(raw_score)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if not math.isfinite(score) or not 0 <= score <= 100:
            print("Score must be between 0 and 100.")
            continue
        return score


def add_student(students):
    name = input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be empty.")
        return

    student_id = input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be empty.")
        return

    scores = [prompt_for_score(number) for number in range(1, 4)]
    student = Student(name, student_id, scores)
    students.append(student)
    print(
        f"Added {student.name}. Average: {student.average:.2f}; "
        f"grade: {student.grade}."
    )


def display_students(students):
    if not students:
        print("There are no student records to display.")
        return

    columns = (
        ("Name", 20),
        ("ID", 12),
        ("Test 1", 8),
        ("Test 2", 8),
        ("Test 3", 8),
        ("Average", 9),
        ("Grade", 5),
    )
    header = " | ".join(f"{label:<{width}}" for label, width in columns)
    print(header)
    print("-" * len(header))
    for student in students:
        values = (
            student.name[:20],
            student.id[:12],
            *(f"{score:.2f}" for score in student.test_scores),
            f"{student.average:.2f}",
            student.grade,
        )
        print(" | ".join(f"{value:<{width}}" for value, (_, width) in zip(values, columns)))


def display_class_statistics(students):
    if not students:
        print("Class statistics are unavailable because there are no student records.")
        return

    highest = max(students, key=lambda student: student.average)
    lowest = min(students, key=lambda student: student.average)
    class_average = sum(student.average for student in students) / len(students)
    print(f"Highest average: {highest.average:.2f} ({highest.name})")
    print(f"Lowest average:  {lowest.average:.2f} ({lowest.name})")
    print(f"Class average:   {class_average:.2f}")


def search_students(students):
    search_name = input("Enter the student name to search for: ").strip().casefold()
    matches = [student for student in students if student.name.casefold() == search_name]
    if matches:
        display_students(matches)
    else:
        print(f"No student named '{search_name}' was found.")


def load_students():
    students = []
    try:
        with DATA_FILE.open("r", encoding="utf-8", newline="") as data_file:
            for line_number, row in enumerate(csv.reader(data_file, delimiter="|"), start=1):
                if len(row) != 7:
                    print(f"Skipping invalid record on line {line_number}: expected 7 fields.")
                    continue
                try:
                    scores = [float(row[index]) for index in range(2, 5)]
                    students.append(Student(row[0], row[1], scores))
                except ValueError as error:
                    print(f"Skipping invalid record on line {line_number}: {error}")
    except FileNotFoundError:
        print(f"No saved records found at {DATA_FILE}; starting with an empty class.")
    except (OSError, csv.Error) as error:
        print(f"Could not load student records from {DATA_FILE}: {error}")

    return students


def save_students(students):
    try:
        with DATA_FILE.open("w", encoding="utf-8", newline="") as data_file:
            writer = csv.writer(data_file, delimiter="|")
            for student in students:
                writer.writerow(
                    [
                        student.name,
                        student.id,
                        *(f"{score:.2f}" for score in student.test_scores),
                        f"{student.average:.2f}",
                        student.grade,
                    ]
                )
    except (OSError, csv.Error) as error:
        print(f"Could not save student records to {DATA_FILE}: {error}")
    else:
        print(f"Saved {len(students)} student record(s) to {DATA_FILE}.")


def get_menu_choice():
    print(
        "\nStudent Grade Calculator\n"
        "1. Add a student\n"
        "2. Display all students\n"
        "3. Display class statistics\n"
        "4. Search by student name\n"
        "5. Save records\n"
        "Press ESC to save and exit"
    )

    if not sys.stdin.isatty():
        return input("Select an option (or type ESC to exit): ").strip().casefold()

    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            key = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)
    print()
    return "esc" if key == "\x1b" else key.casefold()


def main():
    students = load_students()
    try:
        while True:
            choice = get_menu_choice()
            if choice in {"esc", "escape", "0"}:
                break
            if choice == "1":
                add_student(students)
            elif choice == "2":
                display_students(students)
            elif choice == "3":
                display_class_statistics(students)
            elif choice == "4":
                search_students(students)
            elif choice == "5":
                save_students(students)
            else:
                print("Invalid option. Choose 1-5 or press ESC to exit.")
    except (EOFError, KeyboardInterrupt):
        print("\nExiting the Student Grade Calculator.")
    finally:
        save_students(students)


if __name__ == "__main__":
    main()
