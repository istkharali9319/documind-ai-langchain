"""
Retrieval layer tests: splitter, retriever, deletion and persistence.

With DeterministicFakeEmbedding, identical text gives an identical vector, so
searching for a chunk's exact text must return that chunk first.
"""
from langchain_core.documents import Document

from app.core.config import settings
from app.langchain.text_splitter import split_documents
from app.services.retrieval_service import retrieve_relevant_chunks
from app.services.vector_service import vector_service

CHUNKS = [
    Document(page_content="Skills: Python, FastAPI, Django", metadata={"source": "a.pdf", "page": 0}),
    Document(page_content="Education: B.Tech Computer Science", metadata={"source": "a.pdf", "page": 0}),
    Document(page_content="Hobbies: chess and hiking", metadata={"source": "a.pdf", "page": 1}),
]


def test_splitter_creates_overlapping_chunks(monkeypatch):
    monkeypatch.setattr(settings, "chunk_size", 100)
    monkeypatch.setattr(settings, "chunk_overlap", 20)
    page = Document(page_content=" ".join(f"word{i}" for i in range(200)), metadata={"page": 0})

    chunks = split_documents([page])

    assert len(chunks) > 1
    assert all(len(c.page_content) <= 100 for c in chunks)
    assert all(c.metadata["page"] == 0 for c in chunks)  # metadata is kept
    last_word_of_first = chunks[0].page_content.split()[-1]
    assert last_word_of_first in chunks[1].page_content  # overlap


def test_retriever_returns_most_similar_chunk_first(uploaded):
    # `uploaded` makes the repository non-empty; add our own chunks too.
    vector_service.add_chunks(CHUNKS)
    results = retrieve_relevant_chunks("Education: B.Tech Computer Science", k=2)
    assert len(results) == 2
    assert results[0].page_content == "Education: B.Tech Computer Science"


def test_deleted_chunks_are_not_retrieved(uploaded):
    ids = vector_service.add_chunks(CHUNKS)
    vector_service.delete_chunks([ids[2]])  # remove "Hobbies"
    results = retrieve_relevant_chunks("Hobbies: chess and hiking", k=10)
    assert all("Hobbies" not in d.page_content for d in results)


def test_index_is_reloaded_from_disk(uploaded):
    vector_service.add_chunks(CHUNKS)
    vector_service.unload()  # simulate a server restart

    results = retrieve_relevant_chunks("Skills: Python, FastAPI, Django", k=1)
    assert results[0].page_content == "Skills: Python, FastAPI, Django"
