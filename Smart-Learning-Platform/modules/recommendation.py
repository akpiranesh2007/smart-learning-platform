def recommend_courses(missing_skills, available_courses):

    recommended_courses = []
    recommended_titles = set()

    for skill in missing_skills:

        for course in available_courses:

            if course["skill"].strip().lower() == skill.strip().lower():

                title = course["title"].strip().lower()

                if title not in recommended_titles:

                    recommended_courses.append(course)
                    recommended_titles.add(title)

    return recommended_courses