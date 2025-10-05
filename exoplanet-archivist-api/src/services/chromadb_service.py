from chromadb import Client

class ChromaDBService:
    def __init__(self, db_url: str):
        self.client = Client(db_url)

    def query(self, collection_name: str, query_vector: list, top_k: int = 5):
        collection = self.client.get_collection(collection_name)
        results = collection.query(query_vector=query_vector, n_results=top_k)
        return results

    def add_vector(self, collection_name: str, vector: list, metadata: dict):
        collection = self.client.get_collection(collection_name)
        collection.add(vectors=[vector], metadatas=[metadata])

    def update_vector(self, collection_name: str, vector_id: str, new_vector: list, new_metadata: dict):
        collection = self.client.get_collection(collection_name)
        collection.update(ids=[vector_id], vectors=[new_vector], metadatas=[new_metadata])

    def delete_vector(self, collection_name: str, vector_id: str):
        collection = self.client.get_collection(collection_name)
        collection.delete(ids=[vector_id])