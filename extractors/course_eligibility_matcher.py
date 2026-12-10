import json
import re
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

CATALOG_FILE = Path(
    "data/extracted/course_catalog.json"
)

TEXT_FOLDER = Path(
    "data/cleaned_text"
)

OUTPUT_FILE = Path(
    "data/extracted/course_eligibility.json"
)


# ============================================================
# LOAD COURSE CATALOG
# ============================================================

def load_catalog():

    with open(
        CATALOG_FILE,
        encoding="utf-8"
    ) as f:
        return json.load(f)


# ============================================================
# NORMALIZE TEXT
# ============================================================

def normalize(text):

    text = str(text).lower()

    text = text.replace(
        "bachelor of technology",
        "b.tech"
    )

    text = text.replace(
        "bachelor of engineering",
        "b.e"
    )

    text = text.replace(
        "master of technology",
        "m.tech"
    )

    text = text.replace(
        "master of engineering",
        "m.e"
    )

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# COURSE KEYWORDS
# ============================================================

def get_course_keywords(course):

    text = normalize(course)

    text = re.sub(
        r"\b("
        r"b tech|b e|b sc|b com|b ba|b pharm|bca|"
        r"m tech|m e|m sc|mba|mca|m com|m pharm|"
        r"llb|llm|ph d"
        r")\b",
        " ",
        text
    )

    stopwords = {
        "in",
        "and",
        "of",
        "the",
        "with",
        "for",
        "honours",
        "honors",
        "hons",
        "dual",
        "degree",
        "full",
        "time",
        "part",
        "year",
        "yr",
        "specialisation",
        "specialisations"
    }

    return [
        word
        for word in text.split()
        if len(word) >= 3
        and word not in stopwords
    ]


# ============================================================
# DEGREE
# ============================================================

def get_degree(course):

    text = normalize(course)

    patterns = [
        (r"\bb\s*tech\b", "b tech"),
        (r"\bb\s*e\b", "b e"),
        (r"\bb\s*sc\b", "b sc"),
        (r"\bb\s*com\b", "b com"),
        (r"\bb\s*ba\b", "b ba"),
        (r"\bb\s*pharm\b", "b pharm"),
        (r"\bbca\b", "bca"),
        (r"\bm\s*tech\b", "m tech"),
        (r"\bm\s*e\b", "m e"),
        (r"\bm\s*sc\b", "m sc"),
        (r"\bmba\b", "mba"),
        (r"\bmca\b", "mca"),
        (r"\bm\s*com\b", "m com"),
        (r"\bm\s*pharm\b", "m pharm"),
        (r"\bph\s*d\b", "ph d"),
    ]

    for pattern, degree in patterns:

        if re.search(pattern, text):
            return degree

    return ""


# ============================================================
# ELIGIBILITY DETECTION
# ============================================================

STRONG_ELIGIBILITY_KEYWORDS = [

    "eligibility",
    "eligible",
    "minimum",
    "qualification",
    "qualifying",
    "candidate must",
    "candidates must",
    "applicant must",
    "applicants must",
    "passed",
    "aggregate",
    "minimum marks",
    "minimum percentage"

]


OTHER_ELIGIBILITY_KEYWORDS = [

    "percentage",
    "marks",
    "class xii",
    "class 12",
    "10+2",
    "physics",
    "chemistry",
    "mathematics",
    "biology",
    "graduation",
    "undergraduate",
    "bachelor",
    "master",
    "degree",
    "jee",
    "neet",
    "bitsat",
    "met",
    "srmjeee",
    "gate",
    "cat",
    "cuet",
    "entrance test",
    "entrance examination"

]


def is_eligibility_line(line):

    lower = line.lower()

    for keyword in STRONG_ELIGIBILITY_KEYWORDS:

        if keyword in lower:
            return True

    score = sum(
        1
        for keyword in OTHER_ELIGIBILITY_KEYWORDS
        if keyword in lower
    )

    return score >= 2


# ============================================================
# FIND COURSE OCCURRENCES
# ============================================================

def find_course_occurrences(
    lines,
    course
):

    normalized_course = normalize(
        course
    )

    keywords = get_course_keywords(
        course
    )

    degree = get_degree(
        course
    )

    matches = []

    for index, line in enumerate(lines):

        normalized_line = normalize(
            line
        )

        # Exact normalized course occurrence
        if (
            normalized_course
            and normalized_course
            in normalized_line
        ):

            matches.append(index)

            continue

        # Degree + at least one meaningful subject keyword
        if degree:

            degree_present = (
                degree in normalized_line
            )

            keyword_count = sum(
                1
                for keyword in keywords
                if keyword in normalized_line
            )

            if (
                degree_present
                and keyword_count >= 1
            ):

                matches.append(index)

    return matches


# ============================================================
# EXTRACT RELEVANT ELIGIBILITY
# ============================================================

def extract_eligibility(
    lines,
    course
):

    positions = find_course_occurrences(
        lines,
        course
    )

    results = []

    # --------------------------------------------------------
    # Course-specific nearby context
    # --------------------------------------------------------

    for position in positions:

        start = max(
            0,
            position - 8
        )

        end = min(
            len(lines),
            position + 20
        )

        for line in lines[start:end]:

            line = " ".join(
                line.split()
            ).strip()

            if len(line) < 25:
                continue

            if is_eligibility_line(line):

                results.append(line)

    # --------------------------------------------------------
    # Generic eligibility sections
    # --------------------------------------------------------

    keywords = get_course_keywords(
        course
    )

    degree = get_degree(
        course
    )

    for index, line in enumerate(lines):

        lower = line.lower()

        if (
            "eligibility" not in lower
            and "eligibility criteria"
            not in lower
            and "minimum eligibility"
            not in lower
        ):
            continue

        section_end = min(
            len(lines),
            index + 20
        )

        section = lines[
            index:section_end
        ]

        section_text = normalize(
            " ".join(section)
        )

        degree_match = (
            degree in section_text
            if degree
            else False
        )

        subject_matches = sum(
            1
            for keyword in keywords
            if keyword in section_text
        )

        if (
            degree_match
            or subject_matches >= 2
        ):

            for candidate in section:

                candidate = " ".join(
                    candidate.split()
                ).strip()

                if len(candidate) < 25:
                    continue

                if is_eligibility_line(
                    candidate
                ):

                    results.append(candidate)

    # --------------------------------------------------------
    # Deduplicate
    # --------------------------------------------------------

    unique = []
    seen = set()

    for line in results:

        key = normalize(line)

        if key not in seen:

            seen.add(key)
            unique.append(line)

    return unique


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("COURSE → ELIGIBILITY MATCHER")
    print("=" * 60)

    catalog = load_catalog()

    results = []

    # Cache text by source file
    text_cache = {}

    for course_record in catalog:

        source_file = course_record.get(
            "source_file",
            ""
        )

        if not source_file:

            print(
                f"WARNING: no source file for "
                f"{course_record.get('course', '')}"
            )

            continue

        text_file = (
            TEXT_FOLDER /
            source_file.replace(
                ".json",
                ".txt"
            )
        )

        if not text_file.exists():

            print(
                f"WARNING: source text not found: "
                f"{text_file.name}"
            )

            continue

        # Load once per university/source
        if source_file not in text_cache:

            text_cache[source_file] = (
                text_file.read_text(
                    encoding="utf-8",
                    errors="ignore"
                ).splitlines()
            )

        lines = text_cache[source_file]

        course_name = course_record.get(
            "course",
            ""
        )

        eligibility = extract_eligibility(
            lines,
            course_name
        )

        record = dict(
            course_record
        )

        record["eligibility"] = (
            eligibility
        )

        results.append(record)

    # ========================================================
    # SAVE
    # ========================================================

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
            results,
            f,
            indent=4,
            ensure_ascii=False
        )

    matched = sum(
        1
        for record in results
        if record.get("eligibility")
    )

    print()
    print("=" * 60)
    print("MATCHING COMPLETE")
    print("=" * 60)

    print(
        "Total courses :",
        len(results)
    )

    print(
        "Courses matched :",
        matched
    )

    print(
        "Courses with no match :",
        len(results) - matched
    )

    print(
        "Output :",
        OUTPUT_FILE
    )


if __name__ == "__main__":
    main()