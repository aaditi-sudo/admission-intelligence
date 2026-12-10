import streamlit as st

st.set_page_config(
    page_title="Admission Intelligence",
    page_icon="🎓",
    layout="wide"
)

pg = st.navigation([
    st.Page(
        "pages/home.py",
        title="Home",
        icon="🏠"
    ),

    st.Page(
        "pages/browse_colleges.py",
        title="Browse Colleges",
        icon="🏫"
    ),

    st.Page(
        "pages/browse_courses.py",
        title="Browse Courses",
        icon="📚"
    ),

    st.Page(
        "pages/timeline.py",
        title="Timeline",
        icon="📅"
    ),

    st.Page(
        "pages/recommend.py",
        title="Find Colleges",
        icon="🎯"
    ),

    st.Page(
        "pages/admission_info.py",
        title="Admission Info",
        icon="🎓"
    ),
    st.Page(
        "pages/course_details.py",
        title="Course Details",
        icon="📖"
    )
])

pg.run()