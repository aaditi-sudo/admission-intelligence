import json
import re
from pathlib import Path


# ==========================================================
# PATHS
# ==========================================================

INPUT_FOLDER = Path("data/extracted_text")
OUTPUT_FOLDER = Path("data/extracted/contacts")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ==========================================================
# PATTERNS
# ==========================================================

EMAIL_PATTERN = (
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

URL_PATTERN = r"https?://[^\s<>\"]+"


# More conservative phone pattern.
# We capture complete numbers rather than treating every
# short number separately.
PHONE_PATTERN = (
    r"(?<![\d-])"
    r"(?:\+91[\s-]?)?"
    r"(?:0\d{2,4}[\s-]?)"
    r"\d{3,5}[\s-]?\d{4}"
    r"(?![\d-])"
)


# ==========================================================
# CONTEXT CLASSIFICATION
# ==========================================================

CONTEXT_KEYWORDS = {

    "admissions": [
        "admission",
        "admissions",
        "application",
        "apply",
        "applicant",
        "aspirant",
        "counselor",
        "counselling",
        "counseling",
        "admission team",
        "admission office"
    ],

    "international": [
        "international student",
        "international students",
        "foreign student",
        "foreign students",
        "international admissions",
        "foreign applicant",
        "foreign applicants"
    ],

    "general": [
        "contact",
        "office",
        "university",
        "campus",
        "helpdesk",
        "helpline"
    ]
}


def clean_url(url):
    """
    Remove punctuation accidentally captured from the brochure.
    """

    return url.rstrip(".,);]}>")


def classify_context(text):

    lower = text.lower()

    # More specific category first
    if any(
        keyword in lower
        for keyword in CONTEXT_KEYWORDS["international"]
    ):
        return "international"

    if any(
        keyword in lower
        for keyword in CONTEXT_KEYWORDS["admissions"]
    ):
        return "admissions"

    return "general"


# ==========================================================
# CONTEXT EXTRACTION
# ==========================================================

def get_context(lines, index):

    start = max(0, index - 2)
    end = min(len(lines), index + 3)

    context = " ".join(
        line.strip()
        for line in lines[start:end]
        if line.strip()
    )

    return context


# ==========================================================
# CONTACT EXTRACTION
# ==========================================================

def extract_contacts(text):

    lines = text.splitlines()

    contacts = {
        "admissions": {
            "emails": [],
            "phones": [],
            "websites": []
        },

        "international": {
            "emails": [],
            "phones": [],
            "websites": []
        },

        "general": {
            "emails": [],
            "phones": [],
            "websites": []
        }
    }


    for i, line in enumerate(lines):

        context = get_context(lines, i)

        category = classify_context(context)


        # --------------------------------------------------
        # EMAILS
        # --------------------------------------------------

        emails = re.findall(
            EMAIL_PATTERN,
            line
        )

        for email in emails:

            email = email.strip()

            if email not in contacts[category]["emails"]:

                contacts[category]["emails"].append(email)


        # --------------------------------------------------
        # WEBSITES
        # --------------------------------------------------

        websites = re.findall(
            URL_PATTERN,
            line
        )

        for website in websites:

            website = clean_url(website)

            if website not in contacts[category]["websites"]:

                contacts[category]["websites"].append(website)


        # --------------------------------------------------
        # PHONES
        # --------------------------------------------------

        phones = re.findall(
            PHONE_PATTERN,
            line
        )

        for phone in phones:

            phone = phone.strip()

            # Reject numeric ranges such as:
            # 1250-1299
            # 1100-1249
            if re.fullmatch(
                r"\d+\s*-\s*\d+",
                phone
            ):
                continue

            digits = re.sub(
                r"\D",
                "",
                phone
            )

            # Phone numbers should have at least 7 digits
            if len(digits) < 7:
                continue

            # Reject unusually long numbers
            if len(digits) > 13:
                continue

            # A phone number containing a hyphen should not
            # consist only of two numeric ranges.
            if "-" in phone:

                parts = re.split(
                    r"\s*-\s*",
                    phone
                )

                if all(
                    part.isdigit()
                    for part in parts
                ) and len(parts) == 2:

                    # Things like 1100-1249 are ranges,
                    # not phone numbers.
                    if len(parts[0]) <= 4 and len(parts[1]) <= 4:
                        continue


            if phone not in contacts[category]["phones"]:

                contacts[category]["phones"].append(phone)


    return contacts


# ==========================================================
# MAIN
# ==========================================================

def main():

    for file in INPUT_FOLDER.glob("*.txt"):

        with open(
            file,
            encoding="utf-8"
        ) as f:

            text = f.read()


        contacts = extract_contacts(text)


        output = (
            OUTPUT_FOLDER /
            f"{file.stem}.json"
        )


        with open(
            output,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                contacts,
                f,
                indent=4,
                ensure_ascii=False
            )


        total = 0

        for category in contacts.values():

            total += len(category["emails"])
            total += len(category["phones"])
            total += len(category["websites"])


        print(
            f"{file.stem}: {total} contacts"
        )


if __name__ == "__main__":
    main()