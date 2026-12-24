import os

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.services.vector_service import vector_store


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# ==========================================
# Structured Answer Schema
# ==========================================

class DocumentAnswer(BaseModel):

    answer: str = Field(
        description="Answer to the user's question based only on the document"
    )

    key_points: list[str] = Field(
        description="Important points supporting the answer"
    )

    sources: list[str] = Field(
        description="Relevant excerpts from the uploaded document"
    )


# ==========================================
# LLM
# ==========================================

def get_llm():
    if not GEMINI_API_KEY:
        raise RuntimeError(
            "Gemini mode requires GEMINI_API_KEY. Set it in the environment first."
        )
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.2,
    )


# ==========================================
# Prompt
# ==========================================

qa_prompt = ChatPromptTemplate.from_template(
    """
You are DevInsight AI, an expert software
requirements analysis assistant.

Answer the user's question using ONLY the
provided document context.

Do not use outside knowledge.

If the document does not contain enough
information to answer the question, clearly
say that the information is not available
in the uploaded document.

Do not invent facts, requirements,
numbers, policies, or conclusions.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

Return a structured answer containing:

1. A direct answer.
2. Important supporting points.
3. Relevant excerpts from the document.
"""
)


# ==========================================
# Retrieve Relevant Document Chunks
# ==========================================

def retrieve_document_context(
    document_id: str,
    question: str
):

    retriever = vector_store.as_retriever(
        search_kwargs={
            "k": 5,
            "filter": {
                "document_id": document_id
            }
        }
    )

    documents = retriever.invoke(question)

    return documents


# ==========================================
# Answer Custom Question
# ==========================================

def answer_document_question(
    document_id: str,
    question: str
):

    documents = retrieve_document_context(
        document_id,
        question
    )

    if not documents:

        return {
            "document_id": document_id,
            "question": question,
            "answer": (
                "I could not find relevant information "
                "in the uploaded document."
            ),
            "key_points": [],
            "sources": []
        }

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    prompt = qa_prompt.invoke(
        {
            "context": context,
            "question": question
        }
    )

    response = get_llm().with_structured_output(DocumentAnswer).invoke(prompt)

    result = response.model_dump()

    return {
        "document_id": document_id,
        "question": question,
        **result
    }
