import json
import re
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

INPUT_FOLDER = Path("data/extracted/courses")
OUTPUT_FOLDER = Path("data/extracted/validated_courses")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ============================================================
# VALID DEGREE PREFIXES
# ============================================================

DEGREE_PATTERN = re.compile(
    r"^(B\.?E\.?|B\.?Tech\.?|B\.?Sc\.?|B\.?Pharm\.?|"
    r"B\.?Com\.?|B\.?BA\.?|B\.?CA\.?|B\.?Arch\.?|"
    r"M\.?E\.?|M\.?Tech\.?|M\.?Sc\.?|M\.?Pharm\.?|"
    r"M\.?BA|M\.?CA|M\.?Com\.?|M\.?Arch\.?|"
    r"Ph\.?D\.?)\b",
    re.IGNORECASE
)


# ============================================================
# WORDS THAT MEAN THIS IS PROBABLY NOT A COURSE
# ============================================================

BAD_WORDS = [
    "eligibility",
    "eligible",
    "candidate",
    "candidates",
    "admission",
    "admissions",
    "qualification",
    "qualifying examination",
    "minimum marks",
    "aggregate",
    "score",
    "scores",
    "marks",
    "students",
    "student",
    "programme through",
    "programmes through",
    "programme with",
    "programmes with",
    "based on their",
    "based on",
    "will only",
    "shall be",
    "must be",
    "should be",
    "required",
    "compulsory",
    "subject",
    "subjects",
    "university",
    "institute",
    "department",
    "laboratory",
    "laboratories",
    "faculty",
    "campus",
    "intake",
    "tuition",
    "fees",
    "fee",
    "category",
    "application",
    "applicant",
    "test",
    "examination",
    "questions",
    "question",
    "online",
    "computer based",
    "computer-based",
    "bitsat",
    "page",
    "programme at",
    "program at",
]


# ============================================================
# STRONG COURSE / FIELD WORDS
# ============================================================

GOOD_WORDS = [
    "engineering",
    "technology",
    "science",
    "computer",
    "artificial intelligence",
    "data science",
    "data analytics",
    "cyber",
    "electronics",
    "electrical",
    "mechanical",
    "civil",
    "chemical",
    "biotechnology",
    "bioinformatics",
    "pharmacy",
    "architecture",
    "business",
    "management",
    "commerce",
    "accounting",
    "finance",
    "economics",
    "mathematics",
    "physics",
    "chemistry",
    "biology",
    "psychology",
    "law",
    "design",
    "marketing",
    "tourism",
    "robotics",
    "automation",
    "avionics",
    "mechatronics",
    "manufacturing",
    "aerospace",
    "production",
    "instrumentation",
    "information technology",
    "environmental",
    "materials",
    "thermal",
    "nanoscience",
    "semiconductor",
    "actuarial",
    "microbiology",
    "neuroscience",
]


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_course(course):

    course = " ".join(course.split()).strip()

    # Fix common degree formatting
    course = re.sub(r"^B\.E\b", "BE", course, flags=re.I)
    course = re.sub(r"^B\.E\.", "BE", course, flags=re.I)

    course = re.sub(r"^M\.E\b", "ME", course, flags=re.I)
    course = re.sub(r"^M\.E\.", "ME", course, flags=re.I)

    course = re.sub(r"^B\.Tech\.?", "B.Tech", course, flags=re.I)
    course = re.sub(r"^M\.Tech\.?", "M.Tech", course, flags=re.I)

    course = re.sub(r"^B\.Sc\.?", "B.Sc", course, flags=re.I)
    course = re.sub(r"^M\.Sc\.?", "M.Sc", course, flags=re.I)

    course = re.sub(r"^B\.Pharm\.?", "B.Pharm", course, flags=re.I)
    course = re.sub(r"^M\.Pharm\.?", "M.Pharm", course, flags=re.I)

    course = re.sub(r"^B\.BA\b", "BBA", course, flags=re.I)
    course = re.sub(r"^M\.BA\b", "MBA", course, flags=re.I)

    # Remove trailing OCR brackets
    course = re.sub(r"[\(\[\{]+$", "", course).strip()

    # Remove trailing slash
    course = re.sub(r"/+$", "", course).strip()

    return course


# ============================================================
# REMOVE OBVIOUS OCR GARBAGE FROM END
# ============================================================

def clean_course(course):

    course = normalize_course(course)

    # Remove trailing page/intake numbers
    course = re.sub(r"\s*[-–—]?\s*\d{1,4}\s*$", "", course)

    # Remove common OCR leftovers
    course = re.sub(r"\s*\[\s*$", "", course)
    course = re.sub(r"\s*\(\s*$", "", course)

    # Remove dangling symbols
    course = course.rstrip(" -–—/&,:;.")

    return course.strip()


# ============================================================
# VALIDATION
# ============================================================

def is_valid_course(course):

    course = clean_course(course)

    if not course:
        return False

    lower = course.lower()

    # --------------------------------------------------------
    # Length
    # --------------------------------------------------------

    if len(course) < 8:
        return False

    if len(course.split()) > 10:
        return False

    # --------------------------------------------------------
    # Must begin with a degree
    # --------------------------------------------------------

    if not DEGREE_PATTERN.match(course):
        return False

    # --------------------------------------------------------
    # Reject obvious prose
    # --------------------------------------------------------

    for bad in BAD_WORDS:
        if bad in lower:
            return False

    # --------------------------------------------------------
    # Reject obvious OCR garbage
    # --------------------------------------------------------

    if "====" in course:
        return False

    if "√" in course:
        return False

    if "â" in course or "ï" in course or "ð" in course:
        return False

    # --------------------------------------------------------
    # Too many numbers = probably fees/intake/page numbers
    # --------------------------------------------------------

    numbers = re.findall(r"\d+", course)

    if len(numbers) >= 2:
        return False

    # --------------------------------------------------------
    # Course should contain an academic field
    # --------------------------------------------------------

    if not any(word in lower for word in GOOD_WORDS):
        return False

    # --------------------------------------------------------
    # Reject obvious sentence structures
    # --------------------------------------------------------

    prose_patterns = [
        " which ",
        " that ",
        " who ",
        " will ",
        " shall ",
        " should ",
        " must ",
        " from ",
        " based ",
        " according ",
        " provided ",
        " subsequently ",
        " further ",
    ]

    prose_count = sum(
        1 for pattern in prose_patterns
        if pattern in lower
    )

    if prose_count >= 2:
        return False

    return True


# ============================================================
# VALIDATE ONE FILE
# ============================================================

def validate_courses(courses):

    accepted = []
    rejected = []

    seen = set()

    for original in courses:

        cleaned = clean_course(original)

        if is_valid_course(cleaned):

            key = cleaned.lower()

            if key not in seen:
                seen.add(key)
                accepted.append(cleaned)

        else:

            rejected.append(original)

    return accepted, rejected


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("COURSE VALIDATION PIPELINE")
    print("=" * 60)

    total_original = 0
    total_accepted = 0
    total_rejected = 0

    for file in sorted(INPUT_FOLDER.glob("*.json")):

        with open(file, encoding="utf-8") as f:
            courses = json.load(f)

        accepted, rejected = validate_courses(courses)

        output_file = OUTPUT_FOLDER / file.name

        with open(
            output_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                accepted,
                f,
                indent=4,
                ensure_ascii=False
            )

        total_original += len(courses)
        total_accepted += len(accepted)
        total_rejected += len(rejected)

        print()
        print("=" * 60)
        print(file.stem)
        print("=" * 60)

        print("Original :", len(courses))
        print("Accepted :", len(accepted))
        print("Rejected :", len(rejected))

        print("\n--- ACCEPTED ---")

        for course in accepted[:20]:
            print("✓", course)

        print("\n--- REJECTED ---")

        for course in rejected[:20]:
            print("✗", course)

    print()
    print("=" * 60)
    print("VALIDATION COMPLETE")
    print("=" * 60)

    print("Total original :", total_original)
    print("Total accepted :", total_accepted)
    print("Total rejected :", total_rejected)


if __name__ == "__main__":
    main()