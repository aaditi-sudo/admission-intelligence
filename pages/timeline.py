import re
from datetime import datetime

import streamlit as st
from streamlit_calendar import calendar

from services.college_data import CollegeService


service = CollegeService()


# ============================================================
# PAGE
# ============================================================

st.title("📅 Admission Timeline")

st.write(
    "Track important admission dates across all universities."
)


# ============================================================
# LOAD DATES
# ============================================================

all_dates = service.get_all_dates()


# ============================================================
# PARSE DATE
# ============================================================

def parse_date(value):

    if not value:
        return None

    value = str(
        value
    ).strip()

    formats = [

        "%d %B %Y",
        "%d %b %Y",

        "%B %d, %Y",
        "%b %d, %Y",

        "%d-%m-%Y",
        "%d/%m/%Y",
        "%d.%m.%Y",

        "%Y-%m-%d",

    ]


    for fmt in formats:

        try:

            return datetime.strptime(
                value,
                fmt
            )

        except ValueError:

            pass


    # Search inside longer strings
    patterns = [

        r"\b\d{1,2}\s+"
        r"(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+"
        r"\d{4}\b",

        r"\b(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+"
        r"\d{1,2},\s+\d{4}\b",

    ]


    for pattern in patterns:

        match = re.search(
            pattern,
            value,
            re.IGNORECASE
        )

        if match:

            for fmt in [
                "%d %B %Y",
                "%B %d, %Y"
            ]:

                try:

                    return datetime.strptime(
                        match.group(0),
                        fmt
                    )

                except ValueError:

                    pass


    return None


# ============================================================
# CLEAN RECORDS
# ============================================================

clean_dates = []


for item in all_dates:

    if not isinstance(
        item,
        dict
    ):
        continue


    university = str(
        item.get(
            "university",
            "Unknown University"
        )
    ).strip()


    category = str(
        item.get(
            "category",
            item.get(
                "type",
                "Important Date"
            )
        )
    ).strip()


    value = str(
        item.get(
            "value",
            item.get(
                "date",
                ""
            )
        )
    ).strip()


    context = str(
        item.get(
            "context",
            item.get(
                "details",
                ""
            )
        )
    ).strip()


    parsed = parse_date(
        value
    )


    if parsed is None:
        continue


    clean_dates.append({

        "university":
            university,

        "category":
            category
            or "Important Date",

        "value":
            value,

        "context":
            context,

        "date":
            parsed

    })


# ============================================================
# FILTERS
# ============================================================

universities = sorted({

    item["university"]

    for item in clean_dates

})


date_types = sorted({

    item["category"]

    for item in clean_dates

})


selected_university = st.selectbox(
    "University",
    ["All Universities"] + universities
)


selected_type = st.selectbox(
    "Date Type",
    ["All Types"] + date_types
)


# ============================================================
# APPLY FILTERS
# ============================================================

filtered_dates = clean_dates


if selected_university != "All Universities":

    filtered_dates = [

        item

        for item in filtered_dates

        if item["university"]
        == selected_university

    ]


if selected_type != "All Types":

    filtered_dates = [

        item

        for item in filtered_dates

        if item["category"]
        == selected_type

    ]


# ============================================================
# CALENDAR EVENTS
# ============================================================

events = []


for index, item in enumerate(
    filtered_dates
):

    events.append({

        "id":
            str(index),

        "title":
            item["category"],

        "start":
            item["date"].strftime(
                "%Y-%m-%d"
            ),

        "allDay":
            True,

        "extendedProps": {

            "university":
                item["university"],

            "category":
                item["category"],

            "date":
                item["value"],

            "context":
                item["context"]

        }

    })


# ============================================================
# CALENDAR
# ============================================================

calendar_options = {

    "initialView":
        "dayGridMonth",

    "editable":
        False,

    "selectable":
        False,

    "headerToolbar": {

        "left":
            "today prev,next",

        "center":
            "title",

        "right":
            "dayGridMonth,listMonth"

    },

    "height":
        700,

    "eventDisplay":
        "block",

    "dayMaxEvents":
        4,

}


calendar_result = calendar(

    events=events,

    options=calendar_options,

    callbacks=[
        "eventClick"
    ],

    key="admission_calendar"

)


# ============================================================
# CLICKED EVENT
# ============================================================

if (
    isinstance(
        calendar_result,
        dict
    )

    and calendar_result.get(
        "callback"
    ) == "eventClick"
):

    event = (
        calendar_result
        .get(
            "eventClick",
            {}
        )
        .get(
            "event",
            {}
        )
    )


    props = event.get(
        "extendedProps",
        {}
    )


    st.divider()

    st.subheader(
        "📌 Admission Event"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.write(
            f"**University**  \n"
            f"{props.get('university', 'Unknown')}"
        )


    with col2:

        st.write(
            f"**Date**  \n"
            f"{props.get('date', '')}"
        )


    st.write(
        f"**Type:** "
        f"{props.get('category', 'Important Date')}"
    )


    context = props.get(
        "context",
        ""
    )


    if context:

        with st.expander(
            "📖 View more information",
            expanded=True
        ):

            st.write(
                context
            )

    else:

        st.info(
            "No additional information was extracted "
            "for this admission event."
        )


# ============================================================
# SUMMARY
# ============================================================

st.divider()

st.caption(
    f"Showing {len(filtered_dates)} "
    f"admission event(s)."
)