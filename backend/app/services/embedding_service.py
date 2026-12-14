"""
Gives the rest of the app an embedding model, after checking the API key.

Services call `get_embedding_model()` instead of creating OpenAIEmbeddings
themselves, so tests can swap in a fake model in one place.
"""
from langchain_core.embeddings import Embeddings

from app.core.config import settings
from app.core.exceptions import MissingAPIKeyError
from app.langchain.embeddings import get_embeddings


def get_embedding_model() -> Embeddings:
    if not settings.openai_api_key:
        raise MissingAPIKeyError()
    return get_embeddings()
