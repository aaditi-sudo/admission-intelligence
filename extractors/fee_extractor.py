import json
import re
from pathlib import Path

from extractors.number_role_resolver import NumberRoleResolver


INPUT_FOLDER = Path("data/cleaned_text")
OUTPUT_FOLDER = Path("data/extracted/fees")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

FEE_PATTERN = re.compile(
    r"(?:Rs\.?\s*\d[\d,]*(?:/-)?|₹\s*\d[\d,]*)",
    re.IGNORECASE
)

KEYWORDS = [
    "fee",
    "fees",
    "tuition",
    "hostel",
    "admission",
    "semester",
    "academic",
    "security deposit",
    "mess"
]


class FeeExtractor:

    def extract(self, text):

        results = []

        for line in text.split("\n"):

            lower = line.lower()

            if not any(word in lower for word in KEYWORDS):
                continue

            amounts = FEE_PATTERN.findall(line)

            if not amounts:
                continue

            valid_amounts = []

            for amount in amounts:

                role = NumberRoleResolver.classify(
                    amount,
                    line
                )

                if role == "FEE":
                    valid_amounts.append(amount)

            if valid_amounts:

                results.append({
                    "amounts": valid_amounts,
                    "details": line.strip()
                })

        return results


def main():

    extractor = FeeExtractor()

    for file in INPUT_FOLDER.glob("*.txt"):

        text = file.read_text(encoding="utf-8")

        fees = extractor.extract(text)

        out = OUTPUT_FOLDER / f"{file.stem}.json"

        with open(out, "w", encoding="utf-8") as f:
            json.dump(
                fees,
                f,
                indent=4,
                ensure_ascii=False
            )

        print(f"{file.stem}: {len(fees)} fee entries")


if __name__ == "__main__":
    main()