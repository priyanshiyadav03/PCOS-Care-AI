from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from services.chatbot_service import ask_chatbot


router = APIRouter(
    prefix="/api/chatbot",
    tags=["PCOS AI Chatbot"]
)


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )


@router.get("/metadata")
def chatbot_metadata():

    return {
        "name": "PCOS AI Health Assistant",
        "architecture": "Retrieval Augmented Generation",
        "llm": "qwen2.5:3b",
        "embedding_model": "nomic-embed-text:latest",
        "vector_database": "ChromaDB",
        "knowledge_sources": [
            "World Health Organization",
            "NIH - NICHD"
        ],
        "purpose": "PCOS education and awareness",
        "disclaimer": "Not a medical diagnosis."
    }


@router.post("/ask")
def chat(request: ChatRequest):

    try:

        result = ask_chatbot(request.question)

        # Remove duplicate source links

        unique_sources = []
        seen_urls = set()

        for source in result.get("sources", []):

            url = source.get("url")

            if url not in seen_urls:

                unique_sources.append(source)
                seen_urls.add(url)

        result["unique_sources"] = unique_sources

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Chatbot service is currently unavailable."
        )