import chromadb
from chromadb.config import Settings
from config import settings
import uuid

class VectorMemory:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=str(settings.VECTOR_DB_PATH))
        self.collection = self.client.get_or_create_collection(name="agency_memory")

    def add_text(self, text: str, metadata: dict = None):
        """
        Adds text to the vector database.
        """
        if metadata is None:
            metadata = {}
        
        doc_id = str(uuid.uuid4())
        self.collection.add(
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )
        print(f"Stored document in memory: {doc_id}")

    def query_similar(self, query_text: str, n_results: int = 3):
        """
        Retrieves similar documents from memory.
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        return results['documents'][0] if results['documents'] else []

# Global memory instance
memory = VectorMemory()
