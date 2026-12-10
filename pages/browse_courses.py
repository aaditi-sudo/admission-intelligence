import streamlit as st
from services.college_data import CollegeService

service = CollegeService()

st.title("📚 Browse Courses")

search = st.text_input("Search Courses")

courses = service.get_all_courses()

for course in courses:

    if search.lower() not in course.lower():
        continue

    with st.expander(course):

        colleges = service.get_colleges_for_course(course)

        st.subheader("🏫 Offered By")

        for college in colleges:

            st.write("•", college)