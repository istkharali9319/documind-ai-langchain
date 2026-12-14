"""
RAG step 1 - Retrieval: find the chunks most relevant to a question.
"""
from langchain_core.documents import Document

from app.core.exceptions import NoDocumentsError
from app.langchain.retriever import get_retriever
from app.repositories.document_repository import document_repository
from app.services.vector_service import vector_service


def retrieve_relevant_chunks(question: str, k: int | None = None) -> list[Document]:
    if not document_repository.list_all():
        raise NoDocumentsError("Please upload a PDF before asking questions.")

    store = vector_service.get_store()
    if store is None:
        raise NoDocumentsError("The search index is missing. Please upload the PDF again.")

    # A retriever is a Runnable: .invoke(question) -> list[Document]
    return get_retriever(store, k).invoke(question)
