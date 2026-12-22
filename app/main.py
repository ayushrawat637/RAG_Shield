
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel, Field, field_validator

from app.config import (
    ASK_RATE_LIMIT,
    AUDIT_RATE_LIMIT,
    AUTH_RATE_LIMIT,
    FAILED_AUTH_RATE_LIMIT,
    RATE_LIMIT_WINDOW,
    SEARCH_RATE_LIMIT,
)
from app.services.audit import get_audit_logs, log_event
from app.services.database import authenticate_user
from app.services.embeddings import generate_embeddings
from app.services.llm import build_prompt, generate_answer
from app.services.prompt_guard import detect_prompt_injection
from app.services.rate_limiter import is_rate_limited
from app.services.vector_store import search_embeddings

app = FastAPI(title="RAG_Shield")
security = HTTPBasic()


# Rate limiting
def enforce_rate_limit(key, max_requests, user=None):
    if is_rate_limited(key, max_requests):
        if user is not None:
            log_event(
                username=user["username"],
                tenant_id=user["tenant_id"],
                role=user["role"],
                action="RATE_LIMIT",
                status="BLOCKED",
                details="Request limit exceeded"
            )

        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please try again later.",
            headers={"Retry-After": str(RATE_LIMIT_WINDOW)}
        )


# Authentication
def get_current_user(
    request: Request,
    credentials: HTTPBasicCredentials = Depends(security)
):
    client_ip = request.client.host if request.client else "unknown"

    enforce_rate_limit(
        key=f"auth:{client_ip}",
        max_requests=AUTH_RATE_LIMIT
    )

    user = authenticate_user(
        credentials.username,
        credentials.password
    )

    if user is None:
        log_event(
            username=credentials.username,
            tenant_id=None,
            role=None,
            action="AUTH",
            status="FAILED",
            details="Invalid username or password"
        )

        enforce_rate_limit(
            key=f"auth_failed:{client_ip}",
            max_requests=FAILED_AUTH_RATE_LIMIT
        )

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


# Admin authorization
def require_admin(user=Depends(get_current_user)):
    if user["role"] != "admin":
        log_event(
            username=user["username"],
            tenant_id=user["tenant_id"],
            role=user["role"],
            action="ACCESS_DENIED",
            status="BLOCKED",
            details="Admin privileges required"
        )

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )

    return user


# Prompt injection protection
def check_prompt(question, user):
    if detect_prompt_injection(question):
        log_event(
            username=user["username"],
            tenant_id=user["tenant_id"],
            role=user["role"],
            action="PROMPT_INJECTION",
            status="BLOCKED",
            details="Suspicious instruction detected"
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Suspicious prompt detected"
        )


# Home endpoint
@app.get("/")
def home():
    return {"message": "Welcome to RAG_Shield"}


# Health endpoint
@app.get("/health")
def health():
    return {"status": "healthy"}


# Request model
class SearchRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=1000,
        strict=True
    )

    @field_validator("question", mode="before")
    @classmethod
    def validate_question(cls, value):
        if isinstance(value, str):
            value = value.strip()

        return value


# Search endpoint
@app.post("/search")
def search(
    request: SearchRequest,
    user=Depends(get_current_user)
):
    enforce_rate_limit(
        key=f"search:{user['user_id']}",
        max_requests=SEARCH_RATE_LIMIT,
        user=user
    )

    check_prompt(request.question, user)

    query_embedding = generate_embeddings(
        [request.question]
    )[0]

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

    log_event(
        username=user["username"],
        tenant_id=user["tenant_id"],
        role=user["role"],
        action="SEARCH",
        status="SUCCESS" if response else "NO_RESULTS",
        details=f"Retrieved {len(response)} chunks"
    )

    return {
        "question": request.question,
        "results": response
    }


# Ask endpoint
@app.post("/ask")
def ask(
    request: SearchRequest,
    user=Depends(get_current_user)
):
    enforce_rate_limit(
        key=f"ask:{user['user_id']}",
        max_requests=ASK_RATE_LIMIT,
        user=user
    )

    check_prompt(request.question, user)

    query_embedding = generate_embeddings(
        [request.question]
    )[0]

    results = search_embeddings(
        query_embedding,
        tenant_id=user["tenant_id"],
        role=user["role"]
    )

    if not results:
        log_event(
            username=user["username"],
            tenant_id=user["tenant_id"],
            role=user["role"],
            action="ASK",
            status="NO_RESULTS",
            details="No authorized chunks retrieved"
        )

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

    log_event(
        username=user["username"],
        tenant_id=user["tenant_id"],
        role=user["role"],
        action="ASK",
        status="SUCCESS",
        details=f"Processed {len(sources)} authorized chunks"
    )

    return {
        "question": request.question,
        "answer": answer,
        "sources": sources
    }


# Admin-only audit logs endpoint
@app.get("/audit-logs")
def audit_logs(user=Depends(require_admin)):
    enforce_rate_limit(
        key=f"audit:{user['user_id']}",
        max_requests=AUDIT_RATE_LIMIT,
        user=user
    )

    logs = get_audit_logs(
        tenant_id=user["tenant_id"]
    )

    return {
        "tenant_id": user["tenant_id"],
        "total_logs": len(logs),
        "logs": logs
    }


# Current user profile endpoint
@app.get("/me")
def get_me(current_user=Depends(get_current_user)):
    return {
        "username": current_user["username"],
        "tenant_id": current_user["tenant_id"],
        "role": current_user["role"]
    }
