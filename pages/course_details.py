import streamlit as st
from services.college_data import CollegeService


service = CollegeService()


# ============================================================
# GET SELECTED COURSE
# ============================================================

course = st.session_state.get(
    "selected_course"
)


# ============================================================
# VALIDATE
# ============================================================

if not course:

    st.warning(
        "No course was selected."
    )

    if st.button(
        "← Back to Find Colleges"
    ):

        st.switch_page(
            "pages/recommend.py"
        )

    st.stop()


university = course.get(
    "university",
    "Unknown University"
)

course_name = course.get(
    "course",
    "Unknown Course"
)


# ============================================================
# PAGE HEADER
# ============================================================

st.title("📖 Course Details")

st.caption(
    university
)

st.header(
    course_name
)


# ============================================================
# BASIC INFORMATION
# ============================================================

col1, col2, col3 = st.columns(3)


with col1:

    st.metric(
        "University",
        university
    )


with col2:

    st.metric(
        "Degree",
        course.get(
            "degree",
            "Not available"
        )
    )


with col3:

    st.metric(
        "Field",
        course.get(
            "field",
            "Not available"
        )
    )


# ============================================================
# MATCH SCORE
# ============================================================

score = course.get(
    "score"
)

if score is not None:

    st.metric(
        "Your Match Score",
        f"{score}/100"
    )


# ============================================================
# WHY IT MATCHED
# ============================================================

reasons = course.get(
    "reasons",
    []
)

if reasons:

    st.subheader(
        "💡 Why this course matched"
    )

    for reason in reasons:

        st.markdown(
            f"**+{reason.get('points', 0)} points — "
            f"{reason.get('label', 'Match factor')}**"
        )

        st.write(
            reason.get(
                "details",
                ""
            )
        )


st.divider()


# ============================================================
# ELIGIBILITY
# ============================================================

eligibility = course.get(
    "eligibility",
    []
)


st.subheader(
    "🎓 Eligibility"
)


if eligibility:

    shown = set()

    for item in eligibility:

        item = str(
            item
        ).strip()

        if not item:
            continue

        key = item.lower()

        if key in shown:
            continue

        shown.add(
            key
        )

        st.write(
            "•",
            item
        )

else:

    st.info(
        "Detailed eligibility information "
        "is not available for this course."
    )


# ============================================================
# BACK
# ============================================================

st.divider()


if st.button(
    "← Back to Find Colleges"
):

    st.switch_page(
        "pages/recommend.py"
    )