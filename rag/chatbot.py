import os

import streamlit as st
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_chroma import Chroma
from langchain_groq import ChatGroq

from config import GROQ_MODEL_NAME, RETRIEVAL_K
from prompts.system_prompt import SYSTEM_PROMPT


def format_context(documents: list[Document]) -> str:
    sections = []

    for index, document in enumerate(documents, start=1):
        source = document.metadata.get("source", "Unknown source")
        location = ""

        if "page" in document.metadata:
            location = f", page {document.metadata['page']}"

        elif "row" in document.metadata:
            location = f", row {document.metadata['row']}"

        sections.append(
            f"[Source {index}: {source}{location}]\n"
            f"{document.page_content}"
        )

    return "\n\n".join(sections)


def get_groq_api_key() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets:
            return str(st.secrets["GROQ_API_KEY"])
    except Exception:
        pass

    environment_key = os.getenv("GROQ_API_KEY")

    if environment_key:
        return environment_key

    return st.session_state.get("groq_api_key", "")


def answer_question(
    question: str,
    vector_store: Chroma,
) -> tuple[str, list[Document]]:
    retrieved_documents = vector_store.similarity_search(
        question,
        k=RETRIEVAL_K,
    )

    context = format_context(retrieved_documents)

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "{question}"),
        ]
    )

    api_key = get_groq_api_key()

    if not api_key:
        raise ValueError(
            "Groq API key is missing. Add it to Streamlit secrets."
        )

    llm = ChatGroq(
        model=GROQ_MODEL_NAME,
        api_key=api_key,
        temperature=0,
        max_retries=2,
    )

    response = llm.invoke(
        prompt.format_messages(
            context=context,
            question=question,
        )
    )

    return response.content, retrieved_documents