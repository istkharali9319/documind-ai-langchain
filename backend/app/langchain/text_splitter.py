"""
TEXT SPLITTER
-------------
Cuts Documents into smaller chunks. Why not use whole pages?
  1. LLMs have a limited context window, so we can only send a few pieces of text.
  2. Small, focused chunks give much better search results than whole pages.

RecursiveCharacterTextSplitter tries to split on paragraphs ("\\n\\n") first,
then lines, then words, so chunks stay readable.
  * chunk_size    - max characters per chunk.
  * chunk_overlap - characters repeated between neighbouring chunks, so a
                    sentence cut in half still appears whole in one chunk.
Every chunk keeps the metadata (source, page) of the page it came from.
"""
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings


def get_text_splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        add_start_index=True,  # stores where each chunk starts in the page
    )


def split_documents(documents: list[Document]) -> list[Document]:
    return get_text_splitter().split_documents(documents)
