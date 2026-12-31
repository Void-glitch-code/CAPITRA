
from pathlib import Path

import pymupdf


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "knowledge" / "raw"

PDF_FILES = [
    RAW_DIR / "nism" / "NISM_SECURITIES_MARKET.pdf",
    RAW_DIR / "rbi" / "FAME202426022024.pdf",
    RAW_DIR / "sebi" / "SEBI.pdf",
]

LOW_TEXT_THRESHOLD = 150


def inspect_pdf(pdf_path: Path) -> None:
    print("\n" + "=" * 80)
    print(f"FILE: {pdf_path.name}")
    print("=" * 80)

    with pymupdf.open(pdf_path) as document:
        low_text_pages = []
        image_pages = []
        table_pages = []

        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text").strip()
            images = page.get_images(full=True)

            if len(text) < LOW_TEXT_THRESHOLD:
                low_text_pages.append((page_number, len(text)))

            if images:
                image_pages.append((page_number, len(images)))

            try:
                tables = page.find_tables().tables
                if tables:
                    table_pages.append((page_number, len(tables)))
            except Exception:
                pass

        print(f"Total pages: {len(document)}")
        print(f"Pages with low text: {low_text_pages}")
        print(f"Pages containing images: {len(image_pages)}")
        print(f"Pages with detected tables: {table_pages}")

        print("\n--- SAMPLE PAGE CONTENT ---")

        sample_pages = sorted({
            2,
            len(document) // 2,
            len(document),
        })

        for page_number in sample_pages:
            page = document[page_number - 1]
            text = page.get_text("text").strip()

            print(f"\nPage {page_number}:")
            print(text[:1800] if text else "[NO EXTRACTABLE TEXT]")


def main() -> None:
    for pdf_path in PDF_FILES:
        if pdf_path.exists():
            inspect_pdf(pdf_path)
        else:
            print(f"Missing file: {pdf_path}")


if __name__ == "__main__":
    main()
