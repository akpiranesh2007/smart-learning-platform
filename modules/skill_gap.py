"""Skill Gap Analysis core module.

This module provides a standalone function to compare a student's
existing skills against the skills required for a selected job role.
It uses only Python standard features and has no external dependencies.
"""


from typing import Any


def _clean_skill(skill: Any) -> str | None:
    """Return a trimmed skill string, or None if the entry is invalid.

    Non-string values, empty strings, and whitespace-only strings are
    ignored safely by returning None. Internal whitespace is preserved.
    """
    if not isinstance(skill, str):
        return None

    cleaned_skill = skill.strip()
    if not cleaned_skill:
        return None

    return cleaned_skill


def _build_skill_key_set(skills: Any) -> set[str]:
    """Convert a collection of skills into a set of casefolded keys.

    Handles None, empty collections, and unexpected non-collection inputs
    (such as a single string, bytes, dict, or integer) safely by returning
    an empty set.
    """
    if not isinstance(skills, (list, tuple, set)):
        return set()

    skill_keys: set[str] = set()
    for skill in skills:
        cleaned_skill = _clean_skill(skill)
        if cleaned_skill is not None:
            # casefold() supports thorough case-insensitive matching.
            skill_keys.add(cleaned_skill.casefold())

    return skill_keys


def analyze_skill_gaps(
    current_skills: Any,
    required_skills: Any,
) -> dict[str, list[str]]:
    """Compare a student's current skills with a job role's required skills.

    Performs exact case-insensitive comparison after trimming leading and
    trailing whitespace, removes duplicate entries, and ignores empty or
    non-string skill entries. The trimmed spelling and order of the first
    occurrence of each valid required skill are preserved for ordered inputs
    such as lists and tuples; sets do not guarantee output order.

    Note:
        - Automatic aliases (such as "JS" = "JavaScript" or
          "ML" = "Machine Learning") and fuzzy matching are not performed.
        - Internal whitespace is preserved (only leading/trailing whitespace
          is trimmed).
        - Skill proficiency levels are not evaluated in this version.

    Args:
        current_skills: A list (or tuple/set) of the student's existing skill
            names. None and unsupported input types are handled safely.
        required_skills: A list (or tuple/set) of skill names required for the
            target job role. None and unsupported input types are handled safely.

    Returns:
        dict[str, list[str]]: A dictionary with exactly three keys:
            - "matched_skills": Required skills present in current_skills.
            - "missing_skills": Required skills absent from current_skills.
            - "required_skills": Deduplicated list of valid required skills.
    """
    matched_skills: list[str] = []
    missing_skills: list[str] = []
    unique_required_skills: list[str] = []

    # Build a fast lookup set of normalized student skills.
    current_skill_keys = _build_skill_key_set(current_skills)

    # Track normalized required skills we have already processed
    # so duplicates are removed while keeping the first occurrence.
    seen_required_keys: set[str] = set()

    if isinstance(required_skills, (list, tuple, set)):
        for skill in required_skills:
            cleaned_skill = _clean_skill(skill)
            if cleaned_skill is None:
                continue

            skill_key = cleaned_skill.casefold()
            if skill_key in seen_required_keys:
                continue

            seen_required_keys.add(skill_key)
            unique_required_skills.append(cleaned_skill)

            # Check whether this required skill exists in the student's skills.
            if skill_key in current_skill_keys:
                matched_skills.append(cleaned_skill)
            else:
                missing_skills.append(cleaned_skill)

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "required_skills": unique_required_skills,
    }
