import json
from pathlib import Path

ENTITY_FOLDER = Path("data/entities")
OUTPUT_FOLDER = Path("data/structured_data")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

UNIVERSITY_MAP = {
    "BITS": "BITS Pilani",
    "Manipal": "Manipal University",
    "SRM": "SRM University",
    "Amity": "Amity University",
    "MIT": "Anna University"
}


class KnowledgeBaseBuilder:

    def __init__(self):
        pass

    def get_university(self, filename):

        for key, value in UNIVERSITY_MAP.items():
            if key.lower() in filename.lower():
                return value

        return "Unknown"

    def build(self, entity_file):

        with open(entity_file, encoding="utf-8") as f:
            pages = json.load(f)

        university = self.get_university(entity_file.name)

        data = {
            "university": university,
            "brochure": entity_file.stem,
            "courses": [],
            "fees": [],
            "eligibility": [],
            "scholarships": [],
            "dates": [],
            "contacts": {
                "emails": [],
                "phones": [],
                "websites": []
            }
        }

        for page in pages:

            for entity in page["entities"]:

                t = entity["entity_type"]

                if t == "course":

                    if entity["value"] not in data["courses"]:
                        data["courses"].append(entity["value"])

                elif t == "fee":

                    fee = {
                        "type": entity["category"],
                        "amount": entity["value"],
                        "details": entity["context"]
                    }

                    if fee not in data["fees"]:
                        data["fees"].append(fee)

                elif t == "eligibility":

                    if entity["value"] not in data["eligibility"]:
                        data["eligibility"].append(entity["value"])

                elif t == "scholarship":

                    scholarship = {
                        "name": entity["category"],
                        "details": entity["value"]
                    }

                    if scholarship not in data["scholarships"]:
                        data["scholarships"].append(scholarship)

                elif t == "date":

                    d = {
                        "type": entity["category"],
                        "date": entity["value"]
                    }

                    if d not in data["dates"]:
                        data["dates"].append(d)

                elif t == "email":

                    if entity["value"] not in data["contacts"]["emails"]:
                        data["contacts"]["emails"].append(entity["value"])

                elif t == "phone":

                    if entity["value"] not in data["contacts"]["phones"]:
                        data["contacts"]["phones"].append(entity["value"])

                elif t == "url":

                    if entity["value"] not in data["contacts"]["websites"]:
                        data["contacts"]["websites"].append(entity["value"])

        return data


def main():

    builder = KnowledgeBaseBuilder()

    files = list(ENTITY_FOLDER.glob("*.json"))

    for file in files:

        print(f"Processing {file.name}")

        college = builder.build(file)

        output = OUTPUT_FOLDER / f"{college['brochure']}.json"

        with open(output, "w", encoding="utf-8") as f:

            json.dump(
                college,
                f,
                indent=4,
                ensure_ascii=False
            )

    print("\nDone!")
    print("Structured data created.")


if __name__ == "__main__":
    main()