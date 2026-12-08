from pathlib import Path
import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"

KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)

# Medical knowledge sources

SOURCES = [
    {
        "filename": "who_pcos.txt",
        "name": "World Health Organization",
        "url": "https://www.who.int/news-room/fact-sheets/detail/polycystic-ovary-syndrome"
    },
    {
        "filename": "pcos_symptoms.txt",
        "name": "NIH - PCOS Symptoms",
        "url": "https://www.nichd.nih.gov/health/topics/pcos/conditioninfo/symptoms"
    },
    {
        "filename": "pcos_diagnosis.txt",
        "name": "NIH - PCOS Diagnosis",
        "url": "https://www.nichd.nih.gov/health/topics/pcos/conditioninfo/diagnose"
    },
    {
        "filename": "pcos_guidelines.txt",
        "name": "Monash University",
        "url": "https://www.monash.edu/medicine/mchri/pcos/guideline"
    }
]


def download_content(source):

    print(f"\nDownloading: {source['name']}")

    try:

        response = requests.get(
            source["url"],
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.content,
            "html.parser"
        )

        # Remove unnecessary website elements

        for tag in soup([
            "script", "style", "nav",
            "footer", "header", "aside",
            "noscript"
        ]):
            tag.decompose()

        # Extract main content

        main_content = (
            soup.find("main")
            or soup.find("article")
            or soup.body
        )

        if main_content is None:
            raise ValueError("No readable content found.")

        paragraphs = main_content.find_all([
            "h1", "h2", "h3", "h4", "p", "li"
        ])

        content = "\n\n".join(
            tag.get_text(" ", strip=True)
            for tag in paragraphs
            if tag.get_text(strip=True)
        )

        if len(content) < 500:
            raise ValueError("Insufficient text extracted.")

        title = (
            soup.title.get_text(strip=True)
            if soup.title
            else source["name"]
        )

        final_text = (
            f"Title: {title}\n"
            f"Source: {source['name']}\n"
            f"URL: {response.url}\n\n"
            f"Content:\n\n"
            f"{content}"
        )

        file_path = KNOWLEDGE_DIR / source["filename"]

        file_path.write_text(
            final_text,
            encoding="utf-8"
        )

        print(f"Saved: {file_path.name}")
        print(f"Extracted characters: {len(content)}")

        return True

    except Exception as error:

        print(f"Failed: {source['name']}")
        print(f"Error: {error}")

        return False


if __name__ == "__main__":

    print("===== PCOS KNOWLEDGE DOWNLOADER =====")

    successful = 0

    for source in SOURCES:

        if download_content(source):
            successful += 1

    print("\n===== DOWNLOAD COMPLETED =====")

    print(f"Successful: {successful}/{len(SOURCES)}")

    print(f"Saved location: {KNOWLEDGE_DIR}")