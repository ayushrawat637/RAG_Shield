from fastapi import FastAPI
from pydantic import BaseModel
from app.services.embeddings import generate_embeddings
from app.services.vector_store import search_embeddings

app = FastAPI(title="RAG_Shield")


@app.get("/")
def home():
    return {"message": "Welcome to RAG_Shield"}


@app.get("/health")
def health():
    return {"status": "healthy"}


class SearchRequest(BaseModel):
    question: str


@app.post("/search")
def search(request: SearchRequest):
    query_embedding = generate_embeddings(
        [request.question]
    )[0]

    results = search_embeddings(query_embedding)

    response = []

    for result in results:
        response.append({
            "text": result.payload["text"],
            "score": result.score,
            "tenant_id": result.payload["tenant_id"],
            "document_id": result.payload["document_id"]
        })

    return {
        "question": request.question,
        "results": response
    }