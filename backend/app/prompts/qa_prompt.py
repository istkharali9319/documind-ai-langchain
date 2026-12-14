"""
PROMPT TEMPLATE
---------------
A prompt with {placeholders} that are filled in at run time. Keeping prompts
in their own folder makes them easy to find and tweak without touching code.

ChatPromptTemplate builds a list of chat messages:
  * "system" message - instructions for the model (its "rules")
  * "human" message  - what the user asked
Here {context} will be the retrieved PDF chunks and {question} the user's question.
"""
from langchain_core.prompts import ChatPromptTemplate

QA_SYSTEM_PROMPT = """You are a helpful assistant that answers questions about the user's uploaded documents (for example a resume).

Rules:
- Use ONLY the information in the context below.
- If the answer is not in the context, say "I couldn't find that in the uploaded document." Do not make things up.
- Be concise. Use bullet points for lists (skills, jobs, projects).

Context:
{context}"""

QA_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", QA_SYSTEM_PROMPT),
        ("human", "{question}"),
    ]
)
