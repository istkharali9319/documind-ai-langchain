"""
DOCUMENT LOADER
---------------
A Document Loader reads a source (PDF, web page, CSV, ...) and returns a list
of `Document` objects. A Document is LangChain's basic unit of text:

    Document(page_content="the text...", metadata={"source": "resume.pdf", "page": 0})

PyPDFLoader returns ONE Document PER PAGE. Page numbers in metadata are 0-based.
"""
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


def load_pdf(path: Path) -> list[Document]:
    return PyPDFLoader(str(path)).load()
