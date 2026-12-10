from pathlib import Path
import subprocess
import sys


BASE_DIR = Path(__file__).resolve().parent


def run_script(script):

    print()
    print("=" * 60)
    print(f"RUNNING: {script.name}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=BASE_DIR
    )

    if result.returncode != 0:

        print()
        print(f"ERROR: {script.name} failed.")
        sys.exit(result.returncode)


def main():

    print("=" * 60)
    print("ADMISSION INTELLIGENCE - SCALABLE PIPELINE")
    print("=" * 60)

    brochures_folder = (
        BASE_DIR /
        "data" /
        "brochures"
    )

    brochures = sorted(
        brochures_folder.glob("*.pdf")
    )

    print()
    print(
        f"Brochures discovered : {len(brochures)}"
    )

    for brochure in brochures:
        print(
            f"  ✓ {brochure.name}"
        )

    if not brochures:
        print("No brochures found.")
        return

    # ========================================================
    # 1. PDF INGESTION
    # ========================================================

    run_script(
        BASE_DIR /
        "extractors" /
        "pdf_ingestor.py"
    )

    # ========================================================
    # 2. COURSE PIPELINE
    # ========================================================

    run_script(
        BASE_DIR /
        "extractors" /
        "course_extractor.py"
    )

    run_script(
        BASE_DIR /
        "extractors" /
        "course_validator.py"
    )

    run_script(
        BASE_DIR /
        "extractors" /
        "course_normalizer.py"
    )

    run_script(
        BASE_DIR /
        "extractors" /
        "course_catalog_builder.py"
    )

    # ========================================================
    # 3. ELIGIBILITY
    # ========================================================

    run_script(
        BASE_DIR /
        "extractors" /
        "eligibility_extractor.py"
    )

    run_script(
        BASE_DIR /
        "extractors" /
        "course_eligibility_matcher.py"
    )

    # ========================================================
    # 4. OTHER ENTITIES
    # ========================================================

    run_script(
        BASE_DIR /
        "extractors" /
        "fee_extractor.py"
    )

    run_script(
        BASE_DIR /
        "extractors" /
        "date_extractor.py"
    )

    run_script(
        BASE_DIR /
        "extractors" /
        "scholarship_extractor.py"
    )

    run_script(
        BASE_DIR /
        "extractors" /
        "contact_extractor.py"
    )

    # ========================================================
    # 5. FINAL KNOWLEDGE BASE
    # ========================================================

    run_script(
        BASE_DIR /
        "builder" /
        "final_builder.py"
    )

    # ========================================================
    # COMPLETE
    # ========================================================

    print()
    print("=" * 60)
    print("SCALABLE PIPELINE COMPLETE")
    print("=" * 60)

    print(
        f"Brochures processed : {len(brochures)}"
    )

    print(
        "Knowledge base      : data/final"
    )


if __name__ == "__main__":
    main()