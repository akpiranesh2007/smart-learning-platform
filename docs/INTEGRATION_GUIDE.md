# Integration Guide for Team Leader

This guide explains how to integrate **Member 2's Skill Gap Analysis module** into the main **Smart Learning Management & Skill Recommendation Platform**.

## 1. Module Location

Copy (or include) the `modules/` folder in the main project so it is importable from the project root:

```text
Smart-Learning-Skill-Gap/
└── modules/
    ├── __init__.py
    └── skill_gap.py
```

No external packages, databases, or environment variables are required.

## 2. Import Statement

Import the function from `modules.skill_gap`:

```python
from modules.skill_gap import analyze_skill_gaps
```

## 3. Basic Usage Example

```python
from modules.skill_gap import analyze_skill_gaps

student_skills = ["Python", "SQL"]
job_required_skills = [
    "Python",
    "SQL",
    "Statistics",
    "Power BI",
]

result = analyze_skill_gaps(student_skills, job_required_skills)

matched = result["matched_skills"]
missing = result["missing_skills"]
required = result["required_skills"]

print("Matched:", matched)    # ['Python', 'SQL']
print("Missing:", missing)    # ['Statistics', 'Power BI']
print("Required:", required)  # ['Python', 'SQL', 'Statistics', 'Power BI']
```

## 4. Return Dictionary Contract

`analyze_skill_gaps(current_skills, required_skills)` **always** returns a dictionary containing these exact three keys:

```python
{
    "matched_skills": [...],   # list[str]
    "missing_skills": [...],   # list[str]
    "required_skills": [...],  # list[str]
}
```

- Keys will never be renamed or added.
- Values are always Python `list` objects containing cleaned `str` skill names.
- Order matches the first valid occurrence of each skill in `required_skills` when passed an ordered collection (`list` or `tuple`). Python `set` inputs do not guarantee output order.
- Matching is exact after leading/trailing whitespace trimming and case normalization (no automatic aliases such as `JS = JavaScript` or `ML = Machine Learning`, and internal whitespace is preserved).
- Skill proficiency levels are not evaluated in this version.

## 5. Using Example Job Roles (Optional)

If you want ready-made sample role definitions for demos or early integration testing, import them from `examples/job_roles.py`:

```python
from examples.job_roles import JOB_ROLES
from modules.skill_gap import analyze_skill_gaps

role_skills = JOB_ROLES["Data Analyst"]
result = analyze_skill_gaps(["Python", "SQL"], role_skills)
```

In production, you can pass required skills directly from your team's database, JSON file, or API response—`modules/skill_gap.py` does **not** depend on `examples/job_roles.py`.

## 6. How Other Modules Consume the Output

- **Student Profile / Input Module**: Passes `student_skills` (`list[str]`).
- **Job Role Module**: Passes `job_required_skills` (`list[str]`).
- **Course Recommendation Module**: Reads `result["missing_skills"]` to recommend learning resources for the skills the student still needs.
- **Progress Tracking Module**: Compares `result["matched_skills"]` and `result["required_skills"]` (for example, computing completion percentage as `len(result["matched_skills"]) / len(result["required_skills"]) * 100` when `result["required_skills"]` is non-empty).

## 7. Built-in Safety Guarantees

Your calling code does not need to pre-clean inputs for common issues because `analyze_skill_gaps` already handles:

- `None` values for either or both parameters.
- Empty lists (`[]`).
- Duplicate skills (in either list).
- Mixed letter casing (for example, `"python"` vs `"Python"`).
- Leading/trailing spaces (for example, `" SQL "` vs `"SQL"`).
- Blank strings (`""`, `"   "`) and non-string entries inside the lists.
- Non-collection inputs (for example, accidentally passing a bare string or integer).
- Immutability (original input lists are never modified).

## 8. Integration Verification Checklist

Before connecting to the rest of the platform, run:

```powershell
python -m unittest discover -s tests -v
python -m examples.sample_usage
```

Confirm all tests pass with no errors.
