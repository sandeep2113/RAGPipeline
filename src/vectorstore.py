import os
import uuid
from typing import List, Any
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter

class ChromaVectorStore:
    def __init__(self, persist_dir: str = "data/vector_store", chunk_size: int = 1000, chunk_overlap: int = 200, collection_name: str = "rag_documents"):
        self.persist_dir = persist_dir
        os.makedirs(self.persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "l2"},
        )
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def count(self) -> int:
        return self.collection.count()

    def build_from_documents(self, documents: List[Any]):
        print(f"[INFO] Building vector store from {len(documents)} raw documents...")
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )
        chunks = splitter.split_documents(documents)
        if not chunks:
            print("[INFO] No document chunks to add.")
            return

        self.collection.add(
            ids=[uuid.uuid4().hex for _ in chunks],
            documents=[chunk.page_content for chunk in chunks],
            metadatas=[{"text": chunk.page_content} for chunk in chunks],
        )
        print(f"[INFO] Vector store built and saved to {self.persist_dir}")

    def query(self, query_text: str, top_k: int = 5):
        count = self.collection.count()
        if count == 0 or top_k <= 0:
            return []

        matches = self.collection.query(
            query_texts=[query_text],
            n_results=min(top_k, count),
        )
        results = []
        ids = matches["ids"][0]
        distances = matches["distances"][0]
        metadatas = matches["metadatas"][0]
        documents = matches["documents"][0]
        for idx, dist, metadata, document in zip(ids, distances, metadatas, documents):
            metadata = metadata or {}
            if "text" not in metadata and document is not None:
                metadata = {**metadata, "text": document}
            results.append({"index": idx, "distance": dist, "metadata": metadata})
        return results
