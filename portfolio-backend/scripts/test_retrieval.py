import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from sentence_transformers import SentenceTransformer

from database import SessionLocal
from models import KnowledgeChunk

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

def generate_query_embedding(question):
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)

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

if __name__ == "__main__":
    question = "How did Tamanna fix duplicate responses in Voice Mode?"

    query_embedding = generate_query_embedding(question)

    print("Question: ", question)
    print("Embedding dimensions: ", len(query_embedding))
    # print("Sample embedding: ", query_embedding[:10])

    results = retrieve_relevant_chunks(query_embedding)
    print("\nRetrieved chunks:")

    for chunk, distance in results:
        print("\nSource: ", chunk.source)
        print("Chunk index: ", chunk.chunk_index)
        print("Cosine distance: ", round(distance, 4))
        print("Content: ", chunk.content[:500])
        print("-" * 60)

