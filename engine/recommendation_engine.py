import json
from pathlib import Path


# ============================================================
# PATH
# ============================================================

ELIGIBILITY_FILE = Path(
    "data/extracted/course_eligibility.json"
)


# ============================================================
# LOAD COURSE DATA
# ============================================================

def load_courses():

    with open(
        ELIGIBILITY_FILE,
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    return data


# ============================================================
# CALCULATE SCORE + EXPLANATION
# ============================================================

def calculate_score(student, course):

    score = 0

    reasons = []

    course_name = course.get(
        "course",
        ""
    )

    degree = course.get(
        "degree",
        ""
    )

    field = course.get(
        "field",
        ""
    )

    course_text = (
        course_name + " " +
        degree + " " +
        field
    ).lower()


    # ========================================================
    # DEGREE MATCH
    # ========================================================

    preferred_degree = student.get(
        "degree",
        ""
    ).strip().lower()

    if (
        preferred_degree
        and preferred_degree in degree.lower()
    ):

        score += 30

        reasons.append({
            "label": "Degree match",
            "points": 30,
            "details":
                f"Your preferred degree ({student.get('degree')}) "
                f"matches this course."
        })


    # ========================================================
    # INTEREST MATCH
    # ========================================================

    interests = student.get(
        "interests",
        []
    )

    matched_interests = []

    for interest in interests:

        interest_clean = (
            interest.strip()
        )

        interest_lower = (
            interest_clean.lower()
        )

        exact_match = (
            interest_lower in course_text
        )

        word_points = 0

        if not exact_match:

            for word in interest_lower.split():

                if (
                    len(word) >= 4
                    and word in course_text
                ):

                    word_points += 5

        if exact_match:

            score += 40

            matched_interests.append(
                interest_clean
            )

        elif word_points > 0:

            score += word_points

            matched_interests.append(
                interest_clean
            )


    if matched_interests:

        # Avoid making the explanation misleading by saying
        # "40 points" when multiple interests contributed.

        reasons.append({

            "label":
                "Interest match",

            "points":
                sum(
                    40
                    if interest.lower() in course_text
                    else sum(
                        5
                        for word in interest.lower().split()
                        if (
                            len(word) >= 4
                            and word in course_text
                        )
                    )
                    for interest in matched_interests
                ),

            "details":
                "Matches your interests: "
                + ", ".join(
                    matched_interests
                )

        })


    # ========================================================
    # ELIGIBILITY DATA AVAILABLE
    # ========================================================

    eligibility = course.get(
        "eligibility",
        []
    )

    if eligibility:

        score += 10

        reasons.append({

            "label":
                "Admission information available",

            "points":
                10,

            "details":
                "Detailed eligibility information "
                "is available for this course."

        })


    return score, reasons


# ============================================================
# RECOMMEND COURSES
# ============================================================

def recommend_courses(
    student,
    top_n=10
):

    courses = load_courses()

    recommendations = []

    for course in courses:

        # Safety check
        if not isinstance(
            course,
            dict
        ):
            continue


        score, reasons = calculate_score(
            student,
            course
        )


        recommendations.append({

            "university":
                course.get(
                    "university",
                    "Unknown"
                ),

            "course":
                course.get(
                    "course",
                    "Unknown"
                ),

            "degree":
                course.get(
                    "degree",
                    "Unknown"
                ),

            "field":
                course.get(
                    "field",
                    "Unknown"
                ),

            # Keep eligibility in the backend if other
            # parts of the application need it.
            # It will no longer be displayed on the
            # recommendation page.

            "eligibility":
                course.get(
                    "eligibility",
                    []
                ),

            "score":
                score,

            "reasons":
                reasons

        })


    recommendations.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return recommendations[:top_n]


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    student = {

        "degree":
            "B.Tech",

        "interests": [
            "Computer Science",
            "Artificial Intelligence",
            "Data Science"
        ]

    }


    courses = load_courses()


    print()
    print("=" * 60)
    print("ADMISSION RECOMMENDATION ENGINE")
    print("=" * 60)

    print(
        f"Courses loaded : {len(courses)}"
    )


    results = recommend_courses(
        student,
        top_n=10
    )


    print()
    print("TOP RECOMMENDATIONS")
    print("-" * 60)


    for i, result in enumerate(
        results,
        start=1
    ):

        print()

        print(
            f"{i}. {result['course']}"
        )

        print(
            f"   University : "
            f"{result['university']}"
        )

        print(
            f"   Degree     : "
            f"{result['degree']}"
        )

        print(
            f"   Field      : "
            f"{result['field']}"
        )

        print(
            f"   Score      : "
            f"{result['score']}"
        )

        print(
            "   Why it matched:"
        )

        for reason in result["reasons"]:

            print(
                f"      +{reason['points']} "
                f"{reason['label']}: "
                f"{reason['details']}"
            )


    print()
    print("=" * 60)
    print("RECOMMENDATION ENGINE WORKING")
    print("=" * 60)