
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams,
)

from app.config import (
    COLLECTION_NAME,
    EMBEDDING_DIMENSION,
    QDRANT_PATH,
    RETRIEVAL_LIMIT,
    SIMILARITY_THRESHOLD,
)

client = QdrantClient(path=QDRANT_PATH)

VALID_ROLES = {"admin", "hr", "employee"}


# Validate document permissions
def validate_roles(allowed_roles):
    if not isinstance(allowed_roles, list) or not allowed_roles:
        raise ValueError("At least one allowed role is required.")

    for role in allowed_roles:
        if not isinstance(role, str) or role not in VALID_ROLES:
            raise ValueError(f"Invalid role: {role}")


# Create vector collection
def create_collection():
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=EMBEDDING_DIMENSION,
                distance=Distance.COSINE
            )
        )

    print("Collection is ready!")


# Store document embeddings
def store_embeddings(
    chunks, embeddings, tenant_id, document_id, allowed_roles
):
    validate_roles(allowed_roles)

    points = []

    for chunk, embedding in zip(chunks, embeddings, strict=True):
        point = PointStruct(
            id=str(uuid4()),
            vector=embedding,
            payload={
                "text": chunk,
                "tenant_id": tenant_id,
                "document_id": document_id,
                "allowed_roles": allowed_roles
            }
        )

        points.append(point)

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )

    print(f"{len(points)} chunks stored successfully!")


# Update document permissions
def update_document_roles(tenant_id, document_id, allowed_roles):
    validate_roles(allowed_roles)

    client.set_payload(
        collection_name=COLLECTION_NAME,
        payload={
            "allowed_roles": allowed_roles
        },
        points=Filter(
            must=[
                FieldCondition(
                    key="tenant_id",
                    match=MatchValue(value=tenant_id)
                ),
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id)
                )
            ]
        )
    )

    print(f"Permissions updated for {document_id}")


# Search authorized document embeddings
def search_embeddings(
    query_embedding, tenant_id, role, limit=RETRIEVAL_LIMIT
):
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        query_filter=Filter(
            must=[
                FieldCondition(
                    key="tenant_id",
                    match=MatchValue(value=tenant_id)
                ),
                FieldCondition(
                    key="allowed_roles",
                    match=MatchValue(value=role)
                )
            ]
        ),
        limit=limit,
        score_threshold=SIMILARITY_THRESHOLD
    )

    return results.points


if __name__ == "__main__":
    create_collection()
    client.close()
