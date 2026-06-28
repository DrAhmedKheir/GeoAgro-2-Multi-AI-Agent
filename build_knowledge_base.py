"""
Build RAG knowledge base from agronomy manuals.

Input:
    data/manuals/*.txt or *.md

Output:
    Chroma vector database in data/rag_db

Usage:
    python -m geoagro.rag.build_knowledge_base
"""

from pathlib import Path
from geoagro.config import settings


def simple_chunk(text: str, chunk_size: int = 1200, overlap: int = 150):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = max(end - overlap, end)
    return chunks


def build():
    try:
        import chromadb
        from sentence_transformers import SentenceTransformer
    except Exception as e:
        raise RuntimeError("Install chromadb and sentence-transformers first.") from e

    manuals_dir = Path(settings.manuals_dir)
    db_dir = Path(settings.rag_db_dir)
    db_dir.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=str(db_dir))
    collection = client.get_or_create_collection("geoagro_agronomy_manuals")
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    docs, ids, metas = [], [], []
    for file in list(manuals_dir.glob("*.txt")) + list(manuals_dir.glob("*.md")):
        text = file.read_text(encoding="utf-8", errors="ignore")
        for i, chunk in enumerate(simple_chunk(text)):
            docs.append(chunk)
            ids.append(f"{file.stem}_{i}")
            metas.append({"source": file.name, "chunk": i})

    if not docs:
        print("No manuals found in", manuals_dir)
        return

    embeddings = model.encode(docs).tolist()
    collection.upsert(documents=docs, ids=ids, metadatas=metas, embeddings=embeddings)
    print(f"Indexed {len(docs)} chunks into {db_dir}")


if __name__ == "__main__":
    build()
