import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

from database import SessionLocal
from models import KnowledgeChunk

KNOWLEDGE_BASE_DIR = Path("RAG_docs")
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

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
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    texts = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding.tolist()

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