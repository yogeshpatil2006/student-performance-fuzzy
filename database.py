"""
================================================================================
Database Utility Module - SQLite Integration
Student Performance Evaluation System Using Fuzzy Logic
MSc Computer Science Project
================================================================================
This module handles all database interactions using Python's built-in sqlite3.
Features:
  - Automatic directory and schema initialization (data/student_performance.db)
  - Foreign key enforcement (PRAGMA foreign_keys = ON)
  - Parameterized queries to prevent SQL injection
  - Safe transactions and error handling
  - Short-lived connections with context management
  - Online database backup mechanism via sqlite3 backup API
================================================================================
"""

import os
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple

# Database file location relative to this file's directory
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "student_performance.db"
BACKUP_DIR = DATA_DIR / "backups"


def get_db_path() -> Path:
    """
    Returns the absolute Path to the SQLite database file.
    Supports environment variable STUDENT_DB_PATH for easy portability / testing.
    """
    env_path = os.environ.get("STUDENT_DB_PATH")
    if env_path:
        return Path(env_path).resolve()
    return DB_PATH


def get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    """
    Creates and returns a short-lived SQLite database connection.
    Automatically creates the parent directory if it does not exist.
    Enforces foreign keys and configures Row factory for dictionary-like access.
    """
    target_path = Path(db_path).resolve() if db_path else get_db_path()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target_path), timeout=10.0)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[Path] = None) -> None:
    """
    Initializes the SQLite database and creates tables if they do not exist.
    1. Automatically creates the data folder if missing.
    2. Automatically creates the database file and tables if missing.
    3. Does not delete or overwrite any existing records.
    4. Pre-populates an initial sample student if the table is completely empty.
    """
    target_path = Path(db_path).resolve() if db_path else get_db_path()
    target_path.parent.mkdir(parents=True, exist_ok=True)

    with get_connection(target_path) as conn:
        cursor = conn.cursor()

        # 1. Students Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                class_or_course TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # 2. Evaluations Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                attendance REAL NOT NULL,
                internal_marks REAL NOT NULL,
                assignment_marks REAL NOT NULL,
                study_hours REAL NOT NULL,
                performance_score REAL NOT NULL,
                performance_category TEXT NOT NULL,
                recommendation TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            );
        """)

        # 3. Performance Indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_evaluations_student_id 
            ON evaluations(student_id);
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_evaluations_created_at 
            ON evaluations(created_at);
        """)

        # Optional initial sample student for demo / viva testing
        cursor.execute("SELECT COUNT(*) FROM students;")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO students (student_id, name, class_or_course)
                VALUES (?, ?, ?);
            """, ("STU101", "Demo Student", "MSc Computer Science"))

        conn.commit()


# ==============================================================================
# STUDENT CRUD OPERATIONS
# ==============================================================================

def add_student(student_id: str, name: str, class_or_course: str) -> Tuple[bool, str]:
    """
    Registers a new student record into the SQLite database.
    
    Returns:
        (True, success_message) on success, or (False, error_message) on failure.
    """
    s_id = student_id.strip().upper()
    s_name = name.strip()
    s_course = class_or_course.strip()

    if not s_id or not s_name or not s_course:
        return False, "All fields (Student ID, Name, Class/Course) are required."

    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO students (student_id, name, class_or_course)
                VALUES (?, ?, ?);
            """, (s_id, s_name, s_course))
            conn.commit()
            return True, f"Student '{s_name}' ({s_id}) registered successfully."
    except sqlite3.IntegrityError:
        return False, f"A student with ID '{s_id}' already exists."
    except Exception as e:
        return False, f"Database error while adding student: {str(e)}"


def get_all_students(search_query: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Fetches all registered students, optionally filtered by search query
    matching student_id, name, or class_or_course. Includes evaluation count.
    """
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            if search_query and search_query.strip():
                pattern = f"%{search_query.strip()}%"
                cursor.execute("""
                    SELECT s.id, s.student_id, s.name, s.class_or_course, s.created_at,
                           COUNT(e.id) AS evaluation_count,
                           AVG(e.performance_score) AS average_score
                    FROM students s
                    LEFT JOIN evaluations e ON s.student_id = e.student_id
                    WHERE s.student_id LIKE ? OR s.name LIKE ? OR s.class_or_course LIKE ?
                    GROUP BY s.id, s.student_id, s.name, s.class_or_course, s.created_at
                    ORDER BY s.student_id ASC;
                """, (pattern, pattern, pattern))
            else:
                cursor.execute("""
                    SELECT s.id, s.student_id, s.name, s.class_or_course, s.created_at,
                           COUNT(e.id) AS evaluation_count,
                           AVG(e.performance_score) AS average_score
                    FROM students s
                    LEFT JOIN evaluations e ON s.student_id = e.student_id
                    GROUP BY s.id, s.student_id, s.name, s.class_or_course, s.created_at
                    ORDER BY s.student_id ASC;
                """)
            rows = cursor.fetchall()
            return [dict(r) for r in rows]
    except Exception as e:
        print(f"Error fetching students: {e}")
        return []


def get_student_by_id(student_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves a single student record by their unique student_id."""
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, student_id, name, class_or_course, created_at
                FROM students
                WHERE student_id = ?;
            """, (student_id.strip().upper(),))
            row = cursor.fetchone()
            return dict(row) if row else None
    except Exception as e:
        print(f"Error fetching student {student_id}: {e}")
        return None


def delete_student(student_id: str) -> Tuple[bool, str]:
    """
    Deletes a student record and cascades to delete all their evaluations.
    """
    s_id = student_id.strip().upper()
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            # Count related evaluations for reporting
            cursor.execute("SELECT COUNT(*) FROM evaluations WHERE student_id = ?;", (s_id,))
            eval_count = cursor.fetchone()[0]

            cursor.execute("DELETE FROM students WHERE student_id = ?;", (s_id,))
            if cursor.rowcount > 0:
                conn.commit()
                return True, f"Student '{s_id}' and {eval_count} associated evaluation(s) deleted successfully."
            else:
                return False, f"Student '{s_id}' not found."
    except Exception as e:
        return False, f"Failed to delete student: {str(e)}"


# ==============================================================================
# EVALUATION CRUD OPERATIONS
# ==============================================================================

def add_evaluation(
    student_id: str,
    attendance: float,
    internal_marks: float,
    assignment_marks: float,
    study_hours: float,
    performance_score: float,
    performance_category: str,
    recommendation: str
) -> Tuple[bool, str, Optional[int]]:
    """
    Saves a completed fuzzy evaluation record into the evaluations table.
    
    Returns:
        (True, success_message, inserted_id) or (False, error_message, None).
    """
    s_id = student_id.strip().upper()

    # Input validation
    if not (0 <= attendance <= 100):
        return False, "Attendance must be between 0% and 100%.", None
    if not (0 <= internal_marks <= 100):
        return False, "Internal marks must be between 0 and 100.", None
    if not (0 <= assignment_marks <= 100):
        return False, "Assignment marks must be between 0 and 100.", None
    if not (0 <= study_hours <= 12):
        return False, "Study hours must be between 0 and 12.", None
    if not (0 <= performance_score <= 100):
        return False, "Performance score must be between 0 and 100.", None

    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            # Verify student exists
            cursor.execute("SELECT id FROM students WHERE student_id = ?;", (s_id,))
            if not cursor.fetchone():
                return False, f"Referenced student ID '{s_id}' does not exist.", None

            cursor.execute("""
                INSERT INTO evaluations (
                    student_id, attendance, internal_marks, assignment_marks,
                    study_hours, performance_score, performance_category,
                    recommendation
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                s_id,
                round(float(attendance), 2),
                round(float(internal_marks), 2),
                round(float(assignment_marks), 2),
                round(float(study_hours), 2),
                round(float(performance_score), 2),
                performance_category,
                recommendation
            ))
            conn.commit()
            return True, "Evaluation saved successfully.", cursor.lastrowid
    except Exception as e:
        return False, f"Database error while saving evaluation: {str(e)}", None


def get_evaluations(
    student_id: Optional[str] = None,
    category: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Fetches evaluation records with student names and courses joined.
    Supports filtering by student, category, and date range.
    """
    query = """
        SELECT e.id, e.student_id, s.name AS student_name, s.class_or_course,
               e.attendance, e.internal_marks, e.assignment_marks, e.study_hours,
               e.performance_score, e.performance_category, e.recommendation,
               e.created_at
        FROM evaluations e
        INNER JOIN students s ON e.student_id = s.student_id
        WHERE 1=1
    """
    params = []

    if student_id and student_id != "All Students":
        query += " AND e.student_id = ?"
        params.append(student_id.strip().upper())

    if category and category != "All Categories":
        query += " AND e.performance_category = ?"
        params.append(category)

    if date_from:
        query += " AND DATE(e.created_at) >= DATE(?)"
        params.append(date_from)

    if date_to:
        query += " AND DATE(e.created_at) <= DATE(?)"
        params.append(date_to)

    query += " ORDER BY e.created_at DESC, e.id DESC;"

    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, tuple(params))
            rows = cursor.fetchall()
            return [dict(r) for r in rows]
    except Exception as e:
        print(f"Error fetching evaluations: {e}")
        return []


def get_evaluation_by_id(eval_id: int) -> Optional[Dict[str, Any]]:
    """Retrieves a single evaluation record by its primary key ID."""
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT e.id, e.student_id, s.name AS student_name, s.class_or_course,
                       e.attendance, e.internal_marks, e.assignment_marks, e.study_hours,
                       e.performance_score, e.performance_category, e.recommendation,
                       e.created_at
                FROM evaluations e
                INNER JOIN students s ON e.student_id = s.student_id
                WHERE e.id = ?;
            """, (eval_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    except Exception as e:
        print(f"Error fetching evaluation ID {eval_id}: {e}")
        return None


def delete_evaluation(eval_id: int) -> Tuple[bool, str]:
    """Deletes an evaluation record by its primary key ID."""
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM evaluations WHERE id = ?;", (eval_id,))
            if cursor.rowcount > 0:
                conn.commit()
                return True, f"Evaluation record #{eval_id} deleted successfully."
            else:
                return False, f"Evaluation record #{eval_id} not found."
    except Exception as e:
        return False, f"Failed to delete evaluation #{eval_id}: {str(e)}"


# ==============================================================================
# DASHBOARD ANALYTICS & AGGREGATIONS
# ==============================================================================

def get_dashboard_analytics() -> Dict[str, Any]:
    """
    Computes summary metrics directly from the SQLite database:
      - Total registered students
      - Total evaluations performed
      - Overall average performance score
      - Highest & Lowest performance scores
      - Performance category breakdown counts (Poor, Average, Good, Excellent)
    """
    stats = {
        "total_students": 0,
        "total_evaluations": 0,
        "average_score": 0.0,
        "highest_score": 0.0,
        "lowest_score": 0.0,
        "category_counts": {
            "Poor": 0,
            "Average": 0,
            "Good": 0,
            "Excellent": 0
        }
    }

    try:
        with get_connection() as conn:
            cursor = conn.cursor()

            # Total students
            cursor.execute("SELECT COUNT(*) FROM students;")
            stats["total_students"] = cursor.fetchone()[0]

            # Overall evaluation metrics
            cursor.execute("""
                SELECT COUNT(*), AVG(performance_score), MAX(performance_score), MIN(performance_score)
                FROM evaluations;
            """)
            cnt, avg_score, max_score, min_score = cursor.fetchone()
            stats["total_evaluations"] = cnt or 0
            stats["average_score"] = round(float(avg_score), 1) if avg_score is not None else 0.0
            stats["highest_score"] = round(float(max_score), 1) if max_score is not None else 0.0
            stats["lowest_score"] = round(float(min_score), 1) if min_score is not None else 0.0

            # Category counts
            cursor.execute("""
                SELECT performance_category, COUNT(*) 
                FROM evaluations 
                GROUP BY performance_category;
            """)
            for cat, count in cursor.fetchall():
                if cat in stats["category_counts"]:
                    stats["category_counts"][cat] = count

    except Exception as e:
        print(f"Error computing dashboard analytics: {e}")

    return stats


# ==============================================================================
# DATABASE MAINTENANCE & BACKUP
# ==============================================================================

def get_db_info() -> Dict[str, Any]:
    """
    Returns administrative metadata about the SQLite database file:
    Path, file size in KB, and table row counts.
    """
    target = get_db_path()
    info = {
        "path": str(target.resolve()),
        "exists": target.exists(),
        "size_kb": 0.0,
        "student_count": 0,
        "evaluation_count": 0
    }
    if target.exists():
        info["size_kb"] = round(target.stat().st_size / 1024.0, 2)
        try:
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM students;")
                info["student_count"] = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM evaluations;")
                info["evaluation_count"] = cursor.fetchone()[0]
        except Exception:
            pass
    return info


def backup_database(dest_folder: Optional[Path] = None) -> Tuple[bool, str]:
    """
    Creates an atomic, safe online copy of the SQLite database
    using the official sqlite3 Connection.backup API.
    """
    target_dir = dest_folder if dest_folder else (get_db_path().parent / "backups")
    target_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = target_dir / f"student_performance_backup_{timestamp}.db"

    try:
        # Use short-lived source and target connections
        with get_connection() as src_conn:
            with sqlite3.connect(str(backup_file)) as dst_conn:
                src_conn.backup(dst_conn)
        return True, str(backup_file.resolve())
    except Exception as e:
        return False, f"Backup failed: {str(e)}"


# ==============================================================================
# AUTOMATIC SELF-INITIALIZATION ON IMPORT
# ==============================================================================
# Ensures database folder, SQLite database file, tables, and default seed exist
# seamlessly on first run on any operating system (Windows, macOS, Linux).
try:
    init_db()
except Exception:
    pass

