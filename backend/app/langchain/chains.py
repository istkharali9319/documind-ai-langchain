"""
LLM + CHAIN
-----------
* LLM (Chat Model) - ChatOpenAI wraps OpenAI's chat API. temperature=0 makes
  answers factual and repeatable (less "creative").
* Output Parser    - StrOutputParser turns the model's message object into a plain string.
* Chain (LCEL)     - LangChain Expression Language connects steps with `|`,
  like a Unix pipe. Each step's output becomes the next step's input:

      {"context": ..., "question": ...}
            -> QA_PROMPT          (fills the template, produces chat messages)
            -> ChatOpenAI         (produces an AIMessage)
            -> StrOutputParser    (produces a str)

  Every step is a "Runnable", so the whole chain has .invoke(), .stream() and .batch().
"""
from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI

from app.core.config import settings
from app.prompts.qa_prompt import QA_PROMPT


def get_llm() -> BaseChatModel:
    return ChatOpenAI(
        model=settings.openai_chat_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )


def format_docs(docs: list[Document]) -> str:
    """Join retrieved chunks into one context string, labelled with source and page."""
    return "\n\n---\n\n".join(
        f"[{d.metadata.get('source', '?')}, page {d.metadata.get('page', 0) + 1}]\n{d.page_content}"
        for d in docs
    )


def build_qa_chain() -> Runnable:
    """prompt | llm | parser  ->  takes {"context", "question"}, returns a string."""
    return QA_PROMPT | get_llm() | StrOutputParser()
