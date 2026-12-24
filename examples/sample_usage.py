"""Sample usage demonstration for the Skill Gap Analysis module.

Run from the project root using either:
    python -m examples.sample_usage
or:
    python examples/sample_usage.py
"""

import sys
from pathlib import Path

# Ensure the project root is on sys.path when executed directly as a script.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from examples.job_roles import JOB_ROLES
from modules.skill_gap import analyze_skill_gaps


def main():
    """Run a sample skill gap analysis for the Data Analyst role."""
    selected_role = "Data Analyst"
    student_skills = ["Python", "SQL"]
    required_skills = JOB_ROLES[selected_role]

    result = analyze_skill_gaps(student_skills, required_skills)

    print("=== Skill Gap Analysis Demo ===")
    print(f"Target Job Role: {selected_role}")
    print(f"1. Student Current Skills : {student_skills}")
    print(f"2. Required Skills        : {result['required_skills']}")
    print(f"3. Matched Skills         : {result['matched_skills']}")
    print(f"4. Missing Skills         : {result['missing_skills']}")


if __name__ == "__main__":
    main()
