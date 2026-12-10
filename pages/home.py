import streamlit as st

from services.college_data import CollegeService


# ============================================================
# PAGE CONFIG
# ============================================================

st.title("🎓 Admission Intelligence")

st.write(
    "Explore colleges, courses, entrance exams, scholarships, "
    "hostel information and admission timelines — all in one place."
)


# ============================================================
# LOAD DATA
# ============================================================
service = CollegeService()



# ============================================================
# STATISTICS
# ============================================================

colleges = service.get_all_colleges()
courses = service.get_all_courses()
dates = service.get_all_dates()

all_exams = set()
all_scholarships = set()
all_hostels = set()

for college in colleges:

    for exam in service.get_exams(college):
        all_exams.add(exam["value"])

    for scholarship in service.get_scholarships(college):
        all_scholarships.add(scholarship["value"])

    for hostel in service.get_hostels(college):
        all_hostels.add(hostel["value"])


# ============================================================
# DASHBOARD STATS
# ============================================================

st.subheader("📊 Admission Database")

stat1, stat2, stat3 = st.columns(3)

with stat1:
    st.metric(
        "🏫 Colleges",
        len(colleges)
    )

with stat2:
    st.metric(
        "📚 Courses",
        len(courses)
    )

with stat3:
    st.metric(
        "📝 Entrance Exams",
        len(all_exams)
    )


stat4, stat5, stat6 = st.columns(3)

with stat4:
    st.metric(
        "💰 Scholarships",
        len(all_scholarships)
    )

with stat5:
    st.metric(
        "🏠 Hostel Records",
        len(all_hostels)
    )

with stat6:
    st.metric(
        "📅 Important Dates",
        len(dates)
    )


st.divider()


# ============================================================
# WHAT YOU CAN DO
# ============================================================

st.subheader("🔎 Explore Admission Options")

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown("### 🏫 Browse Colleges")

    st.write(
        "Explore universities and view their courses, "
        "exams, fees, eligibility, scholarships and hostel information."
    )

    if st.button(
        "Explore Colleges →",
        use_container_width=True
    ):
        st.switch_page("pages/browse_colleges.py")


with col2:

    st.markdown("### 📚 Browse Courses")

    st.write(
        "Search through courses offered by the universities "
        "in the admission database."
    )

    if st.button(
        "Explore Courses →",
        use_container_width=True
    ):
        st.switch_page("pages/browse_courses.py")


with col3:

    st.markdown("### 🎯 Find Your Best Match")

    st.write(
        "Get personalized course recommendations based on "
        "your degree, interests and university preferences."
    )

    if st.button(
        "Get Recommendations →",
        use_container_width=True
    ):
        st.switch_page("pages/recommend.py")


st.divider()


# ============================================================
# FEATURES
# ============================================================

st.subheader("✨ What Admission Intelligence Offers")

feature1, feature2 = st.columns(2)

with feature1:

    st.markdown("#### 🤖 Personalized Recommendations")

    st.write(
        "Our hybrid recommendation system combines semantic "
        "similarity, interest matching and university preferences "
        "to identify courses that best fit your profile."
    )

    st.markdown("#### 🏫 College Intelligence")

    st.write(
        "Compare colleges using information about courses, "
        "entrance exams, fees, eligibility, scholarships and hostels."
    )


with feature2:

    st.markdown("#### 📅 Admission Timeline")

    st.write(
        "Keep track of important admission dates and deadlines "
        "across the available universities."
    )

    st.markdown("#### 📚 Course Discovery")

    st.write(
        "Search and discover hundreds of courses across "
        "different disciplines and universities."
    )


st.divider()


# ============================================================
# QUICK START
# ============================================================

st.subheader("🚀 Quick Start")

st.info(
    "New here? Start with **Find Your Best Match** to enter your "
    "academic profile and receive personalized course recommendations."
)