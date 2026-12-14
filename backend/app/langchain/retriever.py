"""
RETRIEVER
---------
A simple interface on top of a vector store:
    retriever.invoke("What are the skills?")  ->  [Document, Document, ...]

Chains talk to a retriever, not to FAISS directly, so you could swap FAISS
for Chroma or Pinecone later without changing the chain.

search_type="similarity" with k=4 means: return the 4 most similar chunks.
"""
from langchain_core.vectorstores import VectorStore, VectorStoreRetriever

from app.core.config import settings


def get_retriever(store: VectorStore, k: int | None = None) -> VectorStoreRetriever:
    return store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k or settings.retriever_k},
    )
