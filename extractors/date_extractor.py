import json
import re
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

INPUT_FOLDER = Path("data/cleaned_text")
OUTPUT_FOLDER = Path("data/extracted/dates")

OUTPUT_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# DATE PATTERNS
# ============================================================

DATE_PATTERNS = [

    # 30 November 2026
    r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",

    # November 30, 2026
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b",

    # 30 Nov 2026
    r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.?\s+\d{4}\b",

    # 30-11-2026 / 30/11/2026
    r"\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b",

    # 2026-11-30
    r"\b\d{4}-\d{1,2}-\d{1,2}\b",

    # 30.11.2026
    r"\b\d{1,2}\.\d{1,2}\.\d{4}\b",
]


# ============================================================
# ADMISSION CONTEXT
# ============================================================

ADMISSION_KEYWORDS = [

    "admission",
    "application",
    "apply",
    "registration",
    "registrations",
    "deadline",
    "last date",
    "last day",
    "entrance",
    "exam",
    "examination",
    "counselling",
    "counseling",
    "merit",
    "result",
    "interview",
    "orientation",
    "semester",
    "joining",
    "commencement",
    "classes",
    "course",
    "programme",
    "program",
    "application form",
    "fee payment",
    "document verification",
    "reporting",
    "submission",
    "registration deadline",
    "application deadline",

]


# ============================================================
# DATE TYPE
# ============================================================

def get_date_type(text):

    lower = text.lower()

    if (
        "last date" in lower
        or "deadline" in lower
        or "closing" in lower
    ):
        return "Application Deadline"

    if (
        "application" in lower
        or "apply" in lower
        or "registration" in lower
    ):
        return "Application / Registration"

    if (
        "entrance" in lower
        or "exam" in lower
        or "examination" in lower
    ):
        return "Entrance Exam"

    if (
        "result" in lower
        or "merit" in lower
    ):
        return "Result / Merit"

    if (
        "counselling" in lower
        or "counseling" in lower
    ):
        return "Counselling"

    if (
        "interview" in lower
    ):
        return "Interview"

    if (
        "orientation" in lower
    ):
        return "Orientation"

    if (
        "commencement" in lower
        or "classes" in lower
        or "joining" in lower
    ):
        return "Classes / Commencement"

    if (
        "fee payment" in lower
    ):
        return "Fee Payment"

    if (
        "document verification" in lower
        or "verification" in lower
    ):
        return "Document Verification"

    if (
        "reporting" in lower
    ):
        return "Reporting"

    return "Important Date"


# ============================================================
# CHECK YEAR
# ============================================================

def is_relevant_year(date_text):

    years = re.findall(
        r"\b(20\d{2})\b",
        date_text
    )

    if not years:
        return False

    for year in years:

        if year in {
            "2025",
            "2026",
            "2027"
        }:

            return True

    return False


# ============================================================
# CHECK ADMISSION CONTEXT
# ============================================================

def has_admission_context(text):

    lower = text.lower()

    return any(
        keyword in lower
        for keyword in ADMISSION_KEYWORDS
    )


# ============================================================
# EXTRACT DATES
# ============================================================

def extract_dates(text):

    lines = text.splitlines()

    results = []

    seen = set()

    for index, line in enumerate(lines):

        line = " ".join(
            line.split()
        ).strip()

        if not line:
            continue


        # ----------------------------------------------------
        # Look for dates in current line
        # ----------------------------------------------------

        matches = []

        for pattern in DATE_PATTERNS:

            matches.extend(
                re.findall(
                    pattern,
                    line,
                    flags=re.IGNORECASE
                )
            )


        if not matches:
            continue


        # ----------------------------------------------------
        # Build surrounding context
        # ----------------------------------------------------

        start = max(
            0,
            index - 2
        )

        end = min(
            len(lines),
            index + 3
        )

        context_lines = []

        for surrounding_line in lines[start:end]:

            surrounding_line = " ".join(
                surrounding_line.split()
            ).strip()

            if surrounding_line:

                context_lines.append(
                    surrounding_line
                )


        context = " ".join(
            context_lines
        )


        # ----------------------------------------------------
        # Admission relevance
        # ----------------------------------------------------

        relevant = (
            has_admission_context(
                line
            )
            or has_admission_context(
                context
            )
        )


        if not relevant:
            continue


        # ----------------------------------------------------
        # Process each date
        # ----------------------------------------------------

        for date_value in matches:

            date_value = date_value.strip()

            if not is_relevant_year(
                date_value
            ):
                continue


            date_type = get_date_type(
                context
            )


            record = {

                "category":
                    date_type,

                "value":
                    date_value,

                "context":
                    context

            }


            key = (
                date_type.lower(),
                date_value.lower(),
                context.lower()
            )


            if key in seen:
                continue


            seen.add(key)

            results.append(
                record
            )


    return results


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("ADMISSION DATE EXTRACTION PIPELINE")
    print("=" * 60)

    files = sorted(
        INPUT_FOLDER.glob("*.txt")
    )

    total = 0

    for file in files:

        text = file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        dates = extract_dates(
            text
        )


        output_file = (
            OUTPUT_FOLDER /
            f"{file.stem}.json"
        )


        with open(
            output_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                dates,
                f,
                indent=4,
                ensure_ascii=False
            )


        print(
            f"{file.stem}: "
            f"{len(dates)} dates"
        )

        total += len(dates)


    print()
    print("=" * 60)
    print("DATE EXTRACTION COMPLETE")
    print("=" * 60)

    print(
        "Total extracted dates:",
        total
    )


if __name__ == "__main__":

    main()