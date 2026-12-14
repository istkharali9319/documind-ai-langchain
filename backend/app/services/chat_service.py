"""
The full RAG pipeline (Retrieval Augmented Generation):

  1. Retrieval:  find the chunks most relevant to the question.
  2. Augmented:  put those chunks into the prompt as "context".
  3. Generation: the LLM writes an answer using ONLY that context.

The LLM never "learned" your resume. We hand it the relevant parts every time.
"""
import logging

from app.langchain import chains
from app.schemas.chat import ChatResponse
from app.services.retrieval_service import retrieve_relevant_chunks
from app.utils.response_formatter import format_sources

logger = logging.getLogger(__name__)


def answer_question(question: str) -> ChatResponse:
    docs = retrieve_relevant_chunks(question)  # 1. Retrieval

    chain = chains.build_qa_chain()  # prompt | llm | parser
    answer = chain.invoke(  # 2. Augment + 3. Generate
        {"context": chains.format_docs(docs), "question": question}
    )

    logger.info("Answered a question using %d chunks", len(docs))
    return ChatResponse(answer=answer, sources=format_sources(docs))
