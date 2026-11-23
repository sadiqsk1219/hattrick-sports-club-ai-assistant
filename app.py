from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from config import APP_TITLE
from rag.chatbot import answer_question
from rag.vector_store import (
    open_vector_store,
    vector_store_exists,
    create_vector_store,
)

from rag.document_loader import read_txt


# -------------------------------------------------
# Page configuration
# -------------------------------------------------

st.set_page_config(
    page_title="Hattrick Sports Club",
    page_icon="🏸",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -------------------------------------------------
# File paths
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "assets" / "hattrick_logo.png"


# -------------------------------------------------
# Styling
# -------------------------------------------------

st.markdown(
    """
    <style>
        /* Main application background */
        .stApp {
            background: linear-gradient(
                180deg,
                #f7fbff 0%,
                #ffffff 45%
            );
        }

        /* Main content width */
        .block-container {
            max-width: 1050px;
            padding-top: 1.5rem;
            padding-bottom: 7rem;
        }

        /* Fixed left sidebar appearance */
        [data-testid="stSidebar"] {
            background: #f2f7fc;
            border-right: 1px solid #d7e5f2;
        }

        [data-testid="stSidebarContent"] {
            padding-top: 1rem;
        }

        /* Main blue header */
        .hero {
            padding: 1.4rem 1.6rem;
            border-radius: 22px;
            background: linear-gradient(
                135deg,
                #102a43,
                #186faf
            );
            color: white;
            box-shadow: 0 12px 30px rgba(16, 42, 67, 0.16);
            margin-bottom: 1.2rem;
        }

        .hero h1 {
            margin: 0;
            font-size: 2rem;
        }

        .hero p {
            margin: 0.5rem 0 0;
            opacity: 0.92;
            line-height: 1.5;
        }

        /* Welcome information */
        .welcome-box {
            padding: 1rem 1.2rem;
            border-radius: 15px;
            background: #eef6ff;
            border: 1px solid #d7e9fb;
            margin-bottom: 1rem;
            color: #183b56;
        }

        /* Chat messages */
        [data-testid="stChatMessage"] {
            border-radius: 16px;
            border: 1px solid #e0eaf3;
            background: white;
            padding: 0.65rem 0.8rem;
            margin-bottom: 0.75rem;
            box-shadow: 0 4px 12px rgba(16, 42, 67, 0.05);
        }

        /* Sidebar option buttons */
        [data-testid="stSidebar"] div.stButton > button {
            width: 100%;
            min-height: 48px;
            border-radius: 12px;
            border: 1px solid #b8d6ee;
            background: white;
            color: #174f78;
            font-weight: 600;
            text-align: left;
            padding-left: 1rem;
        }

        [data-testid="stSidebar"] div.stButton > button:hover {
            background: #e2f1ff;
            border-color: #186faf;
            color: #102a43;
        }

        /* Clear conversation button */
        [data-testid="stSidebar"] div.stButton:last-of-type > button {
            margin-top: 0.5rem;
        }

        /* Chat input */
        [data-testid="stChatInput"] {
            max-width: 900px;
            margin-left: auto;
            margin-right: auto;
        }

        /* Hide Streamlit footer and menu */
        #MainMenu {
            visibility: hidden;
        }

        footer {
            visibility: hidden;
        }

        /* Mobile adjustments */
        @media (max-width: 768px) {
            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
                padding-top: 1rem;
            }

            .hero h1 {
                font-size: 1.55rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------
# Load vector store once
# -------------------------------------------------

@st.cache_resource(show_spinner=False)
def load_vector_store():
    if vector_store_exists():
        return open_vector_store()

    knowledge_file = Path(__file__).resolve().parent / "hattrick_sports_club_knowledge_base.txt"

    documents = read_txt(knowledge_file)

    create_vector_store(documents)

    return open_vector_store()


vector_store = load_vector_store()


# -------------------------------------------------
# Session state
# -------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_question" not in st.session_state:
    st.session_state.selected_question = ""

if "auto_scroll" not in st.session_state:
    st.session_state.auto_scroll = False


# -------------------------------------------------
# Fixed left-side options
# -------------------------------------------------

with st.sidebar:

    if LOGO_PATH.exists():
        logo_left, logo_center, logo_right = st.columns(
            [0.15, 0.70, 0.15]
        )

        with logo_center:
            st.image(
                str(LOGO_PATH),
                use_container_width=True,
            )

    st.markdown(
        """
        <h2 style="
            text-align:center;
            color:#102a43;
            margin-bottom:0.2rem;
        ">
            Hattrick Sports Club
        </h2>

        <p style="
            text-align:center;
            color:#526b7a;
            font-size:0.9rem;
            line-height:1.5;
        ">
            Indoor badminton and cricket facilities,
            coaching and club information.
        </p>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.subheader("Quick Questions")

    if st.button(
        "🏸 Badminton coaching",
        use_container_width=True,
    ):
        st.session_state.selected_question = (
            "Tell me about the badminton coaching programs."
        )
        st.session_state.auto_scroll = True

    if st.button(
        "👨‍🏫 Badminton coaches",
        use_container_width=True,
    ):
        st.session_state.selected_question = (
            "Tell me about the badminton coaches."
        )
        st.session_state.auto_scroll = True

    if st.button(
        "🏏 Cricket programs",
        use_container_width=True,
    ):
        st.session_state.selected_question = (
            "Tell me about the cricket programs and facilities."
        )
        st.session_state.auto_scroll = True

    if st.button(
        "💳 Membership plans",
        use_container_width=True,
    ):
        st.session_state.selected_question = (
            "What membership plans are available?"
        )
        st.session_state.auto_scroll = True

    if st.button(
        "🕒 Club timings",
        use_container_width=True,
    ):
        st.session_state.selected_question = (
            "What are the club timings?"
        )
        st.session_state.auto_scroll = True

    if st.button(
        "📋 Rules and policies",
        use_container_width=True,
    ):
        st.session_state.selected_question = (
            "What are the club rules and policies?"
        )
        st.session_state.auto_scroll = True

    st.divider()

    if st.button(
        "🧹 Clear conversation",
        use_container_width=True,
    ):
        st.session_state.messages = []
        st.session_state.selected_question = ""
        st.rerun()

    if vector_store is not None:
        st.success("Knowledge base online")
    else:
        st.error("Knowledge base unavailable")


# -------------------------------------------------
# Right-side chatbot header
# -------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <h1>🏸 Hattrick Sports Club AI Assistant 🏏</h1>
        <p>
            Ask questions about badminton, cricket, coaching,
            memberships, club timings and policies.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------
# Check knowledge base
# -------------------------------------------------

if vector_store is None:
    st.error(
        "The club knowledge base is currently unavailable. "
        "Please contact the administrator."
    )
    st.stop()


# -------------------------------------------------
# Welcome message
# -------------------------------------------------

if not st.session_state.messages:
    st.markdown(
        """
        <div class="welcome-box">
            <strong>Welcome to Hattrick Sports Club!</strong><br>
            Select an option from the left panel or type your own
            question below.
        </div>
        """,
        unsafe_allow_html=True,
    )


# -------------------------------------------------
# Display chat history
# -------------------------------------------------

for message in st.session_state.messages:

    avatar = (
        "👤"
        if message["role"] == "user"
        else "🏸"
    )

    with st.chat_message(
        message["role"],
        avatar=avatar,
    ):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("Sources used"):
                for source in message["sources"]:
                    st.write(source)


# -------------------------------------------------
# Chat input
# -------------------------------------------------

typed_question = st.chat_input(
    "Ask a question about Hattrick Sports Club..."
)

question = (
    typed_question
    or st.session_state.selected_question
)


# -------------------------------------------------
# Generate answer
# -------------------------------------------------

if question:

    st.session_state.selected_question = ""

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message(
        "user",
        avatar="👤",
    ):
        st.markdown(question)

    with st.chat_message(
        "assistant",
        avatar="🏸",
    ):
        try:
            with st.spinner(
                "Searching the club information..."
            ):
                answer, documents = answer_question(
                    question=question,
                    vector_store=vector_store,
                )

            st.markdown(answer)

            sources = []

            for document in documents:
                source = document.metadata.get(
                    "source",
                    "Unknown source",
                )

                if "page" in document.metadata:
                    source += (
                        f" — page "
                        f"{document.metadata['page']}"
                    )

                elif "row" in document.metadata:
                    source += (
                        f" — row "
                        f"{document.metadata['row']}"
                    )

                if source not in sources:
                    sources.append(source)

            if sources:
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
            
            st.markdown(
                '<div id="bottom-of-chat"></div>',
                unsafe_allow_html=True,
            )

            if st.session_state.auto_scroll:
                components.html(
                    """
                    <script>
                    setTimeout(function() {

                        const target =
                            window.parent.document.getElementById(
                                "bottom-of-chat"
                            );

                        if(target){
                            target.scrollIntoView({
                                behavior:"smooth",
                                block:"end"
                            });
                        }

                    },300);
                    </script>
                    """,
                    height=0,
                )
                st.session_state.auto_scroll = False

        except Exception as error:
            st.error(
                "The chatbot could not generate an answer.\n\n"
                f"Technical detail: {error}"
            )