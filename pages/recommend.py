import streamlit as st

from engine.recommendation_engine import recommend_courses


# ============================================================
# PAGE
# ============================================================

st.title("🎯 Find Colleges")

st.write(
    "Tell us what you want to study and we'll recommend "
    "courses and universities that match your interests."
)


# ============================================================
# STUDENT INPUT
# ============================================================

degree = st.selectbox(
    "Preferred Degree",
    [
        "B.Tech",
        "BE",
        "B.Sc",
        "BBA",
        "B.Com",
        "MBA",
        "M.Tech",
        "M.Sc",
        "ME",
        "MCA",
        "Ph.D"
    ]
)


interests = st.multiselect(
    "What are you interested in?",
    [
        "Computer Science",
        "Artificial Intelligence",
        "Data Science",
        "Cyber Security",
        "Biotechnology",
        "Electronics",
        "Mechanical Engineering",
        "Civil Engineering",
        "Aerospace Engineering",
        "Robotics",
        "Business",
        "Finance",
        "Psychology",
        "Neurosciences",
        "Environmental Science",
        "Physics",
        "Chemistry",
        "Mathematics"
    ]
)


top_n = st.slider(
    "Number of recommendations",
    5,
    15,
    10
)


# ============================================================
# FIND COURSES
# ============================================================

if st.button(
    "🔎 Find My Recommendations",
    type="primary"
):

    if not interests:

        st.warning(
            "Please select at least one interest."
        )

    else:

        student = {
            "degree": degree,
            "interests": interests
        }

        results = recommend_courses(
            student,
            top_n=top_n
        )

        st.session_state["recommendation_results"] = results


# ============================================================
# DISPLAY RESULTS
# ============================================================

results = st.session_state.get(
    "recommendation_results",
    []
)


if results:

    st.header("Your Recommendations")

    for index, result in enumerate(
        results,
        start=1
    ):

        st.subheader(
            f"{index}. {result['course']}"
        )


        # ====================================================
        # BASIC INFORMATION
        # ====================================================

        col1, col2, col3 = st.columns(3)


        with col1:

            st.write(
                f"**University**  \n"
                f"{result['university']}"
            )


        with col2:

            st.write(
                f"**Degree**  \n"
                f"{result['degree']}"
            )


        with col3:

            st.metric(
                "Match Score",
                f"{result['score']}/100"
            )


        # ====================================================
        # EXPLAINABILITY
        # ====================================================

        with st.expander(
            "💡 Why this is a good match"
        ):

            reasons = result.get(
                "reasons",
                []
            )


            if not reasons:

                st.write(
                    "No specific match factors "
                    "were identified."
                )

            else:

                for reason in reasons:

                    points = reason.get(
                        "points",
                        0
                    )

                    label = reason.get(
                        "label",
                        "Match factor"
                    )

                    details = reason.get(
                        "details",
                        ""
                    )

                    st.markdown(
                        f"**+{points} points — {label}**"
                    )

                    st.write(
                        details
                    )


            st.divider()


            st.caption(
                "The score is based on degree preference, "
                "interest alignment, and availability "
                "of admission information."
            )


        # ====================================================
        # COURSE DETAILS
        # ====================================================

        if st.button(
            "📖 View course details →",
            key=f"course_details_{index}"
        ):

            st.session_state[
                "selected_course"
            ] = result

            st.switch_page(
                "pages/course_details.py"
            )


        st.divider()