# Skill Gap Analysis Module Documentation

## 1. What Is Skill Gap Analysis?

Skill Gap Analysis is the process of comparing the skills a student currently possesses against the skills required for a target job role. It classifies each required skill into one of two groups:

- **Matched Skills**: Required skills the student already has.
- **Missing Skills**: Required skills the student still needs to learn.

It also returns the cleaned, deduplicated list of **Required Skills** for the target job role.

## 2. Why Is It Needed?

In the **Smart Learning Management & Skill Recommendation Platform**, students choose a career goal (for example, *Data Analyst* or *Python Developer*). Before the platform can recommend courses or track learning progress, it must accurately know:

1. Which target skills the student has already acquired.
2. Which target skills are missing and should be prioritized.

Separating this comparison logic into an independent module (`modules/skill_gap.py`) keeps the platform modular, easier to test, and simple for other team members to integrate.

## 3. Function Parameters

Function signature in `modules/skill_gap.py`:

```python
def analyze_skill_gaps(
    current_skills: Any,
    required_skills: Any,
) -> dict[str, list[str]]:
```

| Parameter | Expected Type | Description |
| --- | --- | --- |
| `current_skills` | `list[str]` | The student's existing skills. Also safely accepts `tuple`, `set`, empty collections, or `None`. |
| `required_skills` | `list[str]` | The skills required for the selected job role. Also safely accepts `tuple`, `set`, empty collections, or `None`. |

The function does **not** hardcode student profiles or job-role definitions, and it does **not** mutate the input lists.

## 4. Function Return Format

The function always returns a Python `dict` with **exactly** these three keys:

```python
{
    "matched_skills": [],
    "missing_skills": [],
    "required_skills": []
}
```

| Key | Type | Meaning |
| --- | --- | --- |
| `"matched_skills"` | `list[str]` | Deduplicated required skills found in `current_skills`. |
| `"missing_skills"` | `list[str]` | Deduplicated required skills not found in `current_skills`. |
| `"required_skills"` | `list[str]` | Deduplicated list of valid required skills in original first-occurrence order (for ordered inputs like `list` or `tuple`). |

Extra student skills that are not listed in `required_skills` are excluded from `matched_skills`.

> **Note on ordering for `set` inputs:** Passing a Python `set` is supported safely, but because sets are unordered, the output list order is not guaranteed. Pass a `list` (or `tuple`) when deterministic output order is required.

## 5. How the Algorithm Works

1. **Initialize output lists**: Create empty lists for `matched_skills`, `missing_skills`, and `unique_required_skills`.
2. **Normalize student skills**: Helper `_build_skill_key_set(current_skills)` loops through `current_skills`, cleans each entry using `_clean_skill()`, converts it with `.casefold()`, and stores it in a Python `set` for fast lookup.
3. **Iterate through required skills**: Track already-seen normalized keys in `seen_required_keys` (a `set`).
4. **Clean and deduplicate**:
   - Ignore non-string, empty, or whitespace-only entries.
   - Compute `skill_key = cleaned_skill.casefold()`.
   - Skip if `skill_key` is already in `seen_required_keys`.
   - Otherwise, add `skill_key` to `seen_required_keys` and append `cleaned_skill` (the trimmed original spelling) to `unique_required_skills`.
5. **Classify each required skill**:
   - If `skill_key` is in `current_skill_keys`, append `cleaned_skill` to `matched_skills`.
   - Otherwise, append `cleaned_skill` to `missing_skills`.
6. **Return the dictionary** containing the three lists.

## 6. Case-Insensitive Comparison

Skill names are normalized for comparison using Python's built-in `str.casefold()` method after trimming surrounding spaces with `str.strip()`:

- `"Python"` → `"python"`
- `"SQL"` → `"sql"`
- `" POWER BI "` → `"power bi"`

Because `casefold()` is stronger and more Unicode-complete than `lower()`, variations such as `"Python"`, `"python"`, and `"PYTHON"` are treated as the same skill. The original (trimmed) casing from the **first occurrence** in `required_skills` is preserved in the output.

## 7. How Duplicate Skills Are Handled

- Duplicate entries in `current_skills` (for example, `["Python", "python", " Python "]`) are automatically collapsed inside the `current_skill_keys` set.
- Duplicate entries in `required_skills` (for example, `["Python", "SQL", "SQL", "python"]`) are skipped after their first occurrence is recorded in `seen_required_keys`.
- Result order follows the **first appearance** of each valid skill in `required_skills`.

Example:

- `current_skills = [" Python ", "SQL"]`
- `required_skills = ["Python", " python ", " SQL "]`
- Returned `required_skills`: `["Python", "SQL"]`
- Returned `matched_skills`: `["Python", "SQL"]`
- Returned `missing_skills`: `[]`

## 8. How Empty, `None`, and Invalid Inputs Are Handled

- **`current_skills` is `[]` or `None`**: `current_skill_keys` is an empty set, so every valid unique required skill goes into `missing_skills` and `matched_skills` is `[]`.
- **`required_skills` is `[]` or `None`**: The loop does not run, so all three returned lists are `[]`.
- **Both are `[]` or `None`**: Returns `{"matched_skills": [], "missing_skills": [], "required_skills": []}`.
- **Empty or whitespace-only entries (`""`, `"   "`)**: Filtered out by `_clean_skill()`.
- **Non-string entries (`None`, `123`, `4.5`, `True`, lists, dicts)**: Safely skipped without raising a `TypeError` or `AttributeError`.
- **Non-collection arguments (e.g., passing a bare string `"Python"` or integer `123`)**: Treated safely as empty inputs instead of iterating over individual characters or crashing.

## 9. Time and Space Complexity

Let `n` be the number of entries in `current_skills` and `m` be the number of entries in `required_skills`.

- **Building `current_skill_keys` set**: $O(n)$ average time.
- **Scanning `required_skills` with `set` membership checks (`in`)**: $O(m)$ average time, because checking membership in a Python `set` is $O(1)$ on average.
- **Total Time Complexity**: $O(n + m)$ average time (or $O((n + m) \cdot L)$ when accounting for average skill string length $L$ during `strip()` and `casefold()`).
- **Space Complexity**: $O(n + m)$ for storing the normalized lookup sets and the three output lists.

## 10. Separation of Concerns

Example job roles and required skills are stored in `examples/job_roles.py`, completely separate from `modules/skill_gap.py`. The core function has no dependency on `examples/` and can work with any list of required skills passed at runtime.

## 11. Scope and Known Limitations

- **Exact matching only (no aliases or fuzzy matching):** Matching is exact after trimming leading/trailing whitespace and applying `casefold()`. Abbreviations and synonyms such as `JS` vs `JavaScript` or `ML` vs `Machine Learning` are treated as different skills.
- **Internal whitespace preserved:** Only leading and trailing whitespace is removed with `.strip()`. Multiple spaces inside a skill name (for example, `"Power  BI"`) are kept as written and will not match `"Power BI"`.
- **No proficiency evaluation:** Skill proficiency levels (for example, beginner, intermediate, advanced) are not evaluated in this version; matching is binary (matched or missing).
- **Set ordering:** Python `set` inputs do not guarantee output order. Use a `list` when consistent ordering is needed.
