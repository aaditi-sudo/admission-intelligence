import re
import json
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

INPUT_FOLDER = Path("data/cleaned_text")
OUTPUT_FOLDER = Path("data/extracted/courses")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ============================================================
# DEGREE PREFIXES
# ============================================================

DEGREE_PATTERN = re.compile(
    r"\b("
    r"B\.?\s*TECH\.?|"
    r"B\.?\s*E\.?|"
    r"B\.?\s*SC\.?|"
    r"B\.?\s*COM\.?|"
    r"B\.?\s*PHARM\.?|"
    r"B\.?\s*ARCH\.?|"
    r"BBA|"
    r"BCA|"
    r"M\.?\s*TECH\.?|"
    r"M\.?\s*E\.?|"
    r"M\.?\s*SC\.?|"
    r"M\.?\s*COM\.?|"
    r"M\.?\s*PHARM\.?|"
    r"MBA|"
    r"MCA|"
    r"M\.?\s*ARCH\.?|"
    r"LLB|LL\.B|LLM|LL\.M|"
    r"Ph\.?D"
    r")\b",
    re.IGNORECASE
)


# ============================================================
# WORDS THAT MEAN THE LINE IS PROBABLY NOT A COURSE
# ============================================================

BAD_WORDS = [
    "eligibility",
    "eligible",
    "admission",
    "candidate",
    "candidates",
    "students",
    "minimum",
    "aggregate",
    "marks",
    "score",
    "scores",
    "qualification",
    "qualifying",
    "examination",
    "exam",
    "application",
    "programme through",
    "program through",
    "programme with",
    "program with",
    "recognized",
    "recognised",
    "university",
    "institute",
    "department",
    "laboratory",
    "intake",
    "tuition",
    "fee",
    "fees",
    "category",
    "seats",
    "yearly",
    "semester",
    "questions",
    "physics",
    "chemistry",
    "mathematics",
    "biology",
    "logical reasoning",
]


# ============================================================
# VALID ACADEMIC FIELD WORDS
# ============================================================

GOOD_WORDS = [
    "engineering",
    "technology",
    "science",
    "computer",
    "artificial intelligence",
    "data science",
    "data",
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
]


# ============================================================
# NORMALIZE DEGREE
# ============================================================

def normalize_degree(degree):

    d = degree.upper().replace(" ", "")

    mapping = {
        "B.TECH.": "B.Tech",
        "B.TECH": "B.Tech",
        "BTECH": "B.Tech",

        "B.E.": "B.E",
        "B.E": "B.E",
        "BE": "B.E",

        "B.SC.": "B.Sc",
        "B.SC": "B.Sc",
        "BSC": "B.Sc",

        "B.COM.": "B.Com",
        "B.COM": "B.Com",
        "BCOM": "B.Com",

        "B.PHARM.": "B.Pharm",
        "B.PHARM": "B.Pharm",

        "B.ARCH.": "B.Arch",
        "B.ARCH": "B.Arch",

        "M.TECH.": "M.Tech",
        "M.TECH": "M.Tech",
        "MTECH": "M.Tech",

        "M.E.": "M.E",
        "M.E": "M.E",
        "ME": "M.E",

        "M.SC.": "M.Sc",
        "M.SC": "M.Sc",
        "MSC": "M.Sc",

        "M.COM.": "M.Com",
        "M.COM": "M.Com",

        "M.PHARM.": "M.Pharm",
        "M.PHARM": "M.Pharm",

        "MBA": "MBA",
        "MCA": "MCA",

        "BBA": "BBA",
        "BCA": "BCA",

        "LLB": "LLB",
        "LL.B": "LLB",
        "LLM": "LLM",
        "LL.M": "LLM",

        "PH.D": "Ph.D",
        "PHD": "Ph.D",
    }

    return mapping.get(d, degree.strip())


# ============================================================
# CLEAN COURSE
# ============================================================

def clean_course(text):

    text = text.strip()

    # Remove OCR garbage
    text = text.replace("â€“", "-")
    text = text.replace("â€”", "-")
    text = text.replace("â€", "")
    text = text.replace("ï¶", "")
    text = text.replace("", "")
    text = text.replace("√", "")
    text = text.replace("•", "")

    # Remove multiple spaces
    text = re.sub(r"\s+", " ", text)

    # Remove leading punctuation
    text = re.sub(r"^[\s:;,\-–—]+", "", text)

    # Remove obvious table metadata
    text = re.sub(r"\s*\[Intake.*$", "", text, flags=re.I)
    text = re.sub(r"\s*\(Intake.*$", "", text, flags=re.I)
    text = re.sub(r"\s+\d+\s*(years?|year)?$", "", text, flags=re.I)

    # Remove dangling punctuation
    text = text.rstrip(" ,;:-–—")

    return text.strip()


# ============================================================
# EXTRACT DEGREE + COURSE PAIRS
# ============================================================

def extract_degree_pairs(text):

    results = []

    # Find every degree occurrence.
    matches = list(DEGREE_PATTERN.finditer(text))

    for i, match in enumerate(matches):

        degree_raw = match.group(1)
        degree = normalize_degree(degree_raw)

        start = match.end()

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = start + 150

        course_text = text[start:end]

        # Stop at obvious table/admission separators
        course_text = re.split(
            r"\b(?:Intake|Eligibility|Duration|Fees|Fee|Category|Admission)\b",
            course_text,
            flags=re.I
        )[0]

        course_text = clean_course(course_text)

        if not course_text:
            continue

        # Remove leading punctuation
        course_text = course_text.lstrip(" .:-–—")

        # Don't allow huge prose chunks
        if len(course_text.split()) > 10:
            continue

        lower = course_text.lower()

        # Reject obvious prose
        if any(word in lower for word in BAD_WORDS):
            continue

        # Must contain an academic field
        if not any(word in lower for word in GOOD_WORDS):
            continue

        results.append(f"{degree} {course_text}")

    return results


# ============================================================
# SPLIT MULTIPLE COURSES ON ONE LINE
# ============================================================

def split_multiple_degrees(course):

    matches = list(DEGREE_PATTERN.finditer(course))

    if len(matches) <= 1:
        return [course]

    results = []

    for i, match in enumerate(matches):

        start = match.start()

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(course)

        part = course[start:end].strip()

        if part:
            results.append(part)

    return results


# ============================================================
# SPECIAL HANDLING FOR BITS-STYLE COURSE LISTS
# ============================================================

def extract_bits_style(text):

    results = []

    # B.E. list
    be_blocks = re.findall(
        r"B\.?E\.?\s*:\s*(.*?)(?=\n\s*M\.?Sc\.?\s*:|\Z)",
        text,
        flags=re.I | re.S
    )

    for block in be_blocks:

        block = re.sub(r"\s+", " ", block)

        # Cut before obvious eligibility text
        block = re.split(
            r"\b(?:The candidates|For B\.?E\.?|A minimum|Students admitted)\b",
            block,
            flags=re.I
        )[0]

        parts = block.split(",")

        for part in parts:

            part = clean_course(part)

            if not part:
                continue

            lower = part.lower()

            if any(word in lower for word in BAD_WORDS):
                continue

            if any(word in lower for word in GOOD_WORDS):

                results.append("B.E " + part)

    # M.Sc list
    msc_blocks = re.findall(
        r"M\.?Sc\.?\*?\s*:\s*(.*?)(?=\n\s*(?:B\.?E\.?|#|\Z))",
        text,
        flags=re.I | re.S
    )

    for block in msc_blocks:

        block = re.sub(r"\s+", " ", block)

        block = re.split(
            r"\b(?:Programme|The candidates|For M\.?Sc\.?)\b",
            block,
            flags=re.I
        )[0]

        parts = block.split(",")

        for part in parts:

            part = clean_course(part)

            if not part:
                continue

            lower = part.lower()

            if any(word in lower for word in BAD_WORDS):
                continue

            if any(word in lower for word in GOOD_WORDS):

                results.append("M.Sc " + part)

    return results


# ============================================================
# MAIN EXTRACTION
# ============================================================

def extract_courses(text, filename):

    courses = []

    # --------------------------------------------------------
    # First: BITS-style explicit lists
    # --------------------------------------------------------

    if "BITSAT" in filename.upper():

        courses.extend(
            extract_bits_style(text)
        )

    # --------------------------------------------------------
    # General degree extraction
    # --------------------------------------------------------

    lines = text.splitlines()

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # Ignore very long prose lines
        if len(line.split()) > 30:
            continue

        extracted = extract_degree_pairs(line)

        for course in extracted:

            # Split cases like:
            # B.TECH Information Technology B.TECH Artificial Intelligence
            parts = split_multiple_degrees(course)

            courses.extend(parts)

    return courses


# ============================================================
# FINAL CLEANING
# ============================================================

def final_clean(courses):

    cleaned = []
    seen = set()

    for course in courses:

        course = clean_course(course)

        if not course:
            continue

        # Normalize spaces
        course = re.sub(r"\s+", " ", course)

        # Remove dangling punctuation
        course = course.rstrip(" ,;:-–—")

        # Reject obvious garbage
        lower = course.lower()

        if any(word in lower for word in BAD_WORDS):
            continue

        if len(course.split()) > 10:
            continue

        if not any(word in lower for word in GOOD_WORDS):
            continue

        key = lower

        if key not in seen:

            seen.add(key)
            cleaned.append(course)

    return cleaned


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("COURSE EXTRACTION PIPELINE")
    print("=" * 60)

    total = 0

    for file in sorted(INPUT_FOLDER.glob("*.txt")):

        print()
        print("=" * 60)
        print("Processing:", file.name)
        print("=" * 60)

        text = file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        courses = extract_courses(
            text,
            file.name
        )

        courses = final_clean(courses)

        output_file = OUTPUT_FOLDER / (
            file.stem + ".json"
        )

        with open(
            output_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                courses,
                f,
                indent=4,
                ensure_ascii=False
            )

        print("Courses extracted:", len(courses))

        for course in courses[:30]:
            print("✓", course)

        total += len(courses)

    print()
    print("=" * 60)
    print("COURSE EXTRACTION COMPLETE")
    print("=" * 60)

    print("Files processed:", len(
        list(INPUT_FOLDER.glob("*.txt"))
    ))

    print("Total extracted:", total)


if __name__ == "__main__":
    main()