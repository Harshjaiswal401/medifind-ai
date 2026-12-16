
import os
import chromadb
import uuid
from pathlib import Path

# Permanent vector database
DB_PATH = Path(os.getenv("CHROMA_DB_DIR", "backend/chroma_db"))
DB_PATH.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

# Create medicine knowledge collection
collection = client.get_or_create_collection(
    name="medicine_knowledge"
)


def split_text(text, chunk_size=1200, overlap=200):
    """Divide document into overlapping text chunks."""

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def ingest_text(text, file_id, filename):
    """Store extracted document chunks in ChromaDB."""

    chunks = split_text(text)

    if not chunks:
        return 0

    ids = [
        f"{file_id}_{i}_{uuid.uuid4().hex[:8]}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "file_id": file_id,
            "filename": filename,
            "chunk_index": i,
            "document_type": "medicine_document"
        }
        for i in range(len(chunks))
    ]

    # ChromaDB automatically generates embeddings
    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )

    return len(chunks)


def search_knowledge(question, results=3):
    """Search relevant document chunks."""

    if collection.count() == 0:
        return []

    results = min(results, collection.count())

    response = collection.query(
        query_texts=[question],
        n_results=results
    )

    documents = response.get("documents", [[]])[0]
    metadatas = response.get("metadatas", [[]])[0]

    output = []

    for document, metadata in zip(documents, metadatas):
        output.append({
            "content": document,
            "source": metadata.get("filename"),
            "chunk_index": metadata.get("chunk_index")
        })

    return output


def get_knowledge_count():
    return collection.count()
