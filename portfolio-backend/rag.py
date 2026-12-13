import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from database import SessionLocal
from models import KnowledgeChunk


load_dotenv()

EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME")

if not EMBEDDING_MODEL_NAME:
    raise ValueError("EMBEDDING_MODEL_NAME is not configured")

print("embedding model: ", EMBEDDING_MODEL_NAME)

model = SentenceTransformer(EMBEDDING_MODEL_NAME)

def generate_query_embedding(question):

    embedding = model.encode(
        question,
        convert_to_numpy=True
    )

    return embedding.tolist()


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