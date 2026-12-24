# Smart Learning Management & Skill Recommendation Platform

## Module: Member 2 — Skill Gap Analysis

### 1. Project Overview

The **Smart Learning Management & Skill Recommendation Platform** helps students understand their current skill set, compare it against the skills required for a chosen job role, identify missing skills, receive learning recommendations, and track progress.

This repository contains **only Member 2's independent Skill Gap Analysis module**, built cleanly for integration with the other team members' modules.

### 2. My Module Responsibility (Member 2)

- Maintain example job roles and their required skills separately from the core logic (`examples/job_roles.py`).
- Compare a student's current skills against a job role's required skills (`modules/skill_gap.py`).
- Perform case-insensitive, whitespace-trimmed comparison and remove duplicate entries.
- Identify **matched skills** and **missing skills** while preserving first-occurrence spelling and order from required skills.
- Handle `None`, empty lists, empty strings, and invalid non-string entries safely.
- Return results in the agreed structured Python dictionary format.
- Provide thorough unit tests (`unittest`) and integration documentation for the team leader.

### 3. Technology Used

- **Python 3.12+** (tested on Python 3.12.10)
- **Standard Python libraries only** (`typing`, `unittest`, `inspect`, `importlib`, `sys`, `pathlib`)
- Core concepts: functions, lists, sets, dictionaries, loops, conditional statements
- **Zero external dependencies**, no database, no web framework, and no frontend

### 4. Folder Structure

```text
Smart-Learning-Skill-Gap/
├── modules/
│   ├── __init__.py
│   └── skill_gap.py
├── tests/
│   ├── __init__.py
│   └── test_skill_gap.py
├── examples/
│   ├── job_roles.py
│   └── sample_usage.py
├── docs/
│   ├── SKILL_GAP_DOCUMENTATION.md
│   └── INTEGRATION_GUIDE.md
└── README.md
```

### 5. How to Run the Sample Usage

From the project root directory, run either command:

```powershell
python -m examples.sample_usage
```

or:

```powershell
python examples/sample_usage.py
```

### 6. How to Execute Unit Tests

From the project root directory, run:

```powershell
python -m unittest discover -s tests -v
```

### 7. Sample Input and Output

**Input:**

- Role: `Data Analyst` (from `examples/job_roles.py`)
- Student Current Skills: `["Python", "SQL"]`
- Required Skills: `["Python", "SQL", "Statistics", "Power BI", "Excel"]`

**Output:**

```text
=== Skill Gap Analysis Demo ===
Target Job Role: Data Analyst
1. Student Current Skills : ['Python', 'SQL']
2. Required Skills        : ['Python', 'SQL', 'Statistics', 'Power BI', 'Excel']
3. Matched Skills         : ['Python', 'SQL']
4. Missing Skills         : ['Statistics', 'Power BI', 'Excel']
```

### 8. Current Scope and Limitations

- **Exact matching only:** Comparison is exact after trimming leading/trailing whitespace (`.strip()`) and case normalization (`.casefold()`). Automatic aliases (such as `JS = JavaScript` or `ML = Machine Learning`) and fuzzy matching are not implemented.
- **Internal whitespace preserved:** Multiple spaces inside a skill name (for example, `"Power  BI"`) are not collapsed.
- **No proficiency levels:** This version evaluates binary skill presence (matched vs missing) and does not score proficiency levels.
- **Set input ordering:** Python `set` inputs are supported safely, but sets do not guarantee output order. Pass a `list` when deterministic order matters.

### 9. Documentation

- [docs/SKILL_GAP_DOCUMENTATION.md](docs/SKILL_GAP_DOCUMENTATION.md) — Algorithm details, edge cases, return format, and complexity.
- [docs/INTEGRATION_GUIDE.md](docs/INTEGRATION_GUIDE.md) — Step-by-step instructions for the team leader to integrate `analyze_skill_gaps`.
