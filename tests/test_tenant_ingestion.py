from app.services.text_splitter import clean_text, split_text
from app.services.embeddings import generate_embeddings
from app.services.vector_store import (
    create_collection,
    store_embeddings,
    client
)


def ingest_document(file_path, tenant_id, document_id, allowed_roles):
    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()

    cleaned_text = clean_text(text)
    chunks = split_text(cleaned_text)
    embeddings = generate_embeddings(chunks)

    store_embeddings(
        chunks,
        embeddings,
        tenant_id,
        document_id,
        allowed_roles
    )


try:
    create_collection()

    ingest_document(
        "data/company_1_salary.txt",
        "company_1",
        "salary_1",
        ["admin", "hr"]
    )

    ingest_document(
        "data/company_1_confidential.txt",
        "company_1",
        "confidential_1",
        ["admin"]
    )

    print("Role-based documents stored successfully!")

finally:
    client.close()