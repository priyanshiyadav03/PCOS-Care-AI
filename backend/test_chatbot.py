import json

from services.chatbot_service import (
    ask_chatbot,
    retrieve_documents
)


question = "What are the common symptoms of PCOS?"


# Test 1: Similarity search

print("\n===== RETRIEVAL TEST =====")

documents = retrieve_documents(question)

for i, doc in enumerate(documents, start=1):

    print(f"\nDocument {i}")

    print("Source:", doc.metadata.get("organization"))

    print("URL:", doc.metadata.get("url"))

    print("Content:", doc.page_content[:500])


# Test 2: RAG answer generation

print("\n===== CHATBOT TEST =====")

result = ask_chatbot(question)

print(
    json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    )
)