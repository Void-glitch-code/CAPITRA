
from pathlib import Path

import pymupdf


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "knowledge" / "raw"

PDF_FILES = [
    RAW_DIR / "nism" / "NISM_SECURITIES_MARKET.pdf",
    RAW_DIR / "rbi" / "FAME202426022024.pdf",
    RAW_DIR / "sebi" / "SEBI.pdf",
]


def inspect_pdf(pdf_path: Path) -> None:
    print("\n" + "=" * 80)
    print(f"FILE: {pdf_path.name}")
    print("=" * 80)

    if not pdf_path.exists():
        print("ERROR: File not found")
        return

    with pymupdf.open(pdf_path) as document:
        print(f"Total pages: {len(document)}")

        total_chars = 0
        empty_pages = 0

        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text")
            char_count = len(text.strip())

            total_chars += char_count

            if char_count == 0:
                empty_pages += 1

            if page_number <= 3:
                print(f"\n--- Page {page_number} ({char_count} characters) ---")
                print(text[:1200] if text.strip() else "[NO EXTRACTABLE TEXT]")

        print("\n--- SUMMARY ---")
        print(f"Total extracted characters: {total_chars:,}")
        print(f"Pages without extractable text: {empty_pages}")
        print(f"Pages with extractable text: {len(document) - empty_pages}")


def main() -> None:
    for pdf_path in PDF_FILES:
        inspect_pdf(pdf_path)


if __name__ == "__main__":
    main()
