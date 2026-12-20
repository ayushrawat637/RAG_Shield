from qdrant_client.models import Filter, FieldCondition, MatchValue
from qdrant_client.models import PointStruct
from uuid import uuid4
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

client = QdrantClient(path="data/qdrant")

COLLECTION_NAME = "documents"


def create_collection():
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )

    print("Collection is ready!")

def store_embeddings(chunks, embeddings, tenant_id, document_id, allowed_roles):
    points = []

    for chunk, embedding in zip(chunks, embeddings):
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

def update_document_roles(tenant_id, document_id, allowed_roles):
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

def search_embeddings(query_embedding, tenant_id, role, limit=3):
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
        score_threshold=0.4
    )

    return results.points


if __name__ == "__main__":
    create_collection()
    client.close()