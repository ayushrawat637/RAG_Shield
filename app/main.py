from app.services.audit import log_event
from app.services.llm import build_prompt, generate_answer
from fastapi import FastAPI
from pydantic import BaseModel
from app.services.embeddings import generate_embeddings
from app.services.vector_store import search_embeddings
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from app.services.database import authenticate_user

app = FastAPI(title="RAG_Shield")
security = HTTPBasic()

def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security)
):
    user = authenticate_user(
        credentials.username,
        credentials.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Basic"}
        )

    log_event(
        username=user["username"],
        tenant_id=user["tenant_id"],
        role=user["role"],
        action="AUTH",
        status="SUCCESS",
        details="Authentication successful"
    )

    return user

@app.get("/")
def home():
    return {"message": "Welcome to RAG_Shield"}


@app.get("/health")
def health():
    return {"status": "healthy"}


class SearchRequest(BaseModel):
    question: str


@app.post("/search")
def search(
    request: SearchRequest,
    user=Depends(get_current_user)
):
    query_embedding = generate_embeddings([request.question])[0]

    results = search_embeddings(
        query_embedding,
        tenant_id=user["tenant_id"],
        role=user["role"]
    )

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

@app.post("/ask")
def ask(
    request: SearchRequest,
    user=Depends(get_current_user)
):
    query_embedding = generate_embeddings([request.question])[0]

    results = search_embeddings(
        query_embedding,
        tenant_id=user["tenant_id"],
        role=user["role"]
    )

    if not results:
        return {
            "question": request.question,
            "answer": "Insufficient authorized information.",
            "sources": []
        }

    context = "\n\n".join(
        result.payload["text"] for result in results
    )

    prompt = build_prompt(request.question, context)

    answer = generate_answer(prompt)

    sources = []

    for result in results:
        sources.append({
            "document_id": result.payload["document_id"],
            "tenant_id": result.payload["tenant_id"],
            "score": result.score
        })

    return {
        "question": request.question,
        "answer": answer,
        "sources": sources
    }