import json
import re
from pathlib import Path

from extractors.number_role_resolver import NumberRoleResolver


INPUT_FOLDER = Path("data/chunks")
OUTPUT_FOLDER = Path("data/extracted/scholarships")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

PERCENT = re.compile(
    r"(100|75|50|25|20|10)%"
    r"|(\d+(?:\.\d+)?)\s*%"
)


KEYWORDS = [
    "scholarship",
    "merit",
    "financial assistance",
    "fee concession",
    "tuition waiver"
]


class ScholarshipExtractor:

    def extract(self, text):

        scholarships = []

        lines = text.split("\n")

        for i, line in enumerate(lines):

            lower = line.lower()

            if not any(k in lower for k in KEYWORDS):
                continue

            details = line

            # Collect nearby lines
            for j in range(i + 1, min(i + 6, len(lines))):
                details += " " + lines[j]

            details = " ".join(details.split())

            percentages = PERCENT.findall(details)

            valid_percentage = None

            for match in percentages:

                value = next(
                    (x for x in match if x),
                    None
                )

                if not value:
                    continue

                amount = value + "%"

                role = NumberRoleResolver.classify(
                    amount,
                    details
                )

                if role == "SCHOLARSHIP_PERCENTAGE":
                    valid_percentage = amount
                    break

            scholarships.append({
                "percentage": valid_percentage,
                "details": details
            })

        # Remove duplicates
        unique = []
        seen = set()

        for scholarship in scholarships:

            if scholarship["details"] not in seen:

                unique.append(scholarship)
                seen.add(scholarship["details"])

        return unique


def main():

    extractor = ScholarshipExtractor()

    for file in INPUT_FOLDER.glob("*.json"):

        with open(file, encoding="utf-8") as f:
            chunks = json.load(f)

        text = "\n".join(
            chunk["text"]
            for chunk in chunks
        )

        scholarships = extractor.extract(text)

        out = OUTPUT_FOLDER / file.name

        with open(out, "w", encoding="utf-8") as f:
            json.dump(
                scholarships,
                f,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"{file.stem}: "
            f"{len(scholarships)} scholarships"
        )


if __name__ == "__main__":
    main()