import json
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "final"


# ============================================================
# COLLEGE SERVICE
# ============================================================

class CollegeService:

    def __init__(self):

        self.courses = []
        self.records = []
        self.colleges = []

        self.load_data()


    # ========================================================
    # LOAD ALL FINAL KNOWLEDGE-BASE FILES
    # ========================================================

    def load_data(self):

        self.courses = []
        self.records = []
        self.colleges = []

        files = sorted(
            DATA_DIR.glob("*.json")
        )

        for file in files:

            try:

                with open(
                    file,
                    encoding="utf-8"
                ) as f:

                    data = json.load(f)

            except (
                OSError,
                json.JSONDecodeError
            ):

                continue


            if not isinstance(data, dict):
                continue


            # =================================================
            # UNIVERSITY
            # =================================================

            university = data.get(
                "university",
                file.stem
            )

            if (
                university
                and university not in self.colleges
            ):

                self.colleges.append(
                    university
                )


            # =================================================
            # COURSES / ELIGIBILITY
            # =================================================

            eligibility_data = data.get(
                "eligibility",
                []
            )

            if isinstance(
                eligibility_data,
                list
            ):

                for item in eligibility_data:

                    if not isinstance(
                        item,
                        dict
                    ):

                        continue


                    course = dict(item)

                    course["university"] = (
                        course.get(
                            "university",
                            university
                        )
                    )

                    self.courses.append(
                        course
                    )


                    # -----------------------------------------
                    # IMPORTANT:
                    # Also expose courses as records so the
                    # existing Browse Colleges page can display
                    # them using get_entities(..., "course").
                    # -----------------------------------------

                    self.records.append({

                        "university":
                            course["university"],

                        "entity_type":
                            "course",

                        "category":
                            course.get(
                                "degree",
                                "course"
                            ),

                        "value":
                            course.get(
                                "course",
                                ""
                            ),

                        "degree":
                            course.get(
                                "degree",
                                ""
                            ),

                        "field":
                            course.get(
                                "field",
                                ""
                            ),

                        "eligibility":
                            course.get(
                                "eligibility",
                                []
                            )

                    })


            # =================================================
            # FEES
            # =================================================

            fees = data.get(
                "fees",
                []
            )

            if isinstance(
                fees,
                list
            ):

                for item in fees:

                    if isinstance(
                        item,
                        dict
                    ):

                        record = dict(item)

                    else:

                        record = {
                            "value": str(item)
                        }


                    record["university"] = (
                        university
                    )

                    record["entity_type"] = (
                        "fee"
                    )


                    if "category" not in record:

                        record["category"] = (
                            record.get(
                                "type",
                                "fee"
                            )
                        )


                    if "value" not in record:

                        record["value"] = (
                            record.get(
                                "amount",
                                record.get(
                                    "details",
                                    ""
                                )
                            )
                        )


                    self.records.append(
                        record
                    )


            # =================================================
            # DATES
            # =================================================

            dates = data.get(
                "dates",
                []
            )

            if isinstance(
                dates,
                list
            ):

                for item in dates:

                    if isinstance(
                        item,
                        dict
                    ):

                        record = dict(item)

                    else:

                        record = {
                            "value": str(item)
                        }


                    record["university"] = (
                        university
                    )

                    record["entity_type"] = (
                        "date"
                    )


                    if "category" not in record:

                        record["category"] = (
                            record.get(
                                "type",
                                "date"
                            )
                        )


                    if "value" not in record:

                        record["value"] = (
                            record.get(
                                "date",
                                record.get(
                                    "details",
                                    ""
                                )
                            )
                        )


                    self.records.append(
                        record
                    )


            # =================================================
            # SCHOLARSHIPS
            # =================================================

            scholarships = data.get(
                "scholarships",
                []
            )

            if isinstance(
                scholarships,
                list
            ):

                for item in scholarships:

                    if isinstance(
                        item,
                        dict
                    ):

                        record = dict(item)

                    else:

                        record = {
                            "value": str(item)
                        }


                    record["university"] = (
                        university
                    )

                    record["entity_type"] = (
                        "scholarship"
                    )


                    if "category" not in record:

                        record["category"] = (
                            record.get(
                                "name",
                                "scholarship"
                            )
                        )


                    if "value" not in record:

                        record["value"] = (
                            record.get(
                                "details",
                                record.get(
                                    "name",
                                    ""
                                )
                            )
                        )


                    self.records.append(
                        record
                    )


            # =================================================
            # CONTACTS
            # =================================================

            contacts = data.get(
                "contacts",
                {}
            )

            if isinstance(
                contacts,
                dict
            ):

                for email in contacts.get(
                    "emails",
                    []
                ):

                    self.records.append({

                        "university":
                            university,

                        "entity_type":
                            "email",

                        "category":
                            "email",

                        "value":
                            email

                    })


                for phone in contacts.get(
                    "phones",
                    []
                ):

                    self.records.append({

                        "university":
                            university,

                        "entity_type":
                            "phone",

                        "category":
                            "phone",

                        "value":
                            phone

                    })


                for website in contacts.get(
                    "websites",
                    []
                ):

                    self.records.append({

                        "university":
                            university,

                        "entity_type":
                            "url",

                        "category":
                            "website",

                        "value":
                            website

                    })


    # ========================================================
    # COLLEGES
    # ========================================================

    def get_all_colleges(self):

        return sorted(
            self.colleges
        )


    # ========================================================
    # RECORDS
    # ========================================================

    def get_records_for_college(
        self,
        college
    ):

        return [

            record

            for record in self.records

            if record.get(
                "university"
            ) == college

        ]


    # ========================================================
    # GENERIC ENTITIES
    # ========================================================

    def get_entities(
        self,
        college,
        entity_type
    ):

        return [

            record

            for record in self.records

            if (
                (
                    college is None
                    or record.get(
                        "university"
                    ) == college
                )

                and record.get(
                    "entity_type"
                ) == entity_type
            )

        ]


    # ========================================================
    # COURSES
    # ========================================================

    def get_all_courses(self):

        return sorted({

            course.get(
                "course",
                ""
            )

            for course in self.courses

            if course.get(
                "course"
            )

        })


    def get_colleges_for_course(
        self,
        course
    ):

        colleges = set()

        for record in self.courses:

            if record.get(
                "course"
            ) == course:

                university = record.get(
                    "university"
                )

                if university:

                    colleges.add(
                        university
                    )

        return sorted(
            colleges
        )


    def get_courses(
        self,
        college
    ):

        return [

            {
                "value":
                    course.get(
                        "course",
                        ""
                    ),

                "university":
                    course.get(
                        "university",
                        college
                    ),

                "degree":
                    course.get(
                        "degree",
                        ""
                    ),

                "field":
                    course.get(
                        "field",
                        ""
                    ),

                "eligibility":
                    course.get(
                        "eligibility",
                        []
                    )

            }

            for course in self.courses

            if course.get(
                "university"
            ) == college

        ]


    # ========================================================
    # EXISTING METHODS
    # ========================================================

    def get_exams(
        self,
        college
    ):

        return self.get_entities(
            college,
            "exam"
        )


    def get_fees(
        self,
        college
    ):

        return self.get_entities(
            college,
            "fee"
        )


    def get_dates(
        self,
        college
    ):

        return self.get_entities(
            college,
            "date"
        )


    def get_eligibility(
        self,
        college
    ):

        return [

            course

            for course in self.courses

            if course.get(
                "university"
            ) == college

        ]


    def get_scholarships(
        self,
        college
    ):

        return self.get_entities(
            college,
            "scholarship"
        )


    def get_hostels(
        self,
        college
    ):

        return self.get_entities(
            college,
            "hostel"
        )


    def get_all_dates(self):

        return self.get_entities(
            None,
            "date"
        )