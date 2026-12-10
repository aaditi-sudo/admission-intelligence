import json
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

BASE = Path("data/extracted")
OUTPUT = Path("data/final")

OUTPUT.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# UNIVERSITY NAME MAPPING
# ============================================================

UNIVERSITY_NAMES = {

    "AMITY-2026":
        "Amity University",

    "BITSAT-2026_brochure":
        "BITS Pilani",

    "KIIT-2026":
        "KIIT University",

    "Manipal-2026":
        "Manipal University",

    "MIT_BROCHURE_anna_uni":
        "Anna University",

    "SRM-2026":
        "SRM Institute of Science and Technology",

    "VIT-2026":
        "Vellore Institute of Technology"
}


# ============================================================
# LOAD JSON
# ============================================================

def load(folder, filename):

    path = (
        BASE /
        folder /
        f"{filename}.json"
    )

    if not path.exists():
        return []

    try:

        with open(
            path,
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except (
        OSError,
        json.JSONDecodeError
    ):

        return []


# ============================================================
# COURSE ELIGIBILITY DATA
# ============================================================

eligibility_file = (
    BASE /
    "course_eligibility.json"
)

if eligibility_file.exists():

    with open(
        eligibility_file,
        encoding="utf-8"
    ) as f:

        eligibility_data = json.load(f)

else:

    eligibility_data = []


# ============================================================
# GROUP ELIGIBILITY BY UNIVERSITY
# ============================================================

eligibility_by_university = {}

for record in eligibility_data:

    university = record.get(
        "university",
        ""
    )

    if university:

        eligibility_by_university.setdefault(
            university,
            []
        ).append(record)


# ============================================================
# DETERMINE UNIVERSITIES FROM ACTUAL DATA
# ============================================================

university_records = {}

for records in eligibility_by_university.values():

    for record in records:

        university = record.get(
            "university"
        )

        source_file = record.get(
            "source_file",
            ""
        )

        if not university:
            continue

        if source_file:

            source_stem = Path(
                source_file
            ).stem

        else:

            source_stem = university

        university_records[
            source_stem
        ] = university


# ============================================================
# BUILD FINAL KNOWLEDGE BASE
# ============================================================

print("=" * 60)
print("FINAL KNOWLEDGE BASE BUILDER")
print("=" * 60)

built = 0


for source_stem, university in sorted(
    university_records.items()
):

    # --------------------------------------------
    # Prefer known clean university name
    # --------------------------------------------

    university_name = UNIVERSITY_NAMES.get(
        source_stem,
        university
    )


    # --------------------------------------------
    # Build KB
    # --------------------------------------------

    kb = {

        "university":
            university_name,

        "courses":
            load(
                "normalized_courses",
                source_stem
            ),

        "fees":
            load(
                "fees",
                source_stem
            ),

        "eligibility":
            eligibility_by_university.get(
                university_name,
                []
            ),

        "contacts":
            load(
                "contacts",
                source_stem
            ),

        "dates":
            load(
                "dates",
                source_stem
            ),

        "scholarships":
            load(
                "scholarships",
                source_stem
            )

    }


    # --------------------------------------------
    # Save
    # --------------------------------------------

    output_file = (
        OUTPUT /
        f"{source_stem}.json"
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            kb,
            f,
            indent=4,
            ensure_ascii=False
        )


    print(
        f"{source_stem} → {output_file}"
    )

    built += 1


# ============================================================
# COMPLETE
# ============================================================

print()
print("=" * 60)
print("FINAL KNOWLEDGE BASE COMPLETE")
print("=" * 60)

print(
    "Universities:",
    built
)

print(
    "Output:",
    OUTPUT
)