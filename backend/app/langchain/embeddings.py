"""
EMBEDDINGS
----------
An embedding model turns text into a list of numbers (a vector), e.g.
"Python developer" -> [0.012, -0.98, 0.33, ...] (1536 numbers for text-embedding-3-small).

Texts with similar MEANING get vectors that are close together, so
"Python developer" ends up near "experienced in Django" even though they
share no words. This is what makes semantic search possible.
"""
from langchain_core.embeddings import Embeddings
from langchain_openai import OpenAIEmbeddings

from app.core.config import settings


def get_embeddings() -> Embeddings:
    return OpenAIEmbeddings(
        model=settings.openai_embedding_model,
        api_key=settings.openai_api_key,
    )
