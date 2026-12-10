import json
import re
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

INPUT_FOLDER = Path("data/extracted/validated_courses")
OUTPUT_FOLDER = Path("data/extracted/normalized_courses")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ============================================================
# NORMALIZATION HELPERS
# ============================================================

def normalize_degree(course):
    """
    Standardize degree prefixes.
    """

    replacements = [
        (r"^B\.E\b", "BE"),
        (r"^B\.E\.", "BE"),
        (r"^B\.TECH\b", "B.Tech"),
        (r"^B\.TECH\.", "B.Tech"),
        (r"^BTECH\b", "B.Tech"),

        (r"^M\.E\b", "ME"),
        (r"^M\.E\.", "ME"),
        (r"^M\.TECH\b", "M.Tech"),
        (r"^M\.TECH\.", "M.Tech"),
        (r"^MTECH\b", "M.Tech"),

        (r"^M\.SC\b", "M.Sc"),
        (r"^M\.SC\.", "M.Sc"),
        (r"^MSC\b", "M.Sc"),

        (r"^B\.SC\b", "B.Sc"),
        (r"^B\.SC\.", "B.Sc"),
        (r"^BSC\b", "B.Sc"),

        (r"^B\.COM\b", "B.Com"),
        (r"^B\.COM\.", "B.Com"),

        (r"^B\.PHARM\b", "B.Pharm"),
        (r"^B\.PHARM\.", "B.Pharm"),

        (r"^BCA\b", "BCA"),
        (r"^BBA\b", "BBA"),
        (r"^MCA\b", "MCA"),
        (r"^MBA\b", "MBA"),

        (r"^LL\.M\b", "LLM"),
        (r"^LLM\b", "LLM"),

        (r"^PH\.D\b", "Ph.D"),
        (r"^PHD\b", "Ph.D"),
    ]

    for pattern, replacement in replacements:
        course = re.sub(
            pattern,
            replacement,
            course,
            flags=re.IGNORECASE
        )
        break

    return course


def clean_ocr_noise(course):
    """
    Remove common OCR artifacts and brochure metadata.
    """

    # Fix common encoding artifacts
    course = course.replace("â€“", "-")
    course = course.replace("â€”", "-")
    course = course.replace("ï¶", "")
    course = course.replace("â€™", "'")
    course = course.replace("â€œ", '"')
    course = course.replace("â€", '"')

    # Remove square/bracket artifacts
    course = course.replace("[", "")
    course = course.replace("]", "")

    # Remove trailing / incomplete punctuation
    course = re.sub(r"[/]+$", "", course)
    course = re.sub(r"\s*[-–—]+\s*$", "", course)

    # Remove footnote markers
    course = re.sub(r"[*#]+", "", course)

    # Remove standalone years
    course = re.sub(r"\(\s*\d{4}\s*\)", "", course)
    course = re.sub(r"-\s*\d{2,4}\s*$", "", course)

    # Remove intake information
    course = re.sub(
        r"\(\s*intake.*$",
        "",
        course,
        flags=re.IGNORECASE
    )

    # Remove full-time / part-time suffix
    course = re.sub(
        r"\(\s*full[- ]?time\s*/?\s*part[- ]?time\s*\)",
        "",
        course,
        flags=re.IGNORECASE
    )

    # Normalize common abbreviations
    course = re.sub(
        r"\bEngg\.?\b",
        "Engineering",
        course,
        flags=re.IGNORECASE
    )

    # Normalize ampersands
    course = course.replace(" & ", " and ")

    # Collapse whitespace
    course = " ".join(course.split())

    return course.strip()


def remove_trailing_noise(course):
    """
    Remove incomplete endings created by OCR.
    """

    # Remove trailing punctuation
    course = course.rstrip(".,;:/- ")

    # Remove incomplete conjunctions
    trailing_patterns = [
        r"\s+and$",
        r"\s+or$",
        r"\s+with$",
        r"\s+from$",
        r"\s+in$",
        r"\s+of$",
        r"\s+for$",
        r"\s+the$",
        r"\s+to$",
    ]

    changed = True

    while changed:
        changed = False

        for pattern in trailing_patterns:

            new_course = re.sub(
                pattern,
                "",
                course,
                flags=re.IGNORECASE
            )

            if new_course != course:
                course = new_course.strip()
                changed = True

    return course


def remove_prose(course):
    """
    Reject obvious OCR sentences/fragments.
    """

    lower = course.lower()

    bad_phrases = [
        "programme",
        "programmes",
        "department",
        "university",
        "institute",
        "campus",
        "admission",
        "eligibility",
        "candidate",
        "students",
        "student",
        "score",
        "marks",
        "intake",
        "category",
        "tuition",
        "fees",
        "based on",
        "will be",
        "shall be",
        "taking a",
        "through the",
        "from a",
        "from the",
        "according to",
        "depending on",
        "most preferred",
        "computer-based",
        "computer based",
    ]

    for phrase in bad_phrases:

        if phrase in lower:
            return None

    return course


# ============================================================
# COURSE NORMALIZATION
# ============================================================

def normalize_course(course):

    if not isinstance(course, str):
        return None

    course = course.strip()

    if not course:
        return None

    course = clean_ocr_noise(course)

    course = normalize_degree(course)

    course = remove_trailing_noise(course)

    course = remove_prose(course)

    if not course:
        return None

    # --------------------------------------------------------
    # Reject suspiciously long entries
    # --------------------------------------------------------

    if len(course.split()) > 10:
        return None

    # --------------------------------------------------------
    # Reject entries containing obvious sentence punctuation
    # --------------------------------------------------------

    if ":" in course or ";" in course:
        return None

    # --------------------------------------------------------
    # Reject entries that still look incomplete
    # --------------------------------------------------------

    if course.endswith(("(", "/", "-", ",")):
        return None

    # --------------------------------------------------------
    # Final whitespace cleanup
    # --------------------------------------------------------

    course = " ".join(course.split()).strip()

    return course


# ============================================================
# DEDUPLICATION
# ============================================================

def dedup_courses(courses):

    unique = []
    seen = set()

    for course in courses:

        key = course.lower()

        # Normalize minor formatting differences
        key = key.replace("&", "and")
        key = re.sub(r"\s+", " ", key).strip()

        if key not in seen:

            seen.add(key)
            unique.append(course)

    return unique


# ============================================================
# PROCESS ONE UNIVERSITY
# ============================================================

def process_file(file):

    with open(
        file,
        "r",
        encoding="utf-8"
    ) as f:

        courses = json.load(f)

    normalized = []

    for course in courses:

        cleaned = normalize_course(course)

        if cleaned:
            normalized.append(cleaned)

    normalized = dedup_courses(normalized)

    output_file = OUTPUT_FOLDER / file.name

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            normalized,
            f,
            indent=4,
            ensure_ascii=False
        )

    return len(courses), len(normalized)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("COURSE NORMALIZATION PIPELINE")
    print("=" * 60)

    total_original = 0
    total_normalized = 0

    files = sorted(INPUT_FOLDER.glob("*.json"))

    if not files:

        print()
        print("No validated course files found.")
        print()
        print(
            "Run course_validator.py first."
        )

        return

    for file in files:

        print()
        print("=" * 60)
        print(file.stem)
        print("=" * 60)

        original, normalized = process_file(file)

        total_original += original
        total_normalized += normalized

        print("Original   :", original)
        print("Normalized :", normalized)

        output_file = OUTPUT_FOLDER / file.name

        with open(
            output_file,
            "r",
            encoding="utf-8"
        ) as f:

            courses = json.load(f)

        print()
        print("--- NORMALIZED COURSES ---")

        for course in courses[:30]:

            print("✓", course)

    print()
    print("=" * 60)
    print("NORMALIZATION COMPLETE")
    print("=" * 60)

    print("Total original   :", total_original)
    print("Total normalized :", total_normalized)

    print()
    print("Output folder:")
    print(OUTPUT_FOLDER)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()