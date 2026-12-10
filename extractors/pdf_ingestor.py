import fitz
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FOLDER = BASE_DIR / "data" / "brochures"
OUTPUT_FOLDER = BASE_DIR / "data" / "cleaned_text"

OUTPUT_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# CLEAN TEXT
# ============================================================

def clean_text(text):

    lines = []

    for line in text.splitlines():

        line = " ".join(line.split()).strip()

        if line:
            lines.append(line)

    return "\n".join(lines)


# ============================================================
# PROCESS ONE PDF
# ============================================================

def process_pdf(pdf_file):

    print()
    print(f"Processing: {pdf_file.name}")

    document = fitz.open(pdf_file)

    pages = []

    for page in document:

        text = page.get_text("text")

        if text:
            pages.append(text)

    document.close()

    full_text = "\n".join(pages)

    cleaned = clean_text(full_text)

    output_file = (
        OUTPUT_FOLDER /
        f"{pdf_file.stem}.txt"
    )

    output_file.write_text(
        cleaned,
        encoding="utf-8"
    )

    print(
        f"Pages extracted : {len(pages)}"
    )

    print(
        f"Characters      : {len(cleaned)}"
    )

    print(
        f"Output          : {output_file}"
    )

    return output_file


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("SCALABLE PDF INGESTION PIPELINE")
    print("=" * 60)

    pdf_files = sorted(
        INPUT_FOLDER.glob("*.pdf")
    )

    print()
    print(
        f"PDFs discovered : {len(pdf_files)}"
    )

    if not pdf_files:

        print("No PDF files found.")
        return

    successful = 0

    for pdf_file in pdf_files:

        try:

            process_pdf(pdf_file)

            successful += 1

        except Exception as error:

            print()
            print(
                f"ERROR processing {pdf_file.name}"
            )

            print(error)

    print()
    print("=" * 60)
    print("PDF INGESTION COMPLETE")
    print("=" * 60)

    print(
        f"Successful : {successful}/{len(pdf_files)}"
    )

    print(
        f"Output     : {OUTPUT_FOLDER}"
    )


if __name__ == "__main__":
    main()