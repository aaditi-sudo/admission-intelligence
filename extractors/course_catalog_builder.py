import json
import re
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

INPUT_FOLDER = Path("data/extracted/normalized_courses")
OUTPUT_FILE = Path("data/extracted/course_catalog.json")


# ============================================================
# UNIVERSITY NAME
# ============================================================

def get_university_name(filename):

    name = filename.stem

    mapping = {
        "AMITY-2026": "Amity University",
        "BITSAT-2026_brochure": "BITS Pilani",
        "CITKokrajhar-2026": "Central Institute of Technology Kokrajhar",
        "HNBGU-2026": "Hemvati Nandan Bahuguna Garhwal University",
        "IIST-2026": "Indian Institute of Space Science and Technology",
        "IITDelhi-2026": "IIT Delhi",
        "IITMadras-2026": "IIT Madras",
        "IITPalakkad-2026": "IIT Palakkad",
        "IITRoorkee-2026": "IIT Roorkee",
        "JCBoseUST-2026": "J.C. Bose University of Science and Technology",
        "KIIT-2026": "KIIT University",
        "Manipal-2026": "Manipal University",
        "MIT_BROCHURE_anna_uni": "Anna University",
        "MTIH-2026": "Mother Teresa Institute of Health Sciences",
        "NITCalicut-2026": "NIT Calicut",
        "NITK-2026": "NITK Surathkal",
        "NITWarangal-2026": "NIT Warangal",
        "Silicon-2026": "Silicon University",
        "SRM-2026": "SRM Institute of Science and Technology",
        "UD-2026": "University of Delhi",
    }

    return mapping.get(name, name)


# ============================================================
# DEGREE EXTRACTION
# ============================================================

def extract_degree(course):

    lower = course.lower().strip()

    degree_patterns = [
        (r"^b\.tech\b", "B.Tech"),
        (r"^btech\b", "B.Tech"),

        (r"^m\.tech\b", "M.Tech"),
        (r"^mtech\b", "M.Tech"),

        (r"^b\.e\b", "BE"),
        (r"^be\b", "BE"),

        (r"^m\.e\b", "ME"),
        (r"^me\b", "ME"),

        (r"^b\.sc\b", "B.Sc"),
        (r"^bsc\b", "B.Sc"),

        (r"^m\.sc\b", "M.Sc"),
        (r"^msc\b", "M.Sc"),

        (r"^b\.com\b", "B.Com"),
        (r"^bcom\b", "B.Com"),

        (r"^b\.pharm\b", "B.Pharm"),
        (r"^bpharm\b", "B.Pharm"),

        (r"^bba\b", "BBA"),
        (r"^mba\b", "MBA"),

        (r"^bca\b", "BCA"),
        (r"^mca\b", "MCA"),

        (r"^llm\b", "LLM"),
        (r"^ll\.m\b", "LLM"),

        (r"^ph\.d\b", "Ph.D"),
        (r"^phd\b", "Ph.D"),
    ]

    for pattern, degree in degree_patterns:

        if re.match(pattern, lower):

            return degree

    return "Unknown"


# ============================================================
# REMOVE DEGREE FROM COURSE NAME
# ============================================================

def extract_field(course, degree):

    field = course.strip()

    # Remove degree prefix
    field = re.sub(
        r"^(B\.Tech|BTech|M\.Tech|MTech|B\.E|BE|M\.E|ME|"
        r"B\.Sc|BSc|M\.Sc|MSc|B\.Com|BCom|B\.Pharm|BPharm|"
        r"BBA|MBA|BCA|MCA|LLM|LL\.M|Ph\.D|PhD)\s*",
        "",
        field,
        count=1,
        flags=re.IGNORECASE
    )

    # Remove surrounding brackets
    field = field.strip()

    if field.startswith("("):
        field = field[1:]

    field = field.rstrip(")]")

    # Remove common honours notation from the beginning
    field = re.sub(
        r"^Hons?\)?\s*[-:]?\s*",
        "",
        field,
        flags=re.IGNORECASE
    )

    # Remove obvious trailing OCR punctuation
    field = field.rstrip(".,;:/- ")

    return field.strip()
def clean_course_name(course):

    course = " ".join(course.split()).strip()

    # Remove trailing OCR punctuation
    course = course.rstrip(".,;:/- ")

    # Remove dangling opening brackets
    course = course.rstrip("(")

    # Normalize common degree formatting
    course = re.sub(r"^B\.E\b", "BE", course)
    course = re.sub(r"^M\.E\b", "ME", course)

    # Normalize B.Tech / M.Tech spacing
    course = re.sub(r"^BTech\b", "B.Tech", course)
    course = re.sub(r"^MTech\b", "M.Tech", course)

    # Remove years accidentally attached to course names
    course = re.sub(r"\s*\(\d{4}\)\s*$", "", course)
    course = re.sub(r"\s*-\d{2}\s*$", "", course)

    # Remove trailing OCR markers
    course = re.sub(r"\s*\[\s*$", "", course)

    return course.strip()

# ============================================================
# COURSE QUALITY CHECK
# ============================================================

def is_reasonable_course(course, field):

    if not course or not field:
        return False

    lower = course.lower()

    # Obvious OCR/prose garbage
    bad_phrases = [
        "programme",
        "programmes",
        "computer-based",
        "computer based",
        "admission",
        "eligibility",
        "candidate",
        "students",
        "university",
        "institute",
        "campus",
        "based on",
        "will be",
        "shall be",
        "taking a",
        "from the",
        "according to",
        "relevant fields",
    ]

    for phrase in bad_phrases:

        if phrase in lower:
            return False

    # Course should not be absurdly long
    if len(field.split()) > 8:
        return False

    # Reject obvious incomplete endings
    if field.lower().endswith(
        (
            "and",
            "or",
            "with",
            "from",
            "in",
            "of",
            "for",
            "the",
        )
    ):
        return False

    # Reject obvious metadata
    if re.search(r"\b\d{4}\b", field):
        return False

    return True


# ============================================================
# BUILD RECORD
# ============================================================

def build_record(course, university, source_file):

    course = clean_course_name(course)

    degree = extract_degree(course)

    field = extract_field(course, degree)

    if not is_reasonable_course(course, field):
        return None

    return {
        "university": university,
        "course": course,
        "degree": degree,
        "field": field,
        "source_file": source_file
    }


# ============================================================
# DEDUPLICATION
# ============================================================

def deduplicate(records):

    unique = []
    seen = set()

    for record in records:

        key = (
            record["university"].lower(),
            record["degree"].lower(),
            record["field"].lower()
        )

        if key not in seen:

            seen.add(key)
            unique.append(record)

    return unique


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("COURSE CATALOG BUILDER")
    print("=" * 60)

    records = []

    files = sorted(INPUT_FOLDER.glob("*.json"))

    if not files:

        print()
        print("No normalized course files found.")
        print("Run course_normalizer.py first.")
        return

    # --------------------------------------------------------
    # Process each university
    # --------------------------------------------------------

    for file in files:

        university = get_university_name(file)

        print()
        print("=" * 60)
        print(university)
        print("=" * 60)

        with open(
            file,
            "r",
            encoding="utf-8"
        ) as f:

            courses = json.load(f)

        before = len(records)

        for course in courses:

            record = build_record(
                course,
                university,
                file.name
            )

            if record:
                records.append(record)

        added = len(records) - before

        print("Input courses :", len(courses))
        print("Records added :", added)

    # --------------------------------------------------------
    # Deduplicate
    # --------------------------------------------------------

    records = deduplicate(records)

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            records,
            f,
            indent=4,
            ensure_ascii=False
        )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    print()
    print("=" * 60)
    print("COURSE CATALOG COMPLETE")
    print("=" * 60)

    print("Total structured courses :", len(records))

    print()
    print("Output:")
    print(OUTPUT_FILE)

    print()
    print("--- SAMPLE RECORDS ---")

    for record in records[:20]:

        print()
        print("University :", record["university"])
        print("Course     :", record["course"])
        print("Degree     :", record["degree"])
        print("Field      :", record["field"])


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()