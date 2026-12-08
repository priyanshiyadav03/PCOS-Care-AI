from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma


BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
VECTOR_DB_DIR = BASE_DIR / "vector_db"


# 1. Load text documents

def load_documents():

    documents = []

    txt_files = sorted(KNOWLEDGE_DIR.glob("*.txt"))

    if not txt_files:
        raise FileNotFoundError(
            "No TXT files found in knowledge_base."
        )

    print(f"Total text files found: {len(txt_files)}")

    for file_path in txt_files:

        print(f"\nReading: {file_path.name}")

        raw_text = file_path.read_text(
            encoding="utf-8"
        ).strip()

        header, separator, content = raw_text.partition(
            "\nContent:"
        )

        if not separator or not content.strip():
            print("Skipping invalid or empty document")
            continue

        metadata = {
            "source": file_path.name,
            "title": file_path.stem,
            "organization": "",
            "url": ""
        }

        for line in header.splitlines():

            if line.startswith("Title:"):
                metadata["title"] = line.split(":", 1)[1].strip()

            elif line.startswith("Source:"):
                metadata["organization"] = line.split(":", 1)[1].strip()

            elif line.startswith("URL:"):
                metadata["url"] = line.split(":", 1)[1].strip()

        documents.append(
            Document(
                page_content=content.strip(),
                metadata=metadata
            )
        )

        print(f"Characters: {len(content)}")
        print(f"Source URL: {metadata['url']}")

    return documents


# 2. Text chunking

def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)

    print(f"\nTotal chunks: {len(chunks)}")

    return chunks


# 3. Create vector database

def create_vector_database(chunks):

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text:latest",
        base_url="http://localhost:11434"
    )

    VECTOR_DB_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    vector_db = Chroma(
        collection_name="pcos_knowledge",
        embedding_function=embeddings,
        persist_directory=str(VECTOR_DB_DIR)
    )

    existing_ids = vector_db.get()["ids"]

    if existing_ids:
        vector_db.delete(ids=existing_ids)

    print("\nGenerating embeddings...")

    batch_size = 32

    for i in range(0, len(chunks), batch_size):

        batch = chunks[i:i + batch_size]

        vector_db.add_documents(batch)

        print(
            f"Processed "
            f"{min(i + batch_size, len(chunks))}"
            f"/{len(chunks)} chunks"
        )

    return vector_db


# 4. Main execution

if __name__ == "__main__":

    print("===== PCOS KNOWLEDGE BASE =====")

    documents = load_documents()

    if not documents:
        raise ValueError("No valid documents found.")

    print(f"\nTotal documents: {len(documents)}")

    chunks = split_documents(documents)

    vector_db = create_vector_database(chunks)

    print("\n===== BUILD COMPLETED =====")

    print("Database location:", VECTOR_DB_DIR)

    print(
        "Total stored chunks:",
        len(vector_db.get()["ids"])
    )

    print("Knowledge base created successfully!")