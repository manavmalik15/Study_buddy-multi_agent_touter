import warnings

warnings.filterwarnings(
    "ignore",
    message=r"Accessing `__path__` from `\.models\..*`\. Returning `__path__` instead\..*",
)

from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings


class RetrievalAgent:
    def __init__(self, collection_name="study_buddy_docs", model_name="all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self.client = chromadb.Client(Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def _get_model(self):
        if self.model is None:
            try:
                self.model = SentenceTransformer(self.model_name)
            except Exception as exc:
                raise RuntimeError(
                    "Could not load the embedding model. If this is your first run, "
                    "make sure you have internet access so Hugging Face can download "
                    f"'{self.model_name}', or use an environment where it is already cached."
                ) from exc
        return self.model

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
        model = self._get_model()
        chunks = self.chunk_text(text)

        existing = self.collection.get()
        if existing["ids"]:
            self.collection.delete(ids=existing["ids"])

        for i, chunk in enumerate(chunks):
            embedding = model.encode(chunk).tolist()
            self.collection.add(
                ids=[f"chunk_{i}"],
                embeddings=[embedding],
                documents=[chunk]
            )

        return chunks

    def retrieve(self, query, top_k=3):
        model = self._get_model()
        query_embedding = model.encode(query).tolist()

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        return results["documents"][0]
