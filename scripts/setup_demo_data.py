
from qdrant_client.models import FieldCondition, Filter, MatchValue

from app.config import COLLECTION_NAME
from app.services.embeddings import generate_embeddings
from app.services.text_splitter import clean_text, split_text
from app.services.vector_store import (
    client,
    create_collection,
    store_embeddings,
)

DOCUMENTS = [
    {
        "tenant_id": "company_1",
        "document_id": "demo_leave_policy",
        "allowed_roles": ["admin", "hr", "employee"],
        "text": (
            "Company 1 Leave Policy. Employees receive "
            "20 paid leaves and 10 sick leaves per year."
        ),
    },
    {
        "tenant_id": "company_1",
        "document_id": "demo_salary",
        "allowed_roles": ["admin", "hr"],
        "text": (
            "Company 1 Salary Report. The monthly salary "
            "of the demonstration employee is Rs. 60,000."
        ),
    },
    {
        "tenant_id": "company_1",
        "document_id": "demo_confidential",
        "allowed_roles": ["admin"],
        "text": (
            "Company 1 Confidential Report. "
            "The acquisition budget is Rs. 50 crore."
        ),
    },
    {
        "tenant_id": "company_2",
        "document_id": "demo_leave_policy",
        "allowed_roles": ["admin", "hr", "employee"],
        "text": (
            "Company 2 Leave Policy. Employees receive "
            "15 paid leaves and 8 sick leaves per year."
        ),
    },
    {
        "tenant_id": "company_2",
        "document_id": "demo_confidential",
        "allowed_roles": ["admin"],
        "text": (
            "Company 2 Confidential Report. "
            "The acquisition budget is Rs. 30 crore."
        ),
    },
]


def document_exists(tenant_id, document_id):
    result = client.count(
        collection_name=COLLECTION_NAME,
        count_filter=Filter(
            must=[
                FieldCondition(
                    key="tenant_id",
                    match=MatchValue(value=tenant_id),
                ),
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id),
                ),
            ]
        ),
        exact=True,
    )

    return result.count > 0


def setup_demo_data():
    create_collection()

    for document in DOCUMENTS:
        tenant_id = document["tenant_id"]
        document_id = document["document_id"]

        if document_exists(tenant_id, document_id):
            print(f"Skipping existing document: {tenant_id}/{document_id}")
            continue

        cleaned_text = clean_text(document["text"])
        chunks = split_text(cleaned_text)
        embeddings = generate_embeddings(chunks)

        store_embeddings(
            chunks,
            embeddings,
            tenant_id,
            document_id,
            document["allowed_roles"],
        )

        print(f"Ingested: {tenant_id}/{document_id}")

    print("\nDemo data setup completed successfully!")


if __name__ == "__main__":
    try:
        setup_demo_data()
    finally:
        client.close()
