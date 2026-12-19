from fastapi import FastAPI

app = FastAPI(title="RAG_Shield")

@app.get("/")
def home():
    return {"message": "Welcome to RAG_Shield"}

@app.get("/health")
def health():
    return {"status": "healthy"}