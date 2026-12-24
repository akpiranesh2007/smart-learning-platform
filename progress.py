
def calculate_progress(completed_count, total_count):
    """
    Calculate course completion percentage.
    Returns 0 if total_count is zero.
    """

    if total_count == 0:
        return 0

    percentage = (completed_count / total_count) * 100

    return round(percentage, 2)


def build_progress_report(
    current_skills,
    required_skills,
    missing_skills,
    recommended_courses,
    completed_count,
    total_count,
    assessment_scores
):
    """
    Build a learner progress report.
    """

    total_skills = len(required_skills)

    matched_skills = len(
        set(current_skills) & set(required_skills)
    )

    pending_courses = total_count - completed_count

    progress_percentage = calculate_progress(
        completed_count,
        total_count
    )

    if assessment_scores:
        average_assessment_score = round(
            sum(assessment_scores) / len(assessment_scores),
            2
        )
    else:
        average_assessment_score = 0

    report = {
        "total_skills": total_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "recommended_courses": recommended_courses,
        "completed_courses": completed_count,
        "pending_courses": pending_courses,
        "progress_percentage": progress_percentage,
        "average_assessment_score": average_assessment_score
    }

    return report
