
import json

from modules.recommendation import recommend_courses


# Load course data
with open("data/courses.json", "r") as file:
    available_courses = json.load(file)


# Test 1: Normal recommendation
missing_skills = ["Statistics", "Power BI"]

result = recommend_courses(missing_skills, available_courses)

print("\nTEST 1: Normal Recommendation")
for course in result:
    print(course["title"], "-", course["url"])


# Test 2: Case-insensitive matching
missing_skills = ["statistics", "POWER BI"]

result = recommend_courses(missing_skills, available_courses)

print("\nTEST 2: Case-insensitive Matching")
for course in result:
    print(course["title"])


# Test 3: No matching course
missing_skills = ["Machine Learning"]

result = recommend_courses(missing_skills, available_courses)

print("\nTEST 3: No Matching Course")
print(result)


# Test 4: Empty missing skills
missing_skills = []

result = recommend_courses(missing_skills, available_courses)

print("\nTEST 4: Empty Missing Skills")
print(result)


# Test 5: Duplicate prevention
duplicate_courses = available_courses + [
    available_courses[0]
]

result = recommend_courses(
    ["Statistics"],
    duplicate_courses
)

print("\nTEST 5: Duplicate Prevention")
for course in result:
    print(course["title"])
