import os
import time
import httpx
from dotenv import load_dotenv
import sys

from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from langchain_text_splitters import RecursiveCharacterTextSplitter

from database import SessionLocal
from models import KnowledgeChunk

load_dotenv()

VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL")
EMBEDDING_DIMENSIONS = 256

KNOWLEDGE_BASE_DIR = Path("RAG_docs")
# EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

splitter = RecursiveCharacterTextSplitter(
    chunk_size = 2000,
    chunk_overlap = 300,
    separators=[
        "\n## ",
        "\n### ",
        "\n\n",
        "\n",
        ". ",
        " ",
        ""
    ],
    length_function = len,
)

def load_markdown_files():
    documents = []

    for file_path in KNOWLEDGE_BASE_DIR.glob("*.md"):
        content = file_path.read_text(encoding="utf-8")

        documents.append({
            "source": file_path.name,
            "content": content
        })

    return documents

def chunk_documents(documents):
    chunks = []

    for document in documents:
        split_chunks = splitter.split_text(document["content"])

        for index, chunk in enumerate(split_chunks):
            chunks.append({
                "content": chunk,
                "source": document["source"],
                "chunk_index": index
            })
    return chunks

def generate_embeddings(chunks):
    if not VOYAGE_API_KEY:
        raise ValueError("VOYAGE_API_KEY is not configured")

    texts = [chunk["content"] for chunk in chunks]

    batch_size = 8

    with httpx.Client(timeout=60) as client:
        for start in range(0, len(texts), batch_size):
            batch = texts[start:start + batch_size]

            response = client.post(
                "https://api.voyageai.com/v1/embeddings",
                headers = {
                    "Authorization": f"Bearer {VOYAGE_API_KEY}",
                    "Content-Type": "application/json",
                },
                json = {
                    "input": batch,
                    "model": VOYAGE_EMBEDDING_MODEL,
                    "input_type": "document",
                    "output_dimension": EMBEDDING_DIMENSIONS,
                },
            )

            response.raise_for_status()

            result = response.json()

            if len(result["data"]) != len(batch):
                raise ValueError("Mismatch between input chunks and returned embeddings")

            embeddings = sorted(
                result["data"],
                key = lambda item: item["index"]
            )

            for chunk, item in zip(chunks[start:start + batch_size], embeddings):
                embedding = item["embedding"]

                if len(embedding) != EMBEDDING_DIMENSIONS:
                    raise ValueError("Unexpected embedding dimensions")

                chunk["embedding"] = embedding

            print(
                f"Generated embeddings: "
                f"{min(start + batch_size, len(texts))}/{len(texts)}"
            )

            # Stay within the initial trial rate limit
            if start + batch_size < len(texts):
                time.sleep(21)

    return chunks

def save_chunks_to_database(chunks):
    with SessionLocal() as session:
        with session.begin():
            # Remove previous knowledge chunks to avoid duplicates
            session.query(KnowledgeChunk).delete(
                synchronize_session=False
            )

            records = [
                KnowledgeChunk(
                    content = chunk["content"],
                    source = chunk["source"],
                    chunk_index = chunk["chunk_index"],
                    embedding = chunk["embedding"]
                )
                for chunk in chunks
            ]

            session.add_all(records)
    print(f"\nChunks saved to database: {len(chunks)}")


if __name__ == "__main__":
    documents = load_markdown_files()
    chunks = chunk_documents(documents)

    print(f"Documents loaded: {len(documents)}")
    print(f"Chunks generated: {len(chunks)}")

    if not chunks:
        print("No chunks found. Nothing to ingest.")
    else:
        chunks = generate_embeddings(chunks)

        print(f"\nEmbeddings generated: {len(chunks)}")
        print(f"Embedding dimensions: {len(chunks[0]['embedding'])}")

        save_chunks_to_database(chunks)