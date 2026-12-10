import streamlit as st
from services.college_data import CollegeService


service = CollegeService()

st.title("🎓 Admission Information")
st.caption(
    "Detailed eligibility, scholarships, entrance exams, and hostel information."
)


# ============================================================
# COLLEGE SELECTOR
# ============================================================

colleges = service.get_all_colleges()

if not colleges:

    st.warning("No college data available.")
    st.stop()


college = st.selectbox(
    "Select College",
    colleges
)


st.divider()


# ============================================================
# ELIGIBILITY
# ============================================================

eligibility = service.get_eligibility(
    college
)

st.header("📋 Eligibility")

if not eligibility:

    st.info(
        "No eligibility information available for this college."
    )

else:

    for course in eligibility:

        course_name = course.get(
            "course",
            "Unknown Course"
        )

        requirements = course.get(
            "eligibility",
            []
        )

        if not requirements:
            continue

        with st.expander(course_name):

            shown = set()

            for requirement in requirements:

                requirement = str(
                    requirement
                ).strip()

                if not requirement:
                    continue

                key = requirement.lower()

                if key in shown:
                    continue

                shown.add(key)

                st.write(
                    "•",
                    requirement
                )


# ============================================================
# SCHOLARSHIPS
# ============================================================

scholarships = service.get_scholarships(
    college
)

st.header("🏆 Scholarships")

if not scholarships:

    st.info(
        "No scholarship information available for this college."
    )

else:

    for scholarship in scholarships:

        category = scholarship.get(
            "category",
            "Scholarship"
        )

        value = scholarship.get(
            "value",
            ""
        )

        if not value:
            continue

        st.markdown(
            f"**{category.title()}**"
        )

        st.write(value)


# ============================================================
# ENTRANCE EXAMS
# ============================================================

exams = service.get_exams(
    college
)

st.header("📝 Entrance Exams")

if not exams:

    st.info(
        "No entrance-exam information available."
    )

else:

    shown = set()

    for exam in exams:

        value = str(
            exam.get(
                "value",
                ""
            )
        ).strip()

        if not value:
            continue

        if value.lower() in shown:
            continue

        shown.add(
            value.lower()
        )

        st.write(
            "•",
            value
        )


# ============================================================
# HOSTEL
# ============================================================

hostels = service.get_hostels(
    college
)

st.header("🏠 Hostel")

if not hostels:

    st.info(
        "No hostel information available."
    )

else:

    shown = set()

    for hostel in hostels:

        value = str(
            hostel.get(
                "value",
                ""
            )
        ).strip()

        if not value:
            continue

        if value.lower() in shown:
            continue

        shown.add(
            value.lower()
        )

        st.write(
            "•",
            value
        )