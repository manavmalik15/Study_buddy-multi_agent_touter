from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings


class RetrievalAgent:
    def __init__(self, collection_name="study_buddy_docs"):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.client = chromadb.Client(Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def chunk_text(self, text, chunk_size=120, overlap=30):
        words = text.split()
        chunks = []
        start = 0

        while start < len(words):
            end = start + chunk_size
            chunk = " ".join(words[start:end])
            chunks.append(chunk)
            start += chunk_size - overlap

        return chunks

    def index_document(self, text):
        chunks = self.chunk_text(text)

        existing = self.collection.get()
        if existing["ids"]:
            self.collection.delete(ids=existing["ids"])

        for i, chunk in enumerate(chunks):
            embedding = self.model.encode(chunk).tolist()
            self.collection.add(
                ids=[f"chunk_{i}"],
                embeddings=[embedding],
                documents=[chunk]
            )

        return chunks

    def retrieve(self, query, top_k=3):
        query_embedding = self.model.encode(query).tolist()

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        return results["documents"][0]