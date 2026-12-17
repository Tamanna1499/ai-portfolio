import os
import httpx
from dotenv import load_dotenv

from database import SessionLocal
from models import KnowledgeChunk


load_dotenv()

VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL", "voyage-4-lite")
EMBEDDING_DIMENSIONS = 256

if not VOYAGE_EMBEDDING_MODEL:
    raise ValueError("VOYAGE_EMBEDDING_MODEL is not configured")

print("embedding model: ", VOYAGE_EMBEDDING_MODEL)

# def get_embedding_model():
#     global model

#     if model is None:
#         with model_lock:
#             if model is None:
#                 from sentence_transformers import SentenceTransformer
#                 print("Loading embedding model...")
#                 model = SentenceTransformer(EMBEDDING_MODEL_NAME)

#     return model

def generate_query_embedding(question):

    if not VOYAGE_API_KEY:
        raise ValueError("VOYAGE_API_KEY is not configured")

    response = httpx.post(
        "https://api.voyageai.com/v1/embeddings",
        headers = {
            "Authorization": f"Bearer {VOYAGE_API_KEY}",
            "Content-Type": "application/json",
        },
        json = {
            "input": [question],
            "model": VOYAGE_EMBEDDING_MODEL,
            "input_type": "query",
            "output_dimension": EMBEDDING_DIMENSIONS,
        },
        timeout=30,
    )

    response.raise_for_status()

    result = response.json()
    embedding = result["data"][0]["embedding"]

    if len(embedding) != EMBEDDING_DIMENSIONS:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSIONS} dimensions,"
            f"recieved {len(embedding)}"
        )
    return embedding


def retrieve_relevant_chunks(query_embedding, top_k=3):
    with SessionLocal() as session:
        results = (
            session.query(
                KnowledgeChunk,
                KnowledgeChunk.embedding.cosine_distance(
                    query_embedding
                ).label("distance")
            )
            .order_by("distance")
            .limit(top_k)
            .all()
        )

    return results