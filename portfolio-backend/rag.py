import os
from dotenv import load_dotenv
from threading import Lock

from database import SessionLocal
from models import KnowledgeChunk


load_dotenv()

EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME")

if not EMBEDDING_MODEL_NAME:
    raise ValueError("EMBEDDING_MODEL_NAME is not configured")

model = None
model_lock = Lock()

# print("embedding model: ", EMBEDDING_MODEL_NAME)

# model = SentenceTransformer(EMBEDDING_MODEL_NAME)

def get_embedding_model():
    global model

    if model is None:
        with model_lock:
            if model is None:
                from sentence_transformers import SentenceTransformer
                print("Loading embedding model...")
                model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    return model

def generate_query_embedding(question):

    embedding_model = get_embedding_model()

    embedding = embedding_model.encode(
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