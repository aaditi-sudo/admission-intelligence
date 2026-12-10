import streamlit as st
from services.college_data import CollegeService


service = CollegeService()


# ============================================================
# PAGE
# ============================================================

st.title("🏫 Browse Colleges")

search = st.text_input(
    "Search Colleges"
)


# ============================================================
# GET COLLEGES
# ============================================================

colleges = service.get_all_colleges()


# ============================================================
# DISPLAY COLLEGES
# ============================================================

for college in colleges:

    if search.lower() not in college.lower():
        continue


    with st.expander(college):

        # ====================================================
        # COURSES
        # ====================================================

        courses = service.get_entities(
            college,
            "course"
        )

        if courses:

            st.subheader("📚 Courses")

            shown_courses = set()

            for course in courses:

                value = course.get(
                    "value",
                    ""
                ).strip()

                if not value:
                    continue

                if value in shown_courses:
                    continue

                shown_courses.add(value)

                degree = course.get(
                    "degree",
                    ""
                )

                field = course.get(
                    "field",
                    ""
                )

                if degree or field:

                    st.write(
                        f"**{value}**"
                    )

                    details = []

                    if degree:
                        details.append(
                            f"Degree: {degree}"
                        )

                    if field:
                        details.append(
                            f"Field: {field}"
                        )

                    st.caption(
                        " | ".join(details)
                    )

                else:

                    st.write(
                        "•",
                        value
                    )


    

        # ====================================================
        # FEES
        # ====================================================

        fees = service.get_fees(
            college
        )

        if fees:

            st.subheader("💰 Fees")

            shown = set()

            for fee in fees:

                category = str(
                    fee.get(
                        "category",
                        "Fee"
                    )
                ).strip()

                value = str(
                    fee.get(
                        "value",
                        ""
                    )
                ).strip()

                if not value:
                    continue

                key = (
                    category.lower(),
                    value.lower()
                )

                if key in shown:
                    continue

                shown.add(key)

                st.write(
                    f"**{category.title()}** : {value}"
                )


      

        # ====================================================
        # IMPORTANT DATES
        # ====================================================

        dates = service.get_dates(
            college
        )

        if dates:

            st.subheader("📅 Important Dates")

            shown = set()

            for date in dates:

                category = str(
                    date.get(
                        "category",
                        "Date"
                    )
                ).strip()

                value = str(
                    date.get(
                        "value",
                        ""
                    )
                ).strip()

                if not value:
                    continue

                key = (
                    category.lower(),
                    value.lower()
                )

                if key in shown:
                    continue

                shown.add(key)

                st.write(
                    f"**{category.title()}** : {value}"
                )


        # ====================================================
        # CONTACTS
        # ====================================================

        emails = service.get_entities(
            college,
            "email"
        )

        phones = service.get_entities(
            college,
            "phone"
        )

        websites = service.get_entities(
            college,
            "url"
        )

        if emails or phones or websites:

            st.subheader("📞 Contact")

            for email in emails:

                value = email.get(
                    "value",
                    ""
                ).strip()

                if value:
                    st.write(
                        f"Email: {value}"
                    )

            for phone in phones:

                value = phone.get(
                    "value",
                    ""
                ).strip()

                if value:
                    st.write(
                        f"Phone: {value}"
                    )

            for website in websites:

                value = website.get(
                    "value",
                    ""
                ).strip()

                if value:
                    st.write(
                        f"Website: {value}"
                    )