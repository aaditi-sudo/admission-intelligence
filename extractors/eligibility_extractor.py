import json
import re
from pathlib import Path

INPUT_FOLDER = Path("data/cleaned_text")
OUTPUT_FOLDER = Path("data/extracted/eligibility")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


KEYWORDS = [
    "eligibility",
    "minimum eligibility",
    "must have",
    "required",
    "mandatory",
    "qualification",
    "class xii",
    "12 years",
    "10+2",
    "graduation",
    "cgpa",
    "percentage",
    "jee",
    "neet",
    "gate",
    "cat",
    "xat",
    "cmat",
    "cuet",
    "clat",
    "ielts",
    "toefl"
]


class EligibilityExtractor:

    def extract(self, text):

        results = []

        seen = set()

        for line in text.split("\n"):

            line = " ".join(line.split()).strip()

            if len(line) < 20:
                continue

            lower = line.lower()

            if not any(k in lower for k in KEYWORDS):
                continue

            # Ignore obvious non-eligibility lines
            if "admission office" in lower:
                continue

            if "visit" in lower:
                continue

            if "www." in lower:
                continue

            if line in seen:
                continue

            seen.add(line)

            results.append(line)

        return results


def main():

    extractor = EligibilityExtractor()

    for file in INPUT_FOLDER.glob("*.txt"):

        text = file.read_text(encoding="utf-8")

        eligibility = extractor.extract(text)

        out = OUTPUT_FOLDER / f"{file.stem}.json"

        with open(out, "w", encoding="utf-8") as f:
            json.dump(
                eligibility,
                f,
                indent=4,
                ensure_ascii=False
            )

        print(f"{file.stem}: {len(eligibility)} eligibility entries")


if __name__ == "__main__":
    main()