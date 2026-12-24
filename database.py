
import sqlite3
from pathlib import Path
from contextlib import contextmanager

# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DB_NAME = Path(__file__).resolve().parent / "smart_learning.db"


@contextmanager
def get_connection():
    """Create and manage a database connection."""

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# --------------------------------------------------
# 1. INITIALIZE DATABASE
# --------------------------------------------------

def init_db():
    """Create all required tables and insert sample data."""

    with get_connection() as conn:

        conn.executescript("""
            CREATE TABLE IF NOT EXISTS learners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                target_role TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS learner_skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                skill_name TEXT NOT NULL,
                FOREIGN KEY (learner_id)
                    REFERENCES learners(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS role_skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role_name TEXT NOT NULL,
                skill_name TEXT NOT NULL,
                UNIQUE(role_name, skill_name)
            );

            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                skill TEXT NOT NULL,
                url TEXT,
                UNIQUE(title, skill)
            );

            CREATE TABLE IF NOT EXISTS learner_courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK(status IN ('Pending', 'Completed')),
                FOREIGN KEY (learner_id)
                    REFERENCES learners(id) ON DELETE CASCADE,
                FOREIGN KEY (course_id)
                    REFERENCES courses(id),
                UNIQUE(learner_id, course_id)
            );

            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                assessment_name TEXT NOT NULL,
                score REAL NOT NULL,
                FOREIGN KEY (learner_id)
                    REFERENCES learners(id) ON DELETE CASCADE
            );
        """)

        # Sample job roles and required skills
        role_skills_data = [
            ("Data Analyst", "Python"),
            ("Data Analyst", "SQL"),
            ("Data Analyst", "Statistics"),
            ("Data Analyst", "Power BI"),

            ("Software Developer", "Java"),
            ("Software Developer", "Python"),
            ("Software Developer", "SQL"),
            ("Software Developer", "JavaScript"),
            ("Software Developer", "HTML"),
            ("Software Developer", "CSS")
        ]

        conn.executemany("""
            INSERT OR IGNORE INTO role_skills
            (role_name, skill_name)
            VALUES (?, ?)
        """, role_skills_data)

        # Sample courses
        courses_data = [
            ("Python for Beginners", "Python", ""),
            ("SQL Fundamentals", "SQL", ""),
            ("Statistics for Beginners", "Statistics", ""),
            ("Power BI Fundamentals", "Power BI", ""),
            ("Java Programming", "Java", ""),
            ("JavaScript Fundamentals", "JavaScript", "")
        ]

        conn.executemany("""
            INSERT OR IGNORE INTO courses
            (title, skill, url)
            VALUES (?, ?, ?)
        """, courses_data)

    print("Database initialized successfully!")


# --------------------------------------------------
# 2. ADD LEARNER
# --------------------------------------------------

def add_learner(name, email, target_role, current_skills):
    """Register a learner and save their current skills."""

    if isinstance(current_skills, str):
        current_skills = current_skills.split(",")

    name = name.strip()
    email = email.strip()
    target_role = target_role.strip()

    if not name or not email or not target_role:
        raise ValueError("Name, email and target role are required.")

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO learners (name, email, target_role)
            VALUES (?, ?, ?)
        """, (name, email, target_role))

        learner_id = cursor.lastrowid

        # Remove empty and duplicate skills
        unique_skills = []
        seen_skills = set()

        for skill in current_skills:
            skill = str(skill).strip()

            if skill and skill.lower() not in seen_skills:
                unique_skills.append((learner_id, skill))
                seen_skills.add(skill.lower())

        conn.executemany("""
            INSERT INTO learner_skills (learner_id, skill_name)
            VALUES (?, ?)
        """, unique_skills)

    print("Learner registered successfully!")
    return learner_id


# --------------------------------------------------
# 3. GET LEARNER DETAILS
# --------------------------------------------------

def get_learner(learner_id):
    """Retrieve learner details and their current skills."""

    with get_connection() as conn:

        learner = conn.execute("""
            SELECT id, name, email, target_role
            FROM learners
            WHERE id = ?
        """, (learner_id,)).fetchone()

        if learner is None:
            return None

        learner_data = dict(learner)

        skills = conn.execute("""
            SELECT skill_name
            FROM learner_skills
            WHERE learner_id = ?
        """, (learner_id,)).fetchall()

        learner_data["current_skills"] = [
            row["skill_name"] for row in skills
        ]

        return learner_data


# --------------------------------------------------
# 4. GET REQUIRED SKILLS FOR A ROLE
# --------------------------------------------------

def get_required_skills(target_role):
    """Retrieve all skills required for a selected job role."""

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT skill_name
            FROM role_skills
            WHERE LOWER(role_name) = LOWER(?)
            ORDER BY id
        """, (target_role.strip(),)).fetchall()

        return [row["skill_name"] for row in rows]


# --------------------------------------------------
# 5. GET ALL COURSES
# --------------------------------------------------

def get_courses():
    """Retrieve all available courses."""

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                id,
                title,
                skill,
                url,
                url AS link
            FROM courses
            ORDER BY id
        """).fetchall()

        return [dict(row) for row in rows]


# --------------------------------------------------
# 6. UPDATE COURSE COMPLETION STATUS
# --------------------------------------------------

def update_course_status(learner_id, course_id, status):
    """Update a learner's course status."""

    status = status.strip().capitalize()

    if status not in ("Pending", "Completed"):
        raise ValueError("Status must be Pending or Completed.")

    with get_connection() as conn:

        # Check whether learner and course exist
        learner = conn.execute("""
            SELECT id FROM learners WHERE id = ?
        """, (learner_id,)).fetchone()

        course = conn.execute("""
            SELECT id FROM courses WHERE id = ?
        """, (course_id,)).fetchone()

        if learner is None:
            raise ValueError("Learner not found.")

        if course is None:
            raise ValueError("Course not found.")

        # Create learner-course record if it does not exist
        conn.execute("""
            INSERT OR IGNORE INTO learner_courses
            (learner_id, course_id, status)
            VALUES (?, ?, 'Pending')
        """, (learner_id, course_id))

        # Update status
        conn.execute("""
            UPDATE learner_courses
            SET status = ?
            WHERE learner_id = ? AND course_id = ?
        """, (status, learner_id, course_id))

    print("Course status updated successfully!")
    return True


# --------------------------------------------------
# 7. GET LEARNER COURSES
# --------------------------------------------------

def get_learner_courses(learner_id):
    """Retrieve all courses assigned to a learner."""

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                lc.id,
                c.id AS course_id,
                c.title,
                c.skill,
                c.url,
                c.url AS link,
                lc.status
            FROM learner_courses lc
            JOIN courses c
                ON lc.course_id = c.id
            WHERE lc.learner_id = ?
            ORDER BY lc.id
        """, (learner_id,)).fetchall()

        return [dict(row) for row in rows]


# --------------------------------------------------
# 8. ADD ASSESSMENT
# --------------------------------------------------

def add_assessment(learner_id, assessment_name, score):
    """Save an assessment result for a learner."""

    assessment_name = assessment_name.strip()
    score = float(score)

    if not assessment_name:
        raise ValueError("Assessment name is required.")

    if not 0 <= score <= 100:
        raise ValueError("Assessment score must be between 0 and 100.")

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO assessments
            (learner_id, assessment_name, score)
            VALUES (?, ?, ?)
        """, (learner_id, assessment_name, score))

        assessment_id = cursor.lastrowid

    print("Assessment saved successfully!")
    return assessment_id


# --------------------------------------------------
# 9. GET LEARNER ASSESSMENTS
# --------------------------------------------------

def get_assessments(learner_id):
    """Retrieve all assessment results of a learner."""

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                id,
                assessment_name,
                assessment_name AS skill,
                score
            FROM assessments
            WHERE learner_id = ?
            ORDER BY id
        """, (learner_id,)).fetchall()

        return [dict(row) for row in rows]


# --------------------------------------------------
# RUN DATABASE INITIALIZATION
# --------------------------------------------------

if __name__ == "__main__":
    init_db()
