import hashlib
import os
import shutil
from pathlib import Path

import pandas as pd
import streamlit as st
from docx import Document as DocxDocument
from pypdf import PdfReader

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


APP_TITLE ="Hattrick Sports Club AI Assistant"
DATA_DIR = Path("uploaded_data")
VECTOR_DIR = Path("chroma_db")

DATA_DIR.mkdir(exist_ok=True)
VECTOR_DIR.mkdir(exist_ok=True)


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🏸",
    layout="centered",
)

st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(180deg, #f7fbff 0%, #ffffff 45%);
        }
        .hero {
            padding: 1.4rem 1.5rem;
            border-radius: 22px;
            background: linear-gradient(135deg, #102a43, #186faf);
            color: white;
            box-shadow: 0 12px 30px rgba(16, 42, 67, 0.16);
            margin-bottom: 1rem;
        }
        .hero h1 {
            margin: 0;
            font-size: 2rem;
        }
        .hero p {
            margin: .45rem 0 0;
            opacity: .92;
        }
        .source-box {
            padding: .8rem 1rem;
            border-radius: 14px;
            background: #eef6ff;
            border: 1px solid #d7e9fb;
            margin-top: .6rem;
            font-size: .9rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def file_hash(uploaded_files) -> str:
    digest = hashlib.sha256()
    for uploaded_file in sorted(uploaded_files, key=lambda item: item.name):
        digest.update(uploaded_file.name.encode("utf-8"))
        digest.update(uploaded_file.getvalue())
    return digest.hexdigest()


def read_pdf(path: Path) -> list[Document]:
    reader = PdfReader(str(path))
    documents = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            documents.append(
                Document(
                    page_content=text,
                    metadata={"source": path.name, "page": page_number},
                )
            )
    return documents


def read_docx(path: Path) -> list[Document]:
    doc = DocxDocument(str(path))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

    # Include tables because package prices and schedules are often stored there.
    for table in doc.tables:
        for row in table.rows:
            values = [cell.text.strip() for cell in row.cells]
            paragraphs.append(" | ".join(values))

    text = "\n".join(paragraphs)
    return [Document(page_content=text, metadata={"source": path.name})] if text else []


def read_txt(path: Path) -> list[Document]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    return [Document(page_content=text, metadata={"source": path.name})] if text.strip() else []


def read_csv(path: Path) -> list[Document]:
    df = pd.read_csv(path)
    documents = []

    for row_number, row in df.fillna("").iterrows():
        content = "\n".join(
            f"{column}: {value}"
            for column, value in row.items()
            if str(value).strip()
        )
        if content:
            documents.append(
                Document(
                    page_content=content,
                    metadata={"source": path.name, "row": int(row_number) + 2},
                )
            )
    return documents


def load_documents(uploaded_files) -> list[Document]:
    shutil.rmtree(DATA_DIR, ignore_errors=True)
    DATA_DIR.mkdir(exist_ok=True)

    documents = []

    for uploaded_file in uploaded_files:
        safe_name = Path(uploaded_file.name).name
        path = DATA_DIR / safe_name
        path.write_bytes(uploaded_file.getvalue())

        suffix = path.suffix.lower()
        if suffix == ".pdf":
            documents.extend(read_pdf(path))
        elif suffix == ".docx":
            documents.extend(read_docx(path))
        elif suffix == ".txt":
            documents.extend(read_txt(path))
        elif suffix == ".csv":
            documents.extend(read_csv(path))
        else:
            raise ValueError(f"Unsupported file type: {suffix}")

    if not documents:
        raise ValueError("No readable text was found in the uploaded files.")

    return documents


def create_vector_store(documents: list[Document]) -> tuple[Chroma, int]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(documents)

    shutil.rmtree(VECTOR_DIR, ignore_errors=True)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(VECTOR_DIR),
        collection_name="sports_club",
    )
    return vector_store, len(chunks)


def open_vector_store() -> Chroma:
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    return Chroma(
        persist_directory=str(VECTOR_DIR),
        embedding_function=embeddings,
        collection_name="sports_club",
    )


def format_context(documents: list[Document]) -> str:
    sections = []
    for index, doc in enumerate(documents, start=1):
        source = doc.metadata.get("source", "Unknown source")
        location = ""
        if "page" in doc.metadata:
            location = f", page {doc.metadata['page']}"
        elif "row" in doc.metadata:
            location = f", row {doc.metadata['row']}"

        sections.append(
            f"[Source {index}: {source}{location}]\n{doc.page_content}"
        )
    return "\n\n".join(sections)


def get_groq_api_key() -> str:
    """Read the API key from Streamlit secrets, environment, or this session."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return str(st.secrets["GROQ_API_KEY"])
    except Exception:
        pass

    if os.getenv("GROQ_API_KEY"):
        return os.environ["GROQ_API_KEY"]

    return st.session_state.get("groq_api_key", "")


def answer_question(question: str, vector_store: Chroma):
    retrieved_docs = vector_store.similarity_search(question, k=4)
    context = format_context(retrieved_docs)

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are a helpful customer-service assistant for an indoor sports club.

Answer using ONLY the supplied club context.
Do not use outside knowledge for club-specific facts.
Never invent prices, schedules, packages, coaches, rules, availability,
tournament details, contact details, or facilities.

If the context does not contain the answer, respond:
"I could not find confirmed information about that in the club documents.
Please contact the club staff for assistance."

Keep the answer clear and concise. When useful, use short bullet points.
Do not mention vector databases, embeddings, chunks, or internal RAG processing.

CLUB CONTEXT:
{context}
""",
            ),
            ("human", "{question}"),
        ]
    )

    api_key = get_groq_api_key()
    if not api_key:
        raise ValueError(
            "Groq API key is missing. Add it in the sidebar or Streamlit secrets."
        )

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=api_key,
        temperature=0,
        max_retries=2,
    )

    response = llm.invoke(
        prompt.format_messages(context=context, question=question)
    )
    return response.content, retrieved_docs


st.markdown(
    """
    <div class="hero">
        <h1>🏸 Hattrick Sports Club AI Assistant 🏏</h1>
        <p>Welcome to Hattrick Sports Club! Ask me anything about badminton, cricket, coaching, memberships, tournaments, packages, timings, facilities, and club rules.streamlit run yourscript.py</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Knowledge Base")
    uploaded_files = st.file_uploader(
        "Upload club information",
        type=["pdf", "docx", "txt", "csv"],
        accept_multiple_files=True,
        help="Upload one or more sports-club files.",
    )

    process_clicked = st.button(
        "Process club data",
        type="primary",
        use_container_width=True,
        disabled=not uploaded_files,
    )

    if process_clicked:
        try:
            current_hash = file_hash(uploaded_files)
            with st.status("Building the RAG knowledge base...", expanded=True) as status:
                st.write("Reading the uploaded files")
                documents = load_documents(uploaded_files)

                st.write("Splitting the information into chunks")
                vector_store, chunk_count = create_vector_store(documents)

                st.session_state.vector_store = vector_store
                st.session_state.data_hash = current_hash
                st.session_state.messages = []
                status.update(
                    label=f"Knowledge base ready — {chunk_count} chunks created",
                    state="complete",
                    expanded=False,
                )
        except Exception as exc:
            st.error(f"Could not process the files: {exc}")

    st.divider()
    if not get_groq_api_key():
        entered_key = st.text_input(
            "Groq API key",
            type="password",
            help="Used only for this browser session. For deployment, use Streamlit Secrets.",
        )
        if entered_key:
            st.session_state.groq_api_key = entered_key
    else:
        st.success("Groq API key is configured.")

    st.caption(
        "Hosted LLM: Groq · Embeddings: all-MiniLM-L6-v2 · Vector DB: Chroma"
    )
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


if "messages" not in st.session_state:
    st.session_state.messages = []

if "vector_store" not in st.session_state and VECTOR_DIR.exists() and any(VECTOR_DIR.iterdir()):
    try:
        st.session_state.vector_store = open_vector_store()
    except Exception:
        pass

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Sources used"):
                for source in message["sources"]:
                    st.write(source)

if "vector_store" not in st.session_state:
    st.info("Upload the club information in the sidebar and select **Process club data**.")
else:
    question = st.chat_input("Ask a question about the sports club...")

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            try:
                with st.spinner("Searching the club information..."):
                    answer, documents = answer_question(
                        question,
                        st.session_state.vector_store,
                    )

                st.markdown(answer)

                sources = []
                for doc in documents:
                    source = doc.metadata.get("source", "Unknown source")
                    if "page" in doc.metadata:
                        source += f" — page {doc.metadata['page']}"
                    elif "row" in doc.metadata:
                        source += f" — row {doc.metadata['row']}"
                    if source not in sources:
                        sources.append(source)

                with st.expander("Sources used"):
                    for source in sources:
                        st.write(source)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                    }
                )
            except Exception as exc:
                error_message = (
                    "The chatbot could not generate an answer. "
                    "Confirm that your Groq API key is valid and the free-tier rate limit has not been reached.\n\n"
                    f"Technical detail: `{exc}`"
                )
                st.error(error_message)
