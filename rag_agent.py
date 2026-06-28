from pathlib import Path
from geoagro.config import settings
from geoagro.schemas import FarmerRequest, AgentResult


class RAGKnowledgeAgent:
    """
    Agronomy Knowledge Agent.

    Production:
    - Build Chroma DB using geoagro/rag/build_knowledge_base.py.
    - Add ICARDA manuals, packages of practices, crop calendars and extension content.
    """

    def run(self, req: FarmerRequest) -> AgentResult:
        try:
            import chromadb
            from sentence_transformers import SentenceTransformer

            db_dir = Path(settings.rag_db_dir)
            if not db_dir.exists():
                raise RuntimeError("RAG database does not exist.")

            client = chromadb.PersistentClient(path=str(db_dir))
            collection = client.get_or_create_collection("geoagro_agronomy_manuals")
            model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
            query = f"{req.country} {req.system} {req.crop} {req.crop_stage or ''} {req.question}"
            embedding = model.encode([query]).tolist()[0]
            result = collection.query(query_embeddings=[embedding], n_results=3)

            docs = result.get("documents", [[]])[0]
            metas = result.get("metadatas", [[]])[0]
            data = {"retrieved_context": docs, "sources": metas}
            return AgentResult(agent_name="RAG Knowledge Agent", status="success", data=data, confidence=0.82)
        except Exception as e:
            fallback = {
                "retrieved_context": [
                    "Use crop-specific packages of practices, local agronomic rules, and expert validation.",
                    "For irrigation decisions, combine weather forecast, soil water holding capacity, IoT soil moisture and APSIM simulation."
                ],
                "sources": ["fallback_knowledge"],
            }
            return AgentResult(agent_name="RAG Knowledge Agent", status="fallback", data=fallback, confidence=0.55, notes=str(e))
